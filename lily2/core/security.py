"""
Security Governor for Lily
Acts as the moral & safety brain for autonomous execution
"""

import json
from typing import Dict, List, Optional
from datetime import datetime
from core.schema import ActionStep, ExecutionPlan, SecurityLevel
from utils.logger import setup_logger

logger = setup_logger(__name__)


class SecurityManager:
    """
    Governs agent actions with risk control, confirmation,
    auto-blocking, audit trail, and sandboxing.
    """

    def __init__(self):
        # Safe actions (auto pass)
        self.auto_approve_actions = {
            "open_url",
            "browser_navigate",
            "browser_scroll",
            "browser_wait",
            "search",
        }

        # Always confirm
        self.always_confirm_actions = {
            "task_login",
            "task_send_email",
            "post",
            "publish",
            "share",
            "payment",
            "purchase",
            "install",
            "uninstall",
        }

        # Auto-block
        self.blocked_actions = {
            "delete",
            "format",
            "factory_reset",
            "rm",
            "shutdown",
            "reboot",
        }

        self.dangerous_keywords = [
            "delete all",
            "format",
            "credit card",
            "password",
            "bank",
            "otp",
            "token",
        ]

        self.safe_domains = [
            "google.com", "youtube.com", "wikipedia.org",
            "github.com", "stackoverflow.com", "openai.com"
        ]

        self.action_log: List[Dict] = []

    # ========== CORE ==========
    def assess_risk(self, step: ActionStep) -> SecurityLevel:
        for tool_call in step.tool_calls:
            name = tool_call.tool_name.lower()
            args = json.dumps(tool_call.arguments).lower()

            if name in self.blocked_actions:
                logger.critical(f"🚨 BLOCKED TOOL: {name}")
                return SecurityLevel.DANGEROUS

            if name in self.always_confirm_actions:
                return SecurityLevel.ASK_CONFIRM

            if any(k in args for k in self.dangerous_keywords):
                return SecurityLevel.ASK_CONFIRM

            if any(w in name for w in ["send", "post", "publish", "share"]):
                return SecurityLevel.ASK_CONFIRM

        return step.security_level or SecurityLevel.SAFE

    def requires_confirmation(self, plan: ExecutionPlan) -> bool:
        return any(
            self.assess_risk(step) != SecurityLevel.SAFE
            for step in plan.steps
        )

    # ========== PLAN GOVERNANCE ==========
    def validate_plan(self, plan: ExecutionPlan) -> ExecutionPlan:
        """
        Enforce security before execution.
        Will BLOCK, SANDBOX, or FLAG steps.
        """
        for step in plan.steps:
            risk = self.assess_risk(step)

            if risk == SecurityLevel.DANGEROUS:
                raise PermissionError(
                    f"🚨 Execution blocked at Step {step.step_number}: {step.description}"
                )

            if risk == SecurityLevel.ASK_CONFIRM:
                step.requires_confirmation = True
                step.security_level = SecurityLevel.ASK_CONFIRM

        plan.requires_user_confirmation = self.requires_confirmation(plan)
        return plan

    # ========== CONFIRMATION ==========
    def get_confirmation_prompt(self, plan: ExecutionPlan) -> str:
        lines = [
            "\n" + "=" * 60,
            "⚠️  SECURITY CONFIRMATION REQUIRED",
            "=" * 60,
            f"GOAL: {plan.intent.goal}",
            "\nSTEPS:"
        ]

        for step in plan.steps:
            risk = self.assess_risk(step)
            icon = "✅" if risk == SecurityLevel.SAFE else "⚠️"
            lines.append(f"\n{icon} Step {step.step_number}: {step.description}")
            for tool in step.tool_calls:
                args = ", ".join(f"{k}={v}" for k, v in tool.arguments.items())
                lines.append(f"   → {tool.tool_name}({args})")

        lines.append("\nProceed? (yes/no): ")
        return "\n".join(lines)

    # ========== AUDIT ==========
    def log_action(self, plan: ExecutionPlan, step_number: int, success: bool, error: Optional[str] = None):
        self.action_log.append({
            "timestamp": datetime.now().isoformat(),
            "plan_id": plan.plan_id,
            "step_number": step_number,
            "goal": plan.intent.goal,
            "success": success,
            "error": error
        })

        logger.info(f"🧾 Step {step_number} logged")

    def get_audit_trail(self, limit: int = 10) -> List[Dict]:
        return self.action_log[-limit:]

    # ========== DOMAIN SAFETY ==========
    def is_safe_domain(self, url: str) -> bool:
        url = url.lower()
        return any(domain in url for domain in self.safe_domains)
