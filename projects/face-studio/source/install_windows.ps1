param([ValidateSet('All','Core','YoloCPU','YoloGPU','Repair')][string]$Mode='All')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
Remove-Item Env:PYTHONHOME,Env:PYTHONPATH,Env:TCL_LIBRARY,Env:TK_LIBRARY -ErrorAction SilentlyContinue
$env:PYTHONUTF8='1'
$env:PYTHONNOUSERSITE='1'
$env:PIP_DISABLE_PIP_VERSION_CHECK='1'
[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
$downloads=Join-Path $PSScriptRoot 'install_cache'
New-Item -ItemType Directory -Force -Path $downloads | Out-Null
Start-Transcript -Path (Join-Path $PSScriptRoot 'install.log') -Force | Out-Null
$base=Join-Path $env:LOCALAPPDATA 'FaceTrackStudio\Python311'
$basePy=Join-Path $base 'python.exe'
$core=Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$yolo=Join-Path $PSScriptRoot '.venv_yolo\Scripts\python.exe'
function Run([string]$Exe,[string[]]$Arguments) {
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Exe failed ($LASTEXITCODE): $($Arguments -join ' ')" }
}
function SignedDownload([string]$Url,[string]$File,[string]$Signer) {
    if (!(Test-Path -LiteralPath $File)) {
        Write-Host "Downloading $Url"
        Invoke-WebRequest -UseBasicParsing -Uri $Url -OutFile "$File.part"
        Move-Item -LiteralPath "$File.part" -Destination $File -Force
    }
    $sig=Get-AuthenticodeSignature -FilePath $File
    if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch $Signer) {
        Remove-Item -LiteralPath $File -Force
        throw "Invalid installer signature: $File"
    }
}
function ValidPython([string]$Exe) {
    if (!$Exe -or !(Test-Path -LiteralPath $Exe -PathType Leaf)) { return $false }
    # Capture diagnostic output; do not turn native stderr into a terminating PS5 error.
    $ErrorActionPreference='Continue'
    try {
        $out=& $Exe -I -c "import sys,struct,venv,ensurepip,tkinter; assert sys.version_info[:2]==(3,11) and struct.calcsize('P')==8; t=tkinter.Tcl(); print(sys.executable, t.eval('info patchlevel'))" 2>&1
        $code=$LASTEXITCODE
        Write-Host "Python probe: $Exe => exit $code"
        foreach($line in $out){ Write-Host "  $line" }
        return ($code -eq 0)
    } catch { Write-Host "Python probe failed: $Exe : $_"; return $false }
}
function PythonCandidates {
    $paths=@(
        (Join-Path $env:LOCALAPPDATA 'Programs\FaceTrackPython311\python.exe'),
        (Join-Path $env:LOCALAPPDATA 'FaceTrackStudio\Python311\python.exe'),
        (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python311\python.exe'),
        (Join-Path $env:ProgramFiles 'Python311\python.exe'),
        'C:\Python311\python.exe'
    )
    # Official Python installations are registered even if launcher/PATH were disabled.
    foreach($key in @('HKCU:\Software\Python\PythonCore\3.11\InstallPath','HKLM:\Software\Python\PythonCore\3.11\InstallPath','HKLM:\Software\WOW6432Node\Python\PythonCore\3.11\InstallPath')) {
        if(Test-Path -LiteralPath $key){
            $item=Get-Item -LiteralPath $key
            $exe=$item.GetValue('ExecutablePath')
            $dir=$item.GetValue('')
            if($exe){$paths += [Environment]::ExpandEnvironmentVariables($exe)}
            if($dir){$paths += Join-Path ([Environment]::ExpandEnvironmentVariables($dir)) 'python.exe'}
        }
    }
    $launcher=Get-Command py.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if($launcher){
        try {
            $ErrorActionPreference='Continue'
            $candidate=& $launcher.Source -3.11 -c 'import sys; print(sys.executable)' 2>$null
            if($LASTEXITCODE -eq 0 -and $candidate){$paths += [string]($candidate | Select-Object -Last 1)}
        } catch { Write-Host "Python launcher lookup failed: $_" }
    }
    # Read the base of an existing venv, never use a venv itself as a base.
    foreach($cfg in @('.venv\pyvenv.cfg','.venv_yolo\pyvenv.cfg')){
        if(Test-Path -LiteralPath $cfg){
            $homeLine=Get-Content -LiteralPath $cfg | Where-Object {$_ -match '^home\s*='} | Select-Object -First 1
            if($homeLine){$paths += Join-Path (($homeLine -split '=',2)[1].Trim()) 'python.exe'}
        }
    }
    $paths | Where-Object {$_ -and (Test-Path -LiteralPath $_ -PathType Leaf)} | Select-Object -Unique
}
function FindPython {
    foreach($candidate in @(PythonCandidates)){
        if(ValidPython $candidate){ $script:basePy=$candidate; return $true }
    }
    return $false
}
function Bootstrap {
    if (![Environment]::Is64BitOperatingSystem) { throw 'Windows x64 required.' }
    Write-Host '[1] Microsoft Visual C++ x64 Runtime'
    $vc=Join-Path $downloads 'vc_redist.x64.exe'
    SignedDownload 'https://aka.ms/vs/17/release/vc_redist.x64.exe' $vc 'Microsoft Corporation'
    $r=Start-Process -FilePath $vc -ArgumentList '/install /quiet /norestart' -Verb RunAs -Wait -PassThru
    if ($r.ExitCode -in @(3010,1641)) { throw 'VC++ installed: RESTART Windows, then run this installer again.' }
    if ($r.ExitCode -notin @(0,1638)) { throw "VC++ failed: $($r.ExitCode)" }
    Write-Host '[2] Locate Python 3.11 x64 with working Tcl/Tk'
    if (!(FindPython)) {
        $setup=Join-Path $downloads 'python-3.11.9-amd64.exe'
        SignedDownload 'https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe' $setup 'Python Software Foundation'
        $existing=@(PythonCandidates)
        $pylog=Join-Path $PSScriptRoot 'python_setup.log'
        # Only attempt a new silent install if no existing interpreter was discovered.
        if($existing.Count -eq 0){
            Write-Host 'Installing Python 3.11.9 with Tcl/Tk and pip.'
            $r=Start-Process -FilePath $setup -ArgumentList @('/quiet','/log',('"'+$pylog+'"'),'InstallAllUsers=0',('TargetDir="'+$base+'"'),'PrependPath=0','Include_launcher=0','Include_pip=1','Include_tcltk=1','Include_test=0','Shortcuts=0') -Wait -PassThru
            Write-Host "Python setup exit: $($r.ExitCode)"
            if($r.ExitCode -in @(3010,1641)){throw 'Python installed: RESTART Windows and run INSTALL again.'}
        }
        if (!(FindPython)) {
            Write-Host ''
            Write-Host 'PYTHON SETUP WINDOW: Select Modify, enable tcl/tk and IDLE and pip, then Next > Install.' -ForegroundColor Yellow
            Write-Host 'If offered a fresh installation, select Install Now or Customize installation with tcl/tk and pip enabled.' -ForegroundColor Yellow
            Write-Host 'If both features are already enabled, choose Repair. Do NOT choose Uninstall.' -ForegroundColor Yellow
            $r=Start-Process -FilePath $setup -ArgumentList @('/log',('"'+(Join-Path $PSScriptRoot 'python_modify.log')+'"')) -Wait -PassThru
            Write-Host "Interactive Python setup exit: $($r.ExitCode)"
            if($r.ExitCode -in @(3010,1641)){throw 'Python modified: RESTART Windows and run INSTALL again.'}
            if (!(FindPython)) { throw 'Python 3.11 x64 with working Tkinter still unavailable. See install.log and python_modify.log. In Windows Apps, select existing Python 3.11 x64 > Modify and enable tcl/tk and IDLE and pip.' }
        }
    }
    Write-Host "Python selected: $basePy" -ForegroundColor Green
}
function EnsureVenv([string]$Name,[string]$Exe,[bool]$Reset) {
    $dir=Join-Path $PSScriptRoot $Name
    if ((Test-Path -LiteralPath $dir) -and ($Reset -or !(ValidPython $Exe))) {
        $backup=$dir+'.backup-'+[DateTime]::Now.ToString('yyyyMMdd-HHmmss-fff')
        Move-Item -LiteralPath $dir -Destination $backup
        Write-Host "Previous environment preserved: $backup"
    }
    if (!(ValidPython $Exe)) { Run $basePy @('-m','venv',$dir) }
    Run $Exe @('-m','pip','install','--upgrade','pip==25.1.1')
}
function InstallCore {
    Write-Host '[3] Isolated MediaPipe / GUI / TTS environment'
    # On repair, or migration from an old mixed YOLO env, use a clean environment.
    $reset=($Mode -eq 'Repair')
    if ((Test-Path -LiteralPath $core) -and !$reset) {
        try {
            & $core -c "import importlib.util as u,sys; sys.exit(1 if u.find_spec('ultralytics') or u.find_spec('torch') else 0)" 2>$null
            $reset=($LASTEXITCODE -ne 0)
        } catch { $reset=$true }
    }
    EnsureVenv '.venv' $core $reset
    Run $core @('-m','pip','install','--only-binary=:all:','-r','requirements.txt','mediapipe==0.10.21')
    Run $core @('download_model.py')
    & $core check_core.py
    if ($LASTEXITCODE -ne 0) {
        Write-Warning 'Core test failed. Trying MediaPipe 0.10.14 compatibility build.'
        Run $core @('-m','pip','install','--only-binary=:all:','-r','requirements.txt','mediapipe==0.10.14')
        Run $core @('check_core.py')
    }
    Run $core @('-m','pip','check')
    Write-Host '[4] RTSP: MediaMTX + FFmpeg'
    Run $core @('install_rtsp_runtime.py')
    Run (Join-Path $PSScriptRoot 'rtsp_runtime\mediamtx.exe') @('--version')
}
function InstallYolo([bool]$Gpu) {
    Write-Host '[5] Isolated YOLO / PyTorch environment'
    $flavor=if($Gpu){'cu124'}else{'cpu'}
    $marker=Join-Path $PSScriptRoot '.venv_yolo\flavor.txt'
    $old=if(Test-Path -LiteralPath $marker){(Get-Content -LiteralPath $marker -Raw).Trim()}else{''}
    EnsureVenv '.venv_yolo' $yolo ($Mode -eq 'Repair' -or $old -ne $flavor)
    Run $yolo @('-m','pip','install','--only-binary=:all:','numpy==1.26.4')
    Run $yolo @('-m','pip','install','--only-binary=:all:','torch==2.6.0','torchvision==0.21.0','--index-url',"https://download.pytorch.org/whl/$flavor")
    Run $yolo @('-m','pip','install','--only-binary=:all:','-c','constraints-yolo.txt','-r','requirements-yolo.txt')
    Run $yolo @('-m','pip','check')
    Run $yolo @('check_yolo.py','--models')
    if($Gpu){ Run $yolo @('-c',"import torch; assert torch.cuda.is_available(), 'CUDA unavailable: use CPU installer'; print(torch.cuda.get_device_name(0)); print(torch.ones(1,device='cuda'))") }
    Set-Content -LiteralPath $marker -Value $flavor -Encoding ascii
}
$exitCode=0
try {
    Bootstrap
    if ($Mode -in @('All','Core','Repair')) { InstallCore }
    if ($Mode -in @('YoloCPU','YoloGPU')) { InstallYolo ($Mode -eq 'YoloGPU') }
    elseif ($Mode -in @('All','Repair')) {
        try { InstallYolo $false }
        catch { Write-Warning "YOLO NOT READY: $_. Core remains intact. Run INSTALUJ_YOLO.bat to retry."; $exitCode=3 }
    }
    if($exitCode -eq 0){Write-Host 'SUCCESS. Run START.bat.' -ForegroundColor Green}
    else{Write-Host 'CORE READY; YOLO FAILED. Face tracking can still run.' -ForegroundColor Yellow}
} catch { Write-Host "INSTALL FAILED: $_" -ForegroundColor Red; $exitCode=1 }
finally { Stop-Transcript | Out-Null }
exit $exitCode
