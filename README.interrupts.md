\# Interrupt Handler Extension (Filler-Aware)



\## What Changed

\- \*\*livekit/agents/extensions/\*\*

&nbsp; - interrupt\_filter.py — Core logic to ignore filler-only speech while TTS is active and stop immediately on real commands.

&nbsp; - config.py — Loads IGNORED\_WORDS, STOP\_KEYWORDS, MIN\_CONF from env.

&nbsp; - wiring.py — Middleware with on\_tts\_start(), on\_tts\_end(), and on\_asr(...) for easy integration.

\- \*\*examples/\*\*

&nbsp; - interrupt\_worker.py — Runnable demo simulating TTS + ASR to validate behavior end-to-end.

\- \*\*local\_tests/\*\*

&nbsp; - test\_interrupt\_filter.py — Unit tests for the filter’s decision logic.



\## Objective

\- Ignore configurable filler words (e.g., “uh”, “umm”, “hmm”, “haan”) \*\*only when agent TTS is speaking\*\*.

\- Treat the same words as valid speech when the agent is quiet.

\- Stop \*\*immediately\*\* on real interruptions (e.g., “stop”, “wait”, “hold on”).

\- No changes to LiveKit’s base VAD; this is an extension layer using transcription events.



\## Config (env)

IGNORED\_WORDS=uh,umm,hmm,haan

STOP\_KEYWORDS=stop,wait,hold on,no not that

MIN\_CONF=0.6



\## How to Run the Demo

1\) Run:

&nbsp;  python examples/interrupt\_worker.py

2\) Then type:

&nbsp;  speak hello this is the agent talking

&nbsp;  asr "umm" 0.95 partial

&nbsp;  asr "haan" 0.92 final

&nbsp;  asr "umm okay stop" 0.9 final

&nbsp;  end

&nbsp;  asr "umm" 0.9 final

&nbsp;  speak continuing now

&nbsp;  asr "hmm yeah" 0.2 partial

&nbsp;  cancel

&nbsp;  quit



\*\*Expected\*\*

\- While speaking: “umm/haan” ignored; “umm okay stop” cancels immediately.

\- Agent quiet: “umm” counts as user speech.

\- Low-confidence background (conf < MIN\_CONF): ignored.



\## How to Integrate in a Real Agent

from livekit.agents.extensions.wiring import InterruptMiddleware

imw = InterruptMiddleware()



\# call when TTS starts/ends

imw.on\_tts\_start()

imw.on\_tts\_end()



\# call on every ASR result

should\_stop = imw.on\_asr(text, confidence, is\_partial=not is\_final)

if should\_stop:

&nbsp;   tts.cancel()            # or player.stop()

&nbsp;   handle\_user\_turn(text)  # your user-input pipeline



\## What Works

\- Filler-only during TTS is ignored.

\- Mixed filler + command interrupts immediately.

\- Filler when quiet is treated as speech.

\- Low-confidence background is ignored.



\## Known Issues

\- If ASR lacks confidence, MIN\_CONF won’t apply (pass None).

\- Keyword-based intent; can be extended to a small classifier.



\## Steps to Test

\- Run the demo and watch console logs.

\- Unit tests:

&nbsp; pytest -q local\_tests/test\_interrupt\_filter.py



\## Environment

\- Python 3.10+

\- Deps: pydantic, fastapi, uvicorn, pytest

\- Repo installed editable: pip install -e .



