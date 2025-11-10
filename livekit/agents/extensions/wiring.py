from .config import load_interrupt_config
from .interrupt_filter import InterruptFilter

class InterruptMiddleware:
    def __init__(self):
        self.filter = InterruptFilter(load_interrupt_config())

    def on_tts_start(self):
        self.filter.set_tts_state(True)

    def on_tts_end(self):
        self.filter.set_tts_state(False)

    def on_asr(self, text: str, confidence: float | None, is_partial: bool) -> bool:
        decision = self.filter.should_interrupt(text, confidence, is_partial)

        reason = (
            "low_conf" if (confidence is not None and confidence < self.filter.cfg.min_conf)
            else "stop_intent" if any(k in text.lower() for k in self.filter.cfg.stop_keywords)
            else "filler_only" if self.filter.agent_speaking and self.filter._is_filler_only(text)
            else "agent_quiet" if not self.filter.agent_speaking
            else "user_speech"
        )
        print(f"[interrupt] speak={self.filter.agent_speaking} partial={is_partial} conf={confidence} "
              f"text='{text}' -> decision={decision} reason={reason}")
        return decision
