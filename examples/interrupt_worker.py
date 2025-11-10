import asyncio
import sys
import shlex
from livekit.agents.extensions.wiring import InterruptMiddleware

imw = InterruptMiddleware()

_speaking = False
_speaking_task = None

async def tts_start(text: str):
    global _speaking, _speaking_task
    if _speaking:
        print('[demo] already speaking; restarting...')
        await tts_cancel()
    _speaking = True
    imw.on_tts_start()
    print(f'[demo] TTS START → "{text}"')
    async def _run():
        try:
            for i in range(5):
                await asyncio.sleep(1)
                print(f'[demo] ...speaking {i+1}/5')
        finally:
            pass
    _speaking_task = asyncio.create_task(_run())

async def tts_end():
    global _speaking, _speaking_task
    if not _speaking:
        return
    _speaking = False
    if _speaking_task:
        try:
            await _speaking_task
        except asyncio.CancelledError:
            pass
        _speaking_task = None
    imw.on_tts_end()
    print('[demo] TTS END')

async def tts_cancel():
    global _speaking, _speaking_task
    if not _speaking:
        return
    print('[demo] TTS CANCEL')
    if _speaking_task:
        _speaking_task.cancel()
        try:
            await _speaking_task
        except asyncio.CancelledError:
            pass
        _speaking_task = None
    _speaking = False
    imw.on_tts_end()

async def on_asr(text: str, conf: float | None, is_final: bool):
    global _speaking
    should_interrupt = imw.on_asr(text, conf, is_partial=not is_final)
    if should_interrupt and _speaking:
        await tts_cancel()
        print(f"[demo] INTERRUPT: handing to user handler → \"{text}\"")
    elif not _speaking and should_interrupt:
        print(f"[demo] USER SPEECH (quiet): \"{text}\"")
    else:
        print(f"[demo] IGNORED: \"{text}\"")

def parse_asr(cmd: str):
    # Expected: asr "<text>" [confidence] [final|partial]
    parts = shlex.split(cmd)
    # parts[0] == 'asr'
    if len(parts) < 2:
        raise ValueError('Usage: asr \"<text>\" [confidence] [final|partial]')
    text = parts[1]
    conf = None
    is_final = True
    if len(parts) >= 3:
        # try parse float confidence
        try:
            conf = float(parts[2])
            if len(parts) >= 4:
                mode = parts[3].lower()
                if mode in ('final', 'partial'):
                    is_final = (mode == 'final')
        except ValueError:
            # no confidence, maybe mode directly
            mode = parts[2].lower()
            if mode in ('final', 'partial'):
                is_final = (mode == 'final')
    return text, conf, is_final

async def repl():
    print('Commands:')
    print('  speak <text>                          # begin TTS')
    print('  asr \"<text>\" [conf] [final|partial]   # feed ASR')
    print('  end                                   # force TTS end')
    print('  cancel                                # cancel TTS now')
    print('  quit                                  # exit')
    loop = asyncio.get_event_loop()
    while True:
        line = await loop.run_in_executor(None, sys.stdin.readline)
        if not line:
            break
        line = line.strip()
        if not line:
            continue
        if line.lower() == 'quit':
            break
        if line.lower() == 'end':
            await tts_end()
            continue
        if line.lower() == 'cancel':
            await tts_cancel()
            continue
        if line.startswith('speak '):
            await tts_start(line[6:].strip())
            continue
        if line.startswith('asr '):
            try:
                text, conf, is_final = parse_asr(line)
            except Exception as e:
                print('[demo] parse error:', e)
                continue
            await on_asr(text, conf, is_final)
            continue
        print('Unknown command:', line)

async def main():
    await repl()

if __name__ == '__main__':
    asyncio.run(main())
