"""Kiểm tra từ câu STT đến khung phát âm, không gọi API."""

import json
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from pipecat.frames.frames import LLMContextFrame, TTSSpeakFrame
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from voice_agent.config import load_config
from voice_agent.grounding import GroundedQA
from voice_agent.knowledge import KnowledgeBase
from voice_agent.prompts import NOT_FOUND_REPLY

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "eval/questions.json").read_text(encoding="utf8"))


@pytest.fixture
def qa():
    cfg = load_config({"KB_MIN_SCORE": "0.24", "AGENT_GREETING": "Xin chào!"})
    llm = AsyncMock()
    llm.run_inference.return_value = "A"
    return GroundedQA(KnowledgeBase.from_file(ROOT / "knowledge/faq.md"), cfg, llm)


@pytest.mark.parametrize(
    "question",
    [
        *(c["question"] for c in CASES if c["expect"] is None),
        "Hồ sơ đăng ký tạm trú có giúp tôi đòi tiền cọc không?",
        "Dang ky thuong tru cho nha thue co can dat coc?",
        "Dự báo thời tiết ngày mai",
    ],
)
async def test_no_ungrounded_advice(qa, question):
    assert (await qa.answer(question)).startswith(NOT_FOUND_REPLY["vi"])
    qa.llm.run_inference.assert_not_awaited()


@pytest.mark.parametrize("output", ["X", "Z", "1", "15", "A. Hãy kiện chủ nhà", None, ""])
async def test_untrusted_model_output(qa, output):
    qa.llm.run_inference.return_value = output
    assert (await qa.answer(CASES[0]["question"])).startswith(NOT_FOUND_REPLY["vi"])


async def test_frame_only_speaks_faq(qa, monkeypatch):
    monkeypatch.setattr(FrameProcessor, "process_frame", AsyncMock())
    qa.push_frame = AsyncMock()
    text = "Xin giấy CT07 ở đâu?"
    context = LLMContext(messages=[{"role": "user", "content": text}])
    await qa.process_frame(LLMContextFrame(context), FrameDirection.DOWNSTREAM)
    qa.push_frame.assert_awaited_once()
    frame = qa.push_frame.await_args.args[0]
    assert isinstance(frame, TTSSpeakFrame)
    assert frame.text == next(e.answer for e in qa.kb.entries if "CT07" in e.question)
    payload = qa.llm.run_inference.await_args.args[0].messages[0]["content"]
    assert json.loads(payload)["question"] == text


async def test_timeout_does_not_speak_advice(qa):
    qa.llm.run_inference.side_effect = TimeoutError()
    assert "thử lại" in await qa.answer(CASES[0]["question"])


async def test_greeting(qa):
    assert await qa.answer("Xin chào!") == qa.cfg.greeting
    qa.llm.run_inference.assert_not_awaited()


@pytest.mark.parametrize(
    "question",
    [
        "Cái đó làm thế nào?",
        "Thủ tục ấy mất bao lâu?",
        "Thủ tục này mất bao lâu?",
        "Việc đó ở đâu?",
    ],
)
async def test_vague_reference_without_topic_asks_back(qa, question):
    assert await qa.answer(question) == "Bạn muốn hỏi về thủ tục nào?"
    qa.llm.run_inference.assert_not_awaited()


async def test_vague_reference_with_domain_term_is_not_asked_back(qa):
    assert await qa.answer("Đăng ký tạm trú này mất mấy ngày?") != "Bạn muốn hỏi về thủ tục nào?"
    qa.llm.run_inference.assert_awaited_once()


async def test_vague_follow_up_uses_previous_topic(qa):
    qa.previous_topic = "Đăng ký tạm trú mất mấy ngày thì xong?"
    answer = await qa.answer("Thủ tục này mất bao lâu?")
    payload = json.loads(qa.llm.run_inference.await_args.args[0].messages[0]["content"])
    assert payload["options"]["A"]["question"] == qa.previous_topic
    assert answer == payload["options"]["A"]["answer"]
