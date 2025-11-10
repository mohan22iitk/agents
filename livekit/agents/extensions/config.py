import os
from .interrupt_filter import InterruptConfig

def _split_env(name: str) -> set[str]:
    v = os.getenv(name, "")
    return set(s.strip().lower() for s in v.split(",") if s.strip())

def load_interrupt_config() -> InterruptConfig:
    return InterruptConfig(
        ignored_words=_split_env("IGNORED_WORDS") or {"uh","umm","hmm","haan"},
        stop_keywords=_split_env("STOP_KEYWORDS") or {"stop","wait","hold on","no not that"},
        min_conf=float(os.getenv("MIN_CONF", "0.6")),
    )
