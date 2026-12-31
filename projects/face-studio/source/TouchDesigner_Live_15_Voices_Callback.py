"""FaceTrack Studio v9.1.1 — ONLY spoken text, no state/idle/empty messages.

TouchDesigner:
  1. OSC In DAT: Network Port 9001, Active On.
  2. Text DAT (name e.g. spoken_callback): paste this file.
  3. OSC In DAT > Callbacks DAT: spoken_callback.
  4. View 'live_voice_table': one latest sentence per voice, 15 voices total.
  5. View 'spoken_history': chronological log of actual speech lines, max 100.

Note: a sentence stays visible in the table until the same voice says something else.
The source sends ONLY new spoken sentences (not 'idle' or clears).
"""
import re

VOICE_COUNT = 15
MAX_HISTORY = 100


def _get_table(name, header):
    result = op(name)
    if result is None:
        result = parent().create(tableDAT, name)
    if result.numRows == 0 or [result[0, col].val for col in range(result.numCols)] != header:
        result.clear()
        result.appendRow(header)
    return result


def onReceiveOSC(dat, rowIndex, message, byteData, timeStamp, address, args, peer):
    match = re.fullmatch(r'/voice(1[0-5]|[1-9])_speech_text', str(address))
    if not match:
        return
    voice = int(match.group(1))
    if isinstance(args, (tuple, list)):
        spoken = str(args[0]).strip() if args else ''
    else:
        spoken = str(args).strip() if args is not None else ''
    if not spoken or spoken.lower() in ('idle', 'speaking'):
        return

    table = _get_table('live_voice_table', ['voice', 'text'])
    if table.numRows != VOICE_COUNT + 1:
        table.clear()
        table.appendRow(['voice', 'text'])
        for i in range(1, VOICE_COUNT+1):
            table.appendRow(['voice{}'.format(i), ''])
    table[voice, 1] = spoken

    history = _get_table('spoken_history', ['voice', 'text'])
    history.appendRow(['voice{}'.format(voice), spoken])
    while history.numRows > MAX_HISTORY + 1:
        history.deleteRow(1)

    individual = op('voice{}_text'.format(voice))
    if individual is not None:
        individual.text = spoken
    return
