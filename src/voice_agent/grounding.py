"""Tra nguyên văn STT. Mô hình chỉ được chọn mục, không tự soạn lời đọc."""

import asyncio
import json
import re
from time import monotonic

from loguru import logger
from pipecat.frames.frames import LLMContextFrame, TTSSpeakFrame
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from .knowledge import normalize
from .prompts import NOT_FOUND_REPLY
from .tools import search_knowledge

# Câu chỉ trỏ tới "cái đó / thủ tục này / việc ấy" mà không nêu chủ đề cư trú nào.
VAGUE_REFERENCE = re.compile(r"\b(cai|thu tuc|viec|van de|giay to|ho so)\s+(do|ay|nay|kia)\b")
DOMAIN_TERMS = re.compile(
    r"\b(tam tru|thuong tru|luu tru|tam vang|ho khau|tach ho|cu tru|ct07|vneid)\b"
)


class GroundedQA(FrameProcessor):
    def __init__(self, kb, cfg, llm):
        super().__init__()
        self.kb, self.cfg, self.llm = kb, cfg, llm
        self.previous_topic = None

    async def answer(self, query):
        key = normalize(query)
        if key in {"chao", "xin chao", "chao ban", "alo", "hello"}:
            return self.cfg.greeting or f"Xin chào, mình là {self.cfg.agent_name}."
        if key in {"cam on", "cam on ban", "tam biet", "cam on nhe tam biet"}:
            self.previous_topic = None
            return "Cảm ơn bạn, hẹn gặp lại."
        search_query = query
        if not key or (VAGUE_REFERENCE.search(key) and not DOMAIN_TERMS.search(key)):
            if not (key and self.previous_topic):
                return "Bạn muốn hỏi về thủ tục nào?"
            # Câu nối tiếp ("thủ tục này mất bao lâu?"): tra kèm chủ đề lượt trước.
            search_query = f"{self.previous_topic} {query}"

        result = search_knowledge(self.kb, self.cfg, search_query)
        hits = result["results"]
        logger.info("search_knowledge found={} hits={}", result["found"], len(hits))
        previous, self.previous_topic = self.previous_topic, None
        refusal = NOT_FOUND_REPLY.get(self.cfg.language, NOT_FOUND_REPLY["en"])
        if self.cfg.language == "vi":
            refusal += " Bạn có thể hỏi về tạm trú hoặc thường trú."
        if not result["found"] or re.search(
            r"\b(tien coc|dat coc|doi coc|tra coc|ho chieu|giay phep lai xe)\b", key
        ):
            return refusal

        data = {
            "previous_topic": previous,
            "question": query,
            # Khóa chữ cái (A, B, C…), không dùng số: với câu hỏi "mấy ngày?", mô hình
            # từng trả "15" (số ngày trong câu trả lời) thay vì mã mục "1".
            "options": {chr(ord("A") + i): h for i, h in enumerate(hits)},
        }
        context = LLMContext(
            messages=[{"role": "user", "content": json.dumps(data, ensure_ascii=False)}]
        )
        start = monotonic()
        try:
            async with asyncio.timeout(15):
                choice = await self.llm.run_inference(context)
        except Exception as exc:
            logger.warning("FAQ selection failed: {}", type(exc).__name__)
            return "Mình chưa xử lý được câu hỏi. Bạn vui lòng thử lại sau."
        logger.info("FAQ selection elapsed={:.3f}s", monotonic() - start)
        hit = data["options"].get((choice or "").strip())
        if hit is None:
            return refusal
        self.previous_topic = hit["question"]
        return hit["answer"]

    async def process_frame(self, frame, direction):
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMContextFrame) and direction == FrameDirection.DOWNSTREAM:
            messages = frame.context.messages
            if messages and messages[-1].get("role") == "user":
                content = messages[-1].get("content")
                if isinstance(content, list):
                    content = " ".join(
                        p.get("text", "") for p in content if p.get("type") == "text"
                    )
                await self.push_frame(TTSSpeakFrame(await self.answer(content or "")))
            return
        await self.push_frame(frame, direction)
