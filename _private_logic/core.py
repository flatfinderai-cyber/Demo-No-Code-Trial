"""
_private_logic/core.py — The "Dark Room" Vault.

This module contains the proprietary algorithm stubs.  The Reflex frontend
calls execute_invention_logic() as a black-box; the internals are NEVER
serialised or sent to the client-side browser.

Security notes:
  - eval() and pickle are explicitly prohibited in this codebase.
  - All payloads are validated with Pydantic before processing.
  - bandit is run against this directory in CI before every deploy.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, field_validator


# ---------------------------------------------------------------------------
# Pydantic models for input / output validation
# ---------------------------------------------------------------------------

class InventionPayload(BaseModel):
    """Validated input envelope for the proprietary engine."""

    operation: str
    parameters: dict[str, Any] = {}

    @field_validator("operation")
    @classmethod
    def operation_must_be_non_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("operation must not be empty")
        return value.strip()


class InventionResult(BaseModel):
    """Validated output envelope returned by the proprietary engine."""

    status: str
    output: dict[str, Any] = {}
    message: str = ""


# ---------------------------------------------------------------------------
# Public entry-point (black-box stub)
# ---------------------------------------------------------------------------

def execute_invention_logic(payload: dict) -> dict:
    """
    Black-box entry-point for proprietary algorithms.

    The Reflex UI passes an untyped dict; this function validates it with
    Pydantic, runs the (stubbed) proprietary processing, and returns a
    validated result dict.  Replace the stub body with real logic without
    changing the public signature.

    Args:
        payload: Raw dict with at least an ``operation`` key.

    Returns:
        A dict matching the InventionResult schema.
    """
    validated_input = InventionPayload(**payload)

    # ------------------------------------------------------------------
    # ██████████████████████  PROPRIETARY LOGIC  ███████████████████████
    # Replace the lines below with real algorithms.  Do NOT use eval()
    # or pickle anywhere in this file.
    # ------------------------------------------------------------------
    result = InventionResult(
        status="ok",
        output={"echo": validated_input.parameters},
        message=f"Stub executed operation='{validated_input.operation}' successfully.",
    )
    # ------------------------------------------------------------------

    return result.model_dump()
