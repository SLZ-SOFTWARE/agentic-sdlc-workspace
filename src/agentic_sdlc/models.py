"""Validated domain contracts."""
from __future__ import annotations

from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field


class WorkflowState(StrEnum):
    DISCOVERED = "DISCOVERED"
    REFINING = "REFINING"
    AWAITING_REFINEMENT_APPROVAL = "AWAITING_REFINEMENT_APPROVAL"
    IMPLEMENTING = "IMPLEMENTING"
    VALIDATING = "VALIDATING"
    AWAITING_FINAL_APPROVAL = "AWAITING_FINAL_APPROVAL"
    READY_TO_PUSH = "READY_TO_PUSH"
    PUSHED = "PUSHED"
    PULL_REQUEST_OPEN = "PULL_REQUEST_OPEN"
    COMPLETED = "COMPLETED"
    BLOCKED = "BLOCKED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class Refinement(BaseModel):
    model_config = ConfigDict(extra="forbid")
    issue_key: str = Field(min_length=1)
    problem: str
    functional_requirements: list[str]
    non_functional_requirements: list[str]
    acceptance_criteria: list[str]
    dependencies: list[str]
    technical_impacts: list[str]
    potentially_affected_components: list[str]
    implementation_strategy: str
    test_strategy: str
    risks: list[str]
    complexity: str


class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    execution_id: str
    gate: str
    approved_by: str = Field(min_length=1)
    approved: bool
    comment: str = ""
