"""Failure taxonomy shared by the controller and the single-task runner.

Exit codes are part of the CLI contract:
  0 = candidate produced (NOT a business gate PASS)
  1 = rejected (policy / identity / budget / invalid result)
  2 = not evaluated, blocked, or approval required
"""

from __future__ import annotations


class WorkflowError(Exception):
    exit_code = 2


class Rejected(WorkflowError, ValueError):
    """Deterministic refusal; re-running will not help without a change."""

    exit_code = 1


class NotEvaluated(WorkflowError, RuntimeError):
    """Environment/telemetry failure: no claim of success is permitted."""

    exit_code = 2


class Blocked(WorkflowError):
    """Missing permission, credential, or human decision."""

    exit_code = 2


class ApprovalRequired(Blocked):
    """A human approval is required before the pipeline may continue."""

    exit_code = 2
