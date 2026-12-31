# One Eye Closed — UDP diagnostic (does not decode OSC)
# Run on receiver only; close Unreal's OSC receiver before binding this port.
param([ValidateRange(1,65535)][int]$Port = 9000)
$udp = $null
try {
    $udp = [System.Net.Sockets.UdpClient]::new($Port)
    $udp.Client.ReceiveTimeout = 1000
    Write-Host "Listening for UDP packets on port $Port. Press Ctrl+C to stop."
    while ($true) {
        $remote = [System.Net.IPEndPoint]::new([System.Net.IPAddress]::Any, 0)
        try {
            $bytes = $udp.Receive([ref]$remote)
            $shown = [Math]::Min(48, $bytes.Length)
            $hex = if ($shown -gt 0) { [BitConverter]::ToString($bytes, 0, $shown) } else { '' }
            Write-Host ("{0:HH:mm:ss.fff} {1} {2} bytes {3}" -f (Get-Date), $remote, $bytes.Length, $hex)
        } catch [System.Net.Sockets.SocketException] {
            if ($_.Exception.SocketErrorCode -ne [System.Net.Sockets.SocketError]::TimedOut) { throw }
        }
    }
} finally {
    if ($null -ne $udp) { $udp.Close() }
}
