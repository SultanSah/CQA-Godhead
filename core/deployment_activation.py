"""
Deployment activation helpers for runtime credential provisioning.
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from typing import Any, Dict

from core.config import PROJECT_ROOT, settings
from core.runtime_bootstrap import ensure_runtime_files


FIELD_SPECS: Dict[str, Dict[str, Any]] = {
    "OPENAI_API_KEY": {"label": "OpenAI API Key", "secret": True, "category": "providers"},
    "ANTHROPIC_API_KEY": {"label": "Anthropic API Key", "secret": True, "category": "providers"},
    "GROQ_API_KEY": {"label": "Groq API Key", "secret": True, "category": "providers"},
    "TOGETHER_API_KEY": {"label": "Together API Key", "secret": True, "category": "providers"},
    "DEEPSEEK_API_KEY": {"label": "DeepSeek API Key", "secret": True, "category": "providers"},
    "MOONSHOT_API_KEY": {"label": "Moonshot API Key", "secret": True, "category": "providers"},
    "TELEGRAM_BOT_TOKEN": {"label": "Telegram Bot Token", "secret": True, "category": "telegram"},
    "TELEGRAM_HOME_CHANNEL": {"label": "Telegram Home Channel", "secret": False, "category": "telegram"},
    "TELEGRAM_ALLOWED_USERS": {"label": "Telegram Allowed Users", "secret": False, "category": "telegram"},
    "DISCORD_BOT_TOKEN": {"label": "Discord Bot Token", "secret": True, "category": "discord"},
    "DISCORD_HOME_CHANNEL": {"label": "Discord Home Channel", "secret": False, "category": "discord"},
    "DISCORD_ALLOWED_USERS": {"label": "Discord Allowed Users", "secret": False, "category": "discord"},
    "SLACK_BOT_TOKEN": {"label": "Slack Bot Token", "secret": True, "category": "slack"},
    "SLACK_APP_TOKEN": {"label": "Slack App Token", "secret": True, "category": "slack"},
    "SLACK_HOME_CHANNEL": {"label": "Slack Home Channel", "secret": False, "category": "slack"},
    "SLACK_ALLOWED_USERS": {"label": "Slack Allowed Users", "secret": False, "category": "slack"},
}


PROJECT_ENV_PATH = PROJECT_ROOT / ".env"


def _quote_env_value(value: str) -> str:
    return value.replace("\\", "/").replace('"', '\\"')


def _mask_value(key: str, value: str) -> str:
    if not value:
        return ""
    if not FIELD_SPECS.get(key, {}).get("secret"):
        return value
    if len(value) <= 10:
        return "*" * len(value)
    return f"{value[:6]}...{value[-4:]}"


def _write_env_updates(path: Path, updates: Dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    original_lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    output_lines = []
    seen = set()

    for raw_line in original_lines:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            output_lines.append(raw_line)
            continue

        key, _, _ = raw_line.partition("=")
        env_key = key.strip()
        if env_key not in updates:
            output_lines.append(raw_line)
            continue

        seen.add(env_key)
        value = updates[env_key]
        if value == "":
            continue
        output_lines.append(f'{env_key}="{_quote_env_value(value)}"')

    for key, value in updates.items():
        if key in seen or value == "":
            continue
        if output_lines and output_lines[-1].strip():
            output_lines.append("")
        output_lines.append(f'{key}="{_quote_env_value(value)}"')

    final_text = "\n".join(output_lines).rstrip()
    path.write_text((final_text + "\n") if final_text else "", encoding="utf-8")


def _apply_process_environment(updates: Dict[str, str]) -> None:
    for key, value in updates.items():
        if value == "":
            os.environ.pop(key, None)
        else:
            os.environ[key] = value


def _platform_flags() -> Dict[str, bool]:
    return {
        "telegram": bool(os.getenv("TELEGRAM_BOT_TOKEN")),
        "discord": bool(os.getenv("DISCORD_BOT_TOKEN")),
        "slack": bool(os.getenv("SLACK_BOT_TOKEN") and os.getenv("SLACK_APP_TOKEN")),
        "webhook": os.getenv("WEBHOOK_ENABLED", "true").lower() == "true",
    }


def _field_state() -> Dict[str, Dict[str, Any]]:
    payload: Dict[str, Dict[str, Any]] = {}
    for key, spec in FIELD_SPECS.items():
        value = os.getenv(key, "")
        payload[key] = {
            "label": spec["label"],
            "category": spec["category"],
            "configured": bool(value),
            "masked": _mask_value(key, value),
        }
    return payload


def get_activation_status() -> Dict[str, Any]:
    runtime = ensure_runtime_files()
    synthesis_ready = bool(importlib.util.find_spec("litellm")) and settings.has_any_api_key()
    warnings = []

    if not synthesis_ready:
        warnings.append("No supported model provider key is configured. Synthesis remains in Mock mode.")
    if os.getenv("SLACK_BOT_TOKEN") and not os.getenv("SLACK_APP_TOKEN"):
        warnings.append("Slack activation also requires SLACK_APP_TOKEN.")
    if os.getenv("TELEGRAM_BOT_TOKEN") and not os.getenv("TELEGRAM_ALLOWED_USERS"):
        warnings.append("Telegram bot token is set, but TELEGRAM_ALLOWED_USERS is still empty.")
    if os.getenv("DISCORD_BOT_TOKEN") and not os.getenv("DISCORD_ALLOWED_USERS"):
        warnings.append("Discord bot token is set, but DISCORD_ALLOWED_USERS is still empty.")

    return {
        "fields": _field_state(),
        "providers_configured": settings.get_available_providers(),
        "platforms_configured": _platform_flags(),
        "synthesis_ready": synthesis_ready,
        "synthesis_mode": "Real" if synthesis_ready else "Mock",
        "runtime_bootstrap": runtime,
        "project_env_path": str(PROJECT_ENV_PATH),
        "hermes_env_path": str(Path(runtime["hermes_home"]) / ".env"),
        "warnings": warnings,
    }


def apply_activation_updates(updates: Dict[str, Any]) -> Dict[str, Any]:
    sanitized: Dict[str, str] = {}
    ignored = []

    for key, value in (updates or {}).items():
        if key not in FIELD_SPECS:
            ignored.append(key)
            continue
        sanitized[key] = "" if value is None else str(value).strip()

    if sanitized:
        _write_env_updates(PROJECT_ENV_PATH, sanitized)
        _apply_process_environment(sanitized)
        settings.reload_from_env()
        ensure_runtime_files()

    status = get_activation_status()
    status.update(
        {
            "applied": True,
            "updated_keys": sorted(sanitized.keys()),
            "ignored_keys": sorted(ignored),
        }
    )
    return status
