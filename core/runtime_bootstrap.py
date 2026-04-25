"""
Runtime bootstrap helpers for the embedded Hermes deployment.
"""

from __future__ import annotations

import json
import logging
import os
import secrets
from pathlib import Path
from typing import Any, Dict

from core.config import PROJECT_ROOT, settings

logger = logging.getLogger("CQA-Godhead.RuntimeBootstrap")

DEFAULT_WEBHOOK_PORT = 8644
DEFAULT_WEBHOOK_ROUTE = "cqa"
RUNTIME_STATE_FILE = ".runtime_bootstrap.json"


def _resolve_repo_path(path_value: str | Path) -> Path:
    path = Path(path_value)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path.resolve()


def _mask_secret(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 10:
        return "*" * len(value)
    return f"{value[:6]}...{value[-4:]}"


def _load_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.warning("Failed to read runtime state %s: %s", path, exc)
        return {}


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _ensure_env_file(path: Path, defaults: Dict[str, str]) -> None:
    existing: Dict[str, str] = {}
    if path.exists():
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            existing[key.strip()] = value.strip().strip('"').strip("'")

    merged = {**defaults, **existing}

    def _quote_env_value(value: str) -> str:
        return value.replace("\\", "/").replace('"', '\\"')

    lines = ["# Embedded Hermes runtime baseline"]
    for key in defaults:
        lines.append(f'{key}="{_quote_env_value(merged.get(key, ""))}"')
    for key, value in merged.items():
        if key in defaults:
            continue
        lines.append(f'{key}="{_quote_env_value(value)}"')
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _load_yaml(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        import yaml

        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return data if isinstance(data, dict) else {}
    except Exception as exc:
        logger.warning("Failed to read gateway config %s: %s", path, exc)
        return {}


def _write_yaml(path: Path, payload: Dict[str, Any]) -> None:
    import yaml

    path.write_text(
        yaml.safe_dump(payload, sort_keys=False, allow_unicode=False),
        encoding="utf-8",
    )


def ensure_runtime_files(hermes_home_path: str | Path | None = None) -> Dict[str, Any]:
    """
    Ensure the embedded Hermes runtime has a usable local configuration.

    This creates a repo-local webhook route so the merged project always has
    at least one real communication channel that can be brought online even
    when third-party bot tokens are not yet available.
    """

    hermes_home = _resolve_repo_path(
        hermes_home_path
        or os.getenv("HERMES_HOME")
        or settings.hermes_home_path
    )
    hermes_home.mkdir(parents=True, exist_ok=True)
    for dirname in ("logs", "sessions", "memories", "cron", "sandboxes"):
        (hermes_home / dirname).mkdir(parents=True, exist_ok=True)

    runtime_state_path = hermes_home / RUNTIME_STATE_FILE
    runtime_state = _load_json(runtime_state_path)

    config_path = hermes_home / "config.yaml"
    config_data = _load_yaml(config_path)
    platforms = config_data.setdefault("platforms", {})
    if not isinstance(platforms, dict):
        platforms = {}
        config_data["platforms"] = platforms

    webhook_cfg = platforms.setdefault("webhook", {})
    if not isinstance(webhook_cfg, dict):
        webhook_cfg = {}
        platforms["webhook"] = webhook_cfg

    extra = webhook_cfg.setdefault("extra", {})
    if not isinstance(extra, dict):
        extra = {}
        webhook_cfg["extra"] = extra

    routes = extra.setdefault("routes", {})
    if not isinstance(routes, dict):
        routes = {}
        extra["routes"] = routes

    route_name = (
        os.getenv("WEBHOOK_ROUTE_NAME")
        or getattr(settings, "webhook_route_name", "")
        or next(iter(routes.keys()), DEFAULT_WEBHOOK_ROUTE)
    )

    route_cfg = routes.get(route_name, {})
    if not isinstance(route_cfg, dict):
        route_cfg = {}
    routes[route_name] = route_cfg

    webhook_secret = (
        os.getenv("WEBHOOK_SECRET")
        or route_cfg.get("secret")
        or extra.get("secret")
        or runtime_state.get("webhook_secret")
        or secrets.token_urlsafe(32)
    )
    webhook_port = int(
        os.getenv("WEBHOOK_PORT")
        or extra.get("port")
        or runtime_state.get("webhook_port")
        or getattr(settings, "webhook_port", DEFAULT_WEBHOOK_PORT)
        or DEFAULT_WEBHOOK_PORT
    )
    webhook_enabled_env = os.getenv("WEBHOOK_ENABLED")
    webhook_enabled = (
        getattr(settings, "webhook_enabled", True)
        if webhook_enabled_env is None
        else webhook_enabled_env.lower() in ("1", "true", "yes")
    )

    route_cfg.setdefault("events", [])
    route_cfg.setdefault("deliver", "log")
    route_cfg.setdefault("prompt", "")
    route_cfg["secret"] = webhook_secret

    webhook_cfg["enabled"] = webhook_enabled
    extra.setdefault("host", "0.0.0.0")
    extra["port"] = webhook_port
    extra["secret"] = webhook_secret

    os.environ.setdefault("WEBHOOK_ROUTE_NAME", route_name)
    os.environ.setdefault("WEBHOOK_SECRET", webhook_secret)
    os.environ.setdefault("WEBHOOK_PORT", str(webhook_port))
    os.environ.setdefault("WEBHOOK_ENABLED", "true" if webhook_enabled else "false")

    runtime_state.update(
        {
            "webhook_secret": webhook_secret,
            "webhook_port": webhook_port,
            "webhook_route_name": route_name,
        }
    )
    _write_json(runtime_state_path, runtime_state)
    _write_yaml(config_path, config_data)
    _ensure_env_file(
        hermes_home / ".env",
        {
            "HERMES_HOME": str(hermes_home),
            "WEBHOOK_ENABLED": "true" if webhook_enabled else "false",
            "WEBHOOK_PORT": str(webhook_port),
            "WEBHOOK_ROUTE_NAME": route_name,
            "WEBHOOK_SECRET": webhook_secret,
            "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", ""),
            "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY", ""),
            "GROQ_API_KEY": os.getenv("GROQ_API_KEY", ""),
            "TOGETHER_API_KEY": os.getenv("TOGETHER_API_KEY", ""),
            "DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY", ""),
            "MOONSHOT_API_KEY": os.getenv("MOONSHOT_API_KEY", ""),
            "TELEGRAM_BOT_TOKEN": os.getenv("TELEGRAM_BOT_TOKEN", ""),
            "TELEGRAM_HOME_CHANNEL": os.getenv("TELEGRAM_HOME_CHANNEL", ""),
            "TELEGRAM_ALLOWED_USERS": os.getenv("TELEGRAM_ALLOWED_USERS", ""),
            "DISCORD_BOT_TOKEN": os.getenv("DISCORD_BOT_TOKEN", ""),
            "DISCORD_HOME_CHANNEL": os.getenv("DISCORD_HOME_CHANNEL", ""),
            "DISCORD_ALLOWED_USERS": os.getenv("DISCORD_ALLOWED_USERS", ""),
            "SLACK_BOT_TOKEN": os.getenv("SLACK_BOT_TOKEN", ""),
            "SLACK_APP_TOKEN": os.getenv("SLACK_APP_TOKEN", ""),
            "SLACK_HOME_CHANNEL": os.getenv("SLACK_HOME_CHANNEL", ""),
            "SLACK_ALLOWED_USERS": os.getenv("SLACK_ALLOWED_USERS", ""),
        },
    )

    webhook_url = f"http://127.0.0.1:{webhook_port}/webhooks/{route_name}"
    webhook_health_url = f"http://127.0.0.1:{webhook_port}/health"

    return {
        "hermes_home": str(hermes_home),
        "config_path": str(config_path),
        "runtime_state_path": str(runtime_state_path),
        "webhook": {
            "enabled": webhook_enabled,
            "route_name": route_name,
            "port": webhook_port,
            "url": webhook_url,
            "health_url": webhook_health_url,
            "secret_masked": _mask_secret(webhook_secret),
        },
    }
