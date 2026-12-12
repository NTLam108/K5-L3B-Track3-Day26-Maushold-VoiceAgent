"""Bài nâng cao D: xử lý người dùng im lặng."""

from __future__ import annotations

import pytest

from voice_agent.config import ConfigError, load_config
from voice_agent.idle import IDLE_GOODBYE, IDLE_PROMPT, IdleAction, IdleTracker


def test_first_idle_prompts_second_says_goodbye():
    tracker = IdleTracker(language="vi")
    assert tracker.on_idle() == (IdleAction.PROMPT, IDLE_PROMPT["vi"])
    assert tracker.on_idle() == (IdleAction.GOODBYE, IDLE_GOODBYE["vi"])


def test_user_speaking_resets_the_count():
    tracker = IdleTracker()
    tracker.on_idle()
    tracker.on_user_spoke()
    action, _ = tracker.on_idle()
    assert action is IdleAction.PROMPT


def test_unknown_language_falls_back_to_english():
    action, text = IdleTracker(language="fr").on_idle()
    assert action is IdleAction.PROMPT
    assert text == IDLE_PROMPT["en"]


def test_idle_is_off_by_default(base_env):
    cfg = load_config(base_env)
    assert cfg.user_idle_secs == 0
    assert cfg.summary()["user idle"] == "off"


def test_idle_secs_is_read_from_env(base_env):
    cfg = load_config({**base_env, "USER_IDLE_SECS": "15"})
    cfg.validate()
    assert cfg.user_idle_secs == 15.0


@pytest.mark.parametrize("value", ["1", "500", "-5"])
def test_idle_secs_out_of_range_rejected(base_env, value):
    with pytest.raises(ConfigError, match="USER_IDLE_SECS"):
        load_config({**base_env, "USER_IDLE_SECS": value}).validate()


def test_idle_secs_must_be_a_number(base_env):
    with pytest.raises(ConfigError, match="USER_IDLE_SECS"):
        load_config({**base_env, "USER_IDLE_SECS": "mười"})


def test_pipecat_aggregator_accepts_idle_timeout(base_env):
    from pipecat.processors.aggregators.llm_context import LLMContext
    from pipecat.processors.aggregators.llm_response_universal import (
        LLMContextAggregatorPair,
        LLMUserAggregatorParams,
    )

    cfg = load_config({**base_env, "USER_IDLE_SECS": "15"})
    user, _ = LLMContextAggregatorPair(
        LLMContext(), user_params=LLMUserAggregatorParams(user_idle_timeout=cfg.user_idle_secs)
    )
    assert user._params.user_idle_timeout == 15.0
