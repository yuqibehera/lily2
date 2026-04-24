"""
Autonomous Cognitive Planner
Human-like Think → Plan → Act → Observe → Repair loop
Model-agnostic (Groq / Gemini / Local LLM later)
"""

import json
import asyncio
import uuid
from datetime import datetime
from typing import List
from groq import Groq
from config import settings
from core.schema import (
    TaskIntent, ExecutionPlan, ActionStep, ToolCall, SecurityLevel
)
from utils.logger import setup_logger

logger = setup_logger(__name__)


class AutonomousPlanner:
    """
    Human-style planner:
    - understands vague instructions
    - reasons like a person
    - adapts when something fails
    """

    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL

    async def create_plan(self, intent: TaskIntent, user_input: str) -> ExecutionPlan:
        logger.info(f"🧠 Planning like a human for: {user_input}")

        reasoning = await self._reason(user_input)
        steps = await self._plan(user_input, reasoning)

        requires_confirmation = any(
            s.security_level in [SecurityLevel.ASK_CONFIRM, SecurityLevel.DANGEROUS]
            for s in steps
        )

        return ExecutionPlan(
            plan_id=str(uuid.uuid4()),
            original_request=user_input,
            intent=intent,
            steps=steps,
            requires_user_confirmation=requires_confirmation,
            created_at=datetime.now().isoformat(),
            status="pending"
        )

    async def _reason(self, user_input: str) -> str:
        prompt = f"""
You are a human assistant sitting next to the user.
They said: "{user_input}"

Explain in 3 short lines what they want and how a human would do it.
"""
        r = await asyncio.to_thread(
            self.client.chat.completions.create,
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            max_tokens=200
        )
        return r.choices[0].message.content.strip()

    async def _plan(self, user_input: str, reasoning: str) -> List[ActionStep]:
        prompt = f"""
You are an autonomous digital worker.

USER: {user_input}
REASONING: {reasoning}

You can:
- open apps
- open websites
- click
- type
- press keys
- scroll
- wait and observe

Create a step-by-step plan like a human would.

Return ONLY JSON list of steps.

Each step:
{{
  "step_number": 1,
  "description": "...",
  "tool_calls": [
    {{
      "tool_name": "...",
      "arguments": {{}},
      "description": "..."
    }}
  ],
  "security_level": "safe | ask_confirm | dangerous",
  "requires_confirmation": false,
  "expected_outcome": "..."
}}
"""

        r = await asyncio.to_thread(
            self.client.chat.completions.create,
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.25,
            max_tokens=1800
        )

        text = r.choices[0].message.content
        return self._parse(text)

    def _parse(self, text: str) -> List[ActionStep]:
        try:
            if "```" in text:
                text = text.split("```")[1].split("```")[0]

            data = json.loads(text)
            steps = []

            for s in data:
                tool_calls = [ToolCall(**t) for t in s.get("tool_calls", [])]
                
                # Normalize security level to avoid validation errors
                sl = s.get("security_level", "safe").lower()
                if sl == "sensitive": sl = "ask_confirm"
                if sl not in ["safe", "ask_confirm", "dangerous"]:
                    sl = "ask_confirm" # Default to safe side
                
                steps.append(ActionStep(
                    step_number=s["step_number"],
                    description=s["description"],
                    tool_calls=tool_calls,
                    security_level=sl,
                    requires_confirmation=s.get("requires_confirmation", False),
                    expected_outcome=s.get("expected_outcome", ""),
                    fallback_strategy=s.get("fallback_strategy")
                ))
            return steps

        except Exception as e:
            logger.error(f"Planner failed, fallback: {e}")
            return []

    async def replan_with_error(self, plan, failed_step, error):
        logger.warning(f"🔁 Replanning like a human: {error}")

        prompt = f"""
We failed at step {failed_step}.

ERROR: {error}
GOAL: {plan.intent.goal}

Fix the plan like a human would.
Return new JSON steps only.
"""

        r = await asyncio.to_thread(
            self.client.chat.completions.create,
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=1500
        )

        new_steps = self._parse(r.choices[0].message.content)
        plan.steps = plan.steps[:failed_step-1] + new_steps
        plan.status = "replanned"
        return plan
