"""
Cognitive Schemas for Lily AI
Human-style planning, memory, and self-correction
"""

from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# === SECURITY ===
class SecurityLevel(str, Enum):
    SAFE = "safe"
    ASK_CONFIRM = "ask_confirm"
    DANGEROUS = "dangerous"


# === INTENTS ===
class IntentType(str, Enum):
    OPEN_WEBSITE = "open_website"
    SEARCH = "search"
    AUTOMATION_TASK = "automation_task"
    COMMUNICATION = "communication"
    SYSTEM_CONTROL = "system_control"
    FILE_OPERATION = "file_operation"
    QUESTION = "question"
    UNKNOWN = "unknown"


class TaskIntent(BaseModel):
    intent_type: IntentType
    goal: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    requires_steps: bool = False
    security_level: SecurityLevel = SecurityLevel.SAFE
    confidence: float = Field(ge=0.0, le=1.0, default=0.0)

    # Cognitive fields
    inferred_context: Optional[str] = None
    user_emotion: Optional[str] = None
    urgency: Optional[int] = Field(default=0, ge=0, le=10)

    class Config:
        use_enum_values = True


# === TOOL CALLS ===
class ToolCall(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    description: str
    expected_effect: Optional[str] = None


# === ACTION STEP ===
class ActionStep(BaseModel):
    step_number: int
    description: str
    tool_calls: List[ToolCall] = Field(default_factory=list)
    security_level: SecurityLevel = SecurityLevel.SAFE
    requires_confirmation: bool = False
    expected_outcome: str
    fallback_strategy: Optional[str] = None

    # Cognitive trace
    reasoning: Optional[str] = None
    confidence: Optional[float] = Field(default=1.0, ge=0, le=1)


# === EXECUTION PLAN ===
class ExecutionPlan(BaseModel):
    plan_id: str
    original_request: str
    intent: TaskIntent
    steps: List[ActionStep]
    estimated_time: Optional[int] = None
    requires_user_confirmation: bool = False
    created_at: Optional[str] = None
    status: str = "pending"

    # Cognitive state
    goal_summary: Optional[str] = None
    risk_level: Optional[SecurityLevel] = None
    retry_count: int = 0


# === EXECUTION RESULT ===
class ExecutionResult(BaseModel):
    success: bool
    message: str
    step_results: List[Dict[str, Any]] = Field(default_factory=list)
    error: Optional[str] = None
    execution_time: Optional[float] = None

    # Reflection
    agent_confidence: Optional[float] = None
    needs_replan: bool = False


# === MEMORY ===
class MemoryEntry(BaseModel):
    key: str
    value: Any
    category: str = "general"
    timestamp: Optional[str] = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
