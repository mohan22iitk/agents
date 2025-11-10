import re
from dataclasses import dataclass
from typing import Optional, Set

@dataclass
class InterruptConfig:
    ignored_words: Set[str]
    stop_keywords: Set[str]
    min_conf: float = 0.6

class Counters:
    def __init__(self) -> None:
        self.ignored_fillers = 0
        self.ignored_low_conf = 0
        self.valid_interrupts = 0
        self.agent_quiet_speech = 0

class InterruptFilter:
    _word_re = re.compile(r"\w+", re.UNICODE)

    def __init__(self, cfg: InterruptConfig):
        self.cfg = cfg
        self.agent_speaking = False
        self.stats = Counters()

    @staticmethod
    def _norm(text: str) -> str:
        return re.sub(r"\s+", " ", text.strip().lower())

    def _is_filler_only(self, text: str) -> bool:
        toks = [t for t in self._word_re.findall(self._norm(text))]
        return len(toks) > 0 and all(t in self.cfg.ignored_words for t in toks)

    def _has_stop_intent(self, text: str) -> bool:
        t = self._norm(text)
        return any(kw in t for kw in self.cfg.stop_keywords)

    def set_tts_state(self, speaking: bool) -> None:
        self.agent_speaking = speaking

    def should_interrupt(self, asr_text: str, conf: Optional[float], is_partial: bool) -> bool:
        if conf is not None and conf < self.cfg.min_conf:
            self.stats.ignored_low_conf += 1
            return False

        if self._has_stop_intent(asr_text):
            self.stats.valid_interrupts += 1
            return True

        if self.agent_speaking and self._is_filler_only(asr_text):
            self.stats.ignored_fillers += 1
            return False

        if not self.agent_speaking:
            self.stats.agent_quiet_speech += 1
            return True

        return True
