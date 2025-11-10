from livekit.agents.extensions.interrupt_filter import InterruptFilter, InterruptConfig

cfg = InterruptConfig(
    ignored_words={"uh","umm","hmm","haan"},
    stop_keywords={"stop","wait","hold on","no not that"},
    min_conf=0.6,
)

def make():
    return InterruptFilter(cfg)

def test_agent_speaking_ignores_fillers():
    f = make(); f.set_tts_state(True)
    assert f.should_interrupt("uh umm", 0.95, False) is False

def test_agent_speaking_stops_on_command():
    f = make(); f.set_tts_state(True)
    assert f.should_interrupt("umm okay stop", 0.9, True) is True

def test_low_conf_ignored_even_if_contains_stop():
    f = make(); f.set_tts_state(True)
    assert f.should_interrupt("stop", 0.2, True) is False

def test_agent_quiet_counts_filler_as_speech():
    f = make(); f.set_tts_state(False)
    assert f.should_interrupt("umm", 0.9, False) is True

def test_non_filler_during_speaking_counts_as_interruption():
    f = make(); f.set_tts_state(True)
    assert f.should_interrupt("hello there", 0.9, True) is True
