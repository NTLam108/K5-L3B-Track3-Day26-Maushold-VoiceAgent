"""Xử lý người dùng im lặng (bài nâng cao D).

Pipecat phát sự kiện ``on_user_turn_idle`` khi đến lượt người dùng mà họ im lặng
``USER_IDLE_SECS`` giây. Lần đầu bot hỏi lại, lần thứ hai bot chào và kết thúc phiên.
Người dùng nói bất cứ lúc nào thì đếm lại từ đầu.

Module này thuần Python, không import Pipecat, để test nhanh.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

IDLE_PROMPT = {
    "vi": "Bạn còn câu hỏi nào không?",
    "en": "Do you have any other questions?",
}

IDLE_GOODBYE = {
    "vi": "Mình chưa nghe thấy bạn nói gì. Cảm ơn bạn đã gọi, chào bạn nhé.",
    "en": "I haven't heard from you, so I'll end the call now. Goodbye.",
}


class IdleAction(Enum):
    PROMPT = "prompt"
    GOODBYE = "goodbye"


@dataclass
class IdleTracker:
    """Đếm số lần im lặng liên tiếp và quyết định bot làm gì."""

    language: str = "vi"
    max_prompts: int = 1
    idle_count: int = 0

    def on_idle(self) -> tuple[IdleAction, str]:
        """Gọi mỗi khi Pipecat báo người dùng im lặng. Trả về hành động và câu bot nói."""
        self.idle_count += 1
        if self.idle_count <= self.max_prompts:
            return IdleAction.PROMPT, _pick(IDLE_PROMPT, self.language)
        return IdleAction.GOODBYE, _pick(IDLE_GOODBYE, self.language)

    def on_user_spoke(self) -> None:
        """Người dùng lên tiếng: lần im lặng sau lại được hỏi lại trước khi kết thúc."""
        self.idle_count = 0


def _pick(messages: dict[str, str], language: str) -> str:
    return messages.get(language, messages["en"])
