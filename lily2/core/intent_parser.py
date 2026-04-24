"""
Cognitive Intent Engine
Human-like understanding (goal-first, not keyword-first)
Model-agnostic, typo tolerant, self-verifying
"""

import json
import asyncio
from difflib import get_close_matches
from groq import Groq
from config import settings
from core.schema import TaskIntent, IntentType, SecurityLevel
from utils.logger import setup_logger

logger = setup_logger(__name__)


class IntentParser:
    """
    Interprets what the user MEANS, not just what they say.
    """

    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.fast_model = "llama-3.1-8b-instant"

        self.common_words = [
            "open", "search", "login", "send", "message", "create", "delete",
            "gmail", "youtube", "google", "project", "file", "website"
        ]

    def _soft_fix(self, text: str) -> str:
        words = text.split()
        fixed = []
        for w in words:
            m = get_close_matches(w.lower(), self.common_words, n=1, cutoff=0.8)
            fixed.append(m[0] if m else w)
        return " ".join(fixed)

    async def parse(self, user_input: str) -> TaskIntent:
        logger.info(f"🧠 Understanding: {user_input}")

        cleaned = self._soft_fix(user_input)

        prompt = f"""
You are a human assistant.

User said: "{cleaned}"

Your job:
1. Understand their REAL goal
2. Decide if this is simple or multi-step
3. Judge safety risk
4. Extract key entities

Respond ONLY as JSON:

{{
  "intent_type": "open_website | search | automation_task | communication | file_operation | system_control | question | unknown",
  "goal": "short human description",
  "parameters": {{"key": "value"}},
  "requires_steps": true/false,
  "security_level": "safe | ask_confirm | dangerous",
  "confidence": 0.0-1.0
}}
"""

        try:
            r = await asyncio.to_thread(
                self.client.chat.completions.create,
                model=self.fast_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.15,
                max_tokens=400
            )

            data = json.loads(r.choices[0].message.content.strip())
            intent = TaskIntent(**data)

            # Self check
            if intent.confidence < 0.4:
                logger.warning("Low confidence → fallback reasoning")
                return self._fallback(user_input)

            return intent

        except Exception as e:
            logger.error(f"Intent engine failed: {e}")
            return self._fallback(user_input)

    def _fallback(self, text: str) -> TaskIntent:
        t = text.lower()

        if "open" in t or "go to" in t:
            return TaskIntent(IntentType.OPEN_WEBSITE, text, {}, False, SecurityLevel.SAFE, 0.5)
        if "search" in t or "find" in t:
            return TaskIntent(IntentType.SEARCH, text, {}, False, SecurityLevel.SAFE, 0.5)
        if "send" in t or "email" in t:
            return TaskIntent(IntentType.COMMUNICATION, text, {}, True, SecurityLevel.ASK_CONFIRM, 0.5)
        if "delete" in t:
            return TaskIntent(IntentType.FILE_OPERATION, text, {}, True, SecurityLevel.DANGEROUS, 0.5)

        return TaskIntent(IntentType.UNKNOWN, text, {}, False, SecurityLevel.SAFE, 0.3)
