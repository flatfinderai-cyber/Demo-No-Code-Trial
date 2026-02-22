"""
automator_app.py — Rube Goldberg Automator Dashboard.

Pure-Python 3.12+ Reflex application.
No Node.js, no npm, no JavaScript frameworks.

Architecture:
  - FactoryState  : centralised Reflex State with auth / subscription guards.
  - Webhook stub  : Lemon Squeezy signature verification helper.
  - UI            : single-page dashboard wired to FactoryState event handlers.

Security:
  - eval() and pickle are prohibited.
  - All external payloads validated with Pydantic.
  - bandit is run in CI before every deploy.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import subprocess
from typing import Any

import reflex as rx
import yaml
from pydantic import BaseModel, field_validator

from _private_logic.core import execute_invention_logic
from palette import P

# ---------------------------------------------------------------------------
# Load config
# ---------------------------------------------------------------------------

_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.yaml")

with open(_CONFIG_PATH, encoding="utf-8") as _f:
    _CFG: dict = yaml.safe_load(_f)

ALLOWED_TARGETS: list[str] = _CFG["automator"]["allowed_targets"]
VAULT_PATH: str = _CFG["automator"]["vault_path"]
GCP_SERVICE: str = _CFG["automator"]["gcp_service_name"]
GCP_REGION: str = _CFG["automator"]["gcp_region"]

# ---------------------------------------------------------------------------
# Validate config values at startup to prevent command injection
# ---------------------------------------------------------------------------

import re as _re

def _validate_config() -> None:
    """Raise ValueError if any config value contains unsafe characters."""
    _safe_path = _re.compile(r'^[\w./\-]+$')
    _safe_name = _re.compile(r'^[a-z0-9][a-z0-9\-]*[a-z0-9]$')

    if not _safe_path.match(VAULT_PATH):
        raise ValueError(f"Unsafe vault_path in config.yaml: {VAULT_PATH!r}")
    if not _safe_name.match(GCP_SERVICE):
        raise ValueError(f"Unsafe gcp_service_name in config.yaml: {GCP_SERVICE!r}")
    if not _safe_name.match(GCP_REGION):
        raise ValueError(f"Unsafe gcp_region in config.yaml: {GCP_REGION!r}")

_validate_config()

# ---------------------------------------------------------------------------
# Lemon Squeezy webhook verification helper
# ---------------------------------------------------------------------------

class LemonWebhookPayload(BaseModel):
    """Validated shape of a Lemon Squeezy webhook body."""

    meta: dict[str, Any]
    data: dict[str, Any]

    @field_validator("meta")
    @classmethod
    def meta_must_have_event(cls, value: dict) -> dict:
        if "event_name" not in value:
            raise ValueError("meta.event_name is required")
        return value


def verify_lemon_squeezy_signature(
    raw_body: bytes,
    signature_header: str,
    secret: str,
) -> bool:
    """
    Verify a Lemon Squeezy webhook HMAC-SHA256 signature.

    Args:
        raw_body:          Raw request body bytes.
        signature_header:  Value of the ``X-Signature`` header.
        secret:            Webhook signing secret from Lemon Squeezy dashboard.

    Returns:
        True if the signature is valid, False otherwise.
    """
    expected = hmac.new(
        secret.encode(),
        raw_body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature_header)


# ---------------------------------------------------------------------------
# Pydantic model for deploy command inputs
# ---------------------------------------------------------------------------

class DeployConfig(BaseModel):
    """Validated deployment configuration."""

    target: str

    @field_validator("target")
    @classmethod
    def target_must_be_allowed(cls, value: str) -> str:
        if value not in ALLOWED_TARGETS:
            raise ValueError(
                f"target '{value}' is not in allowed_targets: {ALLOWED_TARGETS}"
            )
        return value


# ---------------------------------------------------------------------------
# Reflex State
# ---------------------------------------------------------------------------

class FactoryState(rx.State):
    """
    Central state for the Automator Factory Dashboard.

    Guards:
      is_authenticated        — set by SIWE / WalletConnect flow.
      has_active_subscription — set after Lemon Squeezy webhook confirms payment.

    The factory cannot be started unless both flags are True.
    """

    # ── Auth / subscription ──────────────────────────────────────────────
    is_authenticated: bool = False
    has_active_subscription: bool = False
    wallet_address: str = ""

    # ── UI state ─────────────────────────────────────────────────────────
    blueprint: str = ""
    audit_output: str = ""
    engine_output: str = ""
    deploy_log: str = ""
    selected_target: str = ALLOWED_TARGETS[0]
    status_message: str = "Welcome — connect your wallet to begin."

    # ── Internal guard ────────────────────────────────────────────────────
    @property
    def factory_ready(self) -> bool:
        """Return True only when auth AND subscription are both active."""
        return self.is_authenticated and self.has_active_subscription

    # ── SIWE / WalletConnect stub ─────────────────────────────────────────
    def connect_wallet(self) -> None:
        """
        SIWE (Sign-In with Ethereum) / WalletConnect authentication stub.

        In production, replace the body with:
          1. Generate a nonce and present a SIWE message.
          2. Request a wallet signature via WalletConnect.
          3. Verify the signature server-side (e.g. with siwe-python).
          4. Set self.wallet_address and self.is_authenticated = True.
        """
        # STUB — simulates a successful wallet connection for local dev.
        self.wallet_address = "0xDemoWallet…"
        self.is_authenticated = True
        self.status_message = f"✅ Wallet connected: {self.wallet_address}"

    def disconnect_wallet(self) -> None:
        """Clear authentication state."""
        self.wallet_address = ""
        self.is_authenticated = False
        self.has_active_subscription = False
        self.status_message = "Wallet disconnected."

    # ── Lemon Squeezy subscription stub ──────────────────────────────────
    def activate_subscription(self) -> None:
        """
        Called after a verified Lemon Squeezy ``subscription_created`` webhook.

        In production this is triggered from your API endpoint (not from the
        UI directly) after verify_lemon_squeezy_signature() passes.
        """
        if not self.is_authenticated:
            self.status_message = "⚠️  Connect wallet before activating subscription."
            return
        # STUB — simulates a paid subscription for local dev.
        self.has_active_subscription = True
        self.status_message = "✅ Subscription active — factory unlocked."

    # ── Assembly-line event handlers ─────────────────────────────────────
    def read_blueprint(self) -> None:
        """Domino 1 — Read and display config.yaml."""
        if not self.factory_ready:
            self.status_message = "🔒 Factory locked. Authenticate and subscribe first."
            return
        try:
            with open(_CONFIG_PATH, encoding="utf-8") as fh:
                self.blueprint = fh.read()
            self.status_message = "📐 Blueprint loaded."
        except OSError as exc:
            self.blueprint = f"Error reading config: {exc}"
            self.status_message = "❌ Blueprint read failed."

    def run_security_audit(self) -> None:
        """Domino 2 — Run bandit against the Vault and display results."""
        if not self.factory_ready:
            self.status_message = "🔒 Factory locked. Authenticate and subscribe first."
            return
        try:
            result = subprocess.run(  # noqa: S603
                ["bandit", "-r", VAULT_PATH],
                capture_output=True,
                text=True,
                timeout=60,
            )
            self.audit_output = result.stdout + result.stderr
            self.status_message = "🔍 Security audit complete."
        except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
            self.audit_output = f"Audit error: {exc}"
            self.status_message = "❌ Audit failed."

    def test_engine(self) -> None:
        """Domino 3 — Pass a dummy payload through the proprietary engine."""
        if not self.factory_ready:
            self.status_message = "🔒 Factory locked. Authenticate and subscribe first."
            return
        dummy_payload = {"operation": "self_test", "parameters": {"ping": True}}
        try:
            result = execute_invention_logic(dummy_payload)
            self.engine_output = str(result)
            self.status_message = "⚙️  Engine test complete."
        except Exception as exc:  # noqa: BLE001
            self.engine_output = f"Engine error: {exc}"
            self.status_message = "❌ Engine test failed."

    def set_target(self, target: str) -> None:
        """Update the selected deployment target."""
        self.selected_target = target

    def deploy(self) -> None:
        """Domino 4 — Deploy the application to the selected target."""
        if not self.factory_ready:
            self.status_message = "🔒 Factory locked. Authenticate and subscribe first."
            return
        try:
            validated = DeployConfig(target=self.selected_target)
        except ValueError as exc:
            self.deploy_log = f"Validation error: {exc}"
            self.status_message = "❌ Deploy validation failed."
            return

        commands: dict[str, list[str]] = {
            "GCP": [
                "gcloud",
                "run",
                "deploy",
                GCP_SERVICE,
                f"--region={GCP_REGION}",
                "--source=.",
                "--allow-unauthenticated",
            ],
            "Vercel": ["vercel", "--prod", "--yes"],
            "Firebase": ["firebase", "deploy", "--only", "hosting"],
        }

        cmd = commands[validated.target]
        self.status_message = f"🚀 Deploying to {validated.target}…"
        try:
            result = subprocess.run(  # noqa: S603
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
            )
            self.deploy_log = result.stdout + result.stderr
            self.status_message = (
                f"✅ Deployed to {validated.target}."
                if result.returncode == 0
                else f"❌ Deploy to {validated.target} failed (exit {result.returncode})."
            )
        except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
            self.deploy_log = f"Deploy error: {exc}"
            self.status_message = "❌ Deploy command failed."


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------

def _section_heading(text: str) -> rx.Component:
    return rx.heading(
        text,
        size="4",
        margin_top="1.5em",
        margin_bottom="0.5em",
        color=P.POWDER_BLUE,
    )


def _output_box(content: str) -> rx.Component:
    return rx.box(
        rx.text(content, white_space="pre-wrap", font_size="0.8em"),
        border=f"1px solid {P.PACIFIC_BLUE}",
        border_radius="6px",
        padding="0.75em",
        background=P.CARBON_BLACK,
        color=P.WHITE,
        min_height="80px",
        width="100%",
        overflow_y="auto",
        max_height="300px",
    )


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

def index() -> rx.Component:
    """Main Automator Dashboard page."""
    return rx.box(
        # ── Header ──────────────────────────────────────────────────────
        rx.hstack(
            rx.heading("⚙️  Rube Goldberg Automator", size="6"),
            rx.spacer(),
            rx.cond(
                FactoryState.is_authenticated,
                rx.hstack(
                    rx.badge(
                        FactoryState.wallet_address,
                        color_scheme="green",
                        variant="soft",
                    ),
                    rx.button(
                        "Disconnect",
                        on_click=FactoryState.disconnect_wallet,
                        color_scheme="red",
                        variant="soft",
                        size="2",
                    ),
                ),
                rx.button(
                    "🦊 Connect Wallet (SIWE)",
                    on_click=FactoryState.connect_wallet,
                    color_scheme="blue",
                    size="2",
                ),
            ),
            width="100%",
            padding="1em",
            background=P.BALTIC_BLUE,
            border_bottom=f"1px solid {P.PACIFIC_BLUE}",
        ),

        # ── Status bar ──────────────────────────────────────────────────
        rx.box(
            rx.text(FactoryState.status_message, font_size="0.9em", color=P.POWDER_BLUE),
            padding="0.5em 1em",
            background=P.CARBON_BLACK,
            border_bottom=f"1px solid {P.PACIFIC_BLUE}",
        ),

        # ── Main content ─────────────────────────────────────────────────
        rx.box(
            # Subscription unlock (demo button)
            rx.cond(
                ~FactoryState.has_active_subscription,
                rx.callout(
                    rx.text(
                        "No active subscription. "
                        "Click below to simulate Lemon Squeezy activation (dev mode)."
                    ),
                    rx.button(
                        "💳 Activate Subscription (Dev Stub)",
                        on_click=FactoryState.activate_subscription,
                        color_scheme="amber",
                        margin_top="0.5em",
                    ),
                    color="amber",
                    icon="triangle_alert",
                    margin_bottom="1em",
                ),
                rx.box(),  # empty when subscribed
            ),

            # ── Domino 1: Blueprint ──────────────────────────────────────
            _section_heading("📐 Domino 1 — Read Blueprint"),
            rx.button(
                "Read Blueprint",
                on_click=FactoryState.read_blueprint,
                color_scheme="blue",
                disabled=~FactoryState.factory_ready,
            ),
            _output_box(FactoryState.blueprint),

            # ── Domino 2: Security Audit ─────────────────────────────────
            _section_heading("🔍 Domino 2 — Security Audit"),
            rx.button(
                "Run Security Audit (bandit)",
                on_click=FactoryState.run_security_audit,
                color_scheme="orange",
                disabled=~FactoryState.factory_ready,
            ),
            _output_box(FactoryState.audit_output),

            # ── Domino 3: Test Engine ────────────────────────────────────
            _section_heading("⚙️  Domino 3 — Test Engine"),
            rx.button(
                "Test Engine",
                on_click=FactoryState.test_engine,
                color_scheme="green",
                disabled=~FactoryState.factory_ready,
            ),
            _output_box(FactoryState.engine_output),

            # ── Domino 4: Deploy ─────────────────────────────────────────
            _section_heading("🚀 Domino 4 — Deploy"),
            rx.hstack(
                rx.select(
                    ALLOWED_TARGETS,
                    value=FactoryState.selected_target,
                    on_change=FactoryState.set_target,
                    disabled=~FactoryState.factory_ready,
                ),
                rx.button(
                    "Deploy",
                    on_click=FactoryState.deploy,
                    color_scheme="violet",
                    disabled=~FactoryState.factory_ready,
                ),
            ),
            _output_box(FactoryState.deploy_log),

            padding="1.5em",
            max_width="860px",
            margin="0 auto",
        ),

        background=P.CARBON_BLACK,
        color=P.WHITE,
        min_height="100vh",
        font_family="'JetBrains Mono', 'Fira Code', monospace",
    )


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = rx.App(
    theme=rx.theme(
        appearance="dark",
        accent_color="blue",
    ),
)
app.add_page(index, route="/", title="Rube Goldberg Automator")
