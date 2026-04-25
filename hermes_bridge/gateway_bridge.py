"""
Bridge Hermes multi-platform gateway status into CQA-Godhead.
"""

from __future__ import annotations

import importlib.util
import logging
import os
from datetime import datetime, timezone
from typing import Any, Dict, List

logger = logging.getLogger("CQA-Godhead.GatewayBridge")

SUPPORTED_PLATFORMS = [
    "telegram",
    "discord",
    "whatsapp",
    "slack",
    "signal",
    "email",
    "dingtalk",
    "feishu",
    "wecom",
    "matrix",
    "mattermost",
    "sms",
    "homeassistant",
    "webhook",
]


class HermesGatewayBridge:
    def __init__(self):
        self._available = False
        self._gateway_runner = None
        self._connected_platforms: List[str] = []
        self._consciousness_ref = None
        self._missing_dependencies: List[str] = []
        self._init_error: str | None = None
        self._last_start_error: str | None = None
        self._runtime_layout: Dict[str, Any] = {}
        self._init()

    def _init(self):
        try:
            from core.runtime_bootstrap import ensure_runtime_files
            from hermes_bridge import is_hermes_available

            if not is_hermes_available():
                logger.info("Hermes gateway bridge running in degraded mode: runtime missing.")
                return

            dependency_map = {
                "yaml": "pyyaml",
                "aiohttp": "aiohttp",
            }
            self._missing_dependencies = [
                package_name
                for module_name, package_name in dependency_map.items()
                if importlib.util.find_spec(module_name) is None
            ]
            if self._missing_dependencies:
                logger.info(
                    "Hermes gateway bridge missing runtime dependencies: %s",
                    ", ".join(self._missing_dependencies),
                )
                return

            from gateway.config import Platform  # noqa: F401

            self._runtime_layout = ensure_runtime_files()
            self._available = True
            logger.info(
                "Hermes gateway bridge initialized with %s supported platforms.",
                len(SUPPORTED_PLATFORMS),
            )
        except Exception as exc:
            self._init_error = str(exc)
            logger.warning("Hermes gateway bridge initialization failed: %s", exc)

    def is_available(self) -> bool:
        return self._available

    def set_consciousness(self, consciousness):
        self._consciousness_ref = consciousness

    def get_supported_platforms(self) -> List[str]:
        return SUPPORTED_PLATFORMS.copy()

    def get_connected_platforms(self) -> List[str]:
        connected = set(self._connected_platforms)
        external_runtime = self._read_external_runtime_status()
        for platform_name, payload in external_runtime.get("platforms", {}).items():
            if isinstance(payload, dict) and payload.get("state") == "connected":
                connected.add(platform_name)
        return sorted(connected)

    def get_platform_status(self) -> Dict[str, str]:
        status = {}
        connected_platforms = set(self.get_connected_platforms())
        for platform in SUPPORTED_PLATFORMS:
            if platform in connected_platforms:
                status[platform] = "connected"
            elif self._check_platform_config(platform):
                status[platform] = "configured"
            else:
                status[platform] = "not_configured"
        return status

    def _read_external_runtime_status(self) -> Dict[str, Any]:
        if not self._available:
            return {}

        try:
            from gateway.status import read_runtime_status

            payload = read_runtime_status() or {}
            if not payload:
                return {}
            if payload.get("gateway_state") != "running":
                return {}

            updated_at = payload.get("updated_at")
            if isinstance(updated_at, str):
                timestamp = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
                age_seconds = (datetime.now(timezone.utc) - timestamp).total_seconds()
                if age_seconds > 300:
                    return {}
            return payload
        except Exception:
            return {}

    def _check_platform_config(self, platform: str) -> bool:
        if platform == "telegram":
            return bool(os.getenv("TELEGRAM_BOT_TOKEN"))
        if platform == "discord":
            return bool(os.getenv("DISCORD_BOT_TOKEN"))
        if platform == "whatsapp":
            return bool(os.getenv("WHATSAPP_BRIDGE_URL"))
        if platform == "slack":
            return bool(os.getenv("SLACK_BOT_TOKEN") and os.getenv("SLACK_APP_TOKEN"))
        if platform == "signal":
            return bool(os.getenv("SIGNAL_HTTP_URL") and os.getenv("SIGNAL_ACCOUNT"))
        if platform == "email":
            return bool(
                os.getenv("EMAIL_ADDRESS")
                and os.getenv("EMAIL_PASSWORD")
                and os.getenv("EMAIL_IMAP_HOST")
                and os.getenv("EMAIL_SMTP_HOST")
            )
        if platform == "dingtalk":
            return bool(os.getenv("DINGTALK_CLIENT_ID") and os.getenv("DINGTALK_CLIENT_SECRET"))
        if platform == "feishu":
            return bool(os.getenv("FEISHU_APP_ID") and os.getenv("FEISHU_APP_SECRET"))
        if platform == "wecom":
            return bool(os.getenv("WECOM_BOT_ID") and os.getenv("WECOM_SECRET"))
        if platform == "matrix":
            return bool(
                os.getenv("MATRIX_HOMESERVER")
                and (os.getenv("MATRIX_ACCESS_TOKEN") or os.getenv("MATRIX_PASSWORD"))
            )
        if platform == "mattermost":
            return bool(os.getenv("MATTERMOST_URL") and os.getenv("MATTERMOST_TOKEN"))
        if platform == "sms":
            return bool(os.getenv("TWILIO_ACCOUNT_SID") and os.getenv("TWILIO_AUTH_TOKEN"))
        if platform == "homeassistant":
            return bool(os.getenv("HASS_URL") and os.getenv("HASS_TOKEN"))
        if platform == "webhook":
            return bool(self._runtime_layout.get("webhook", {}).get("enabled"))
        return False

    def _resolve_adapter(self, platform_name: str):
        if not self._gateway_runner:
            return None

        for platform_key, adapter in self._gateway_runner.adapters.items():
            if getattr(platform_key, "value", platform_key) == platform_name:
                return adapter
        return None

    def _resolve_platform_key(self, platform_name: str):
        if not self._gateway_runner:
            return None

        for platform_key in self._gateway_runner.adapters.keys():
            if getattr(platform_key, "value", platform_key) == platform_name:
                return platform_key
        return None

    async def start_gateway(self, platforms: List[str] | None = None):
        if not self._available:
            logger.warning("Hermes gateway runtime is unavailable.")
            return False

        try:
            from core.runtime_bootstrap import ensure_runtime_files
            from gateway.config import load_gateway_config
            from gateway.run import GatewayRunner

            if self._gateway_runner:
                return True

            self._runtime_layout = ensure_runtime_files()
            config = load_gateway_config()
            self._gateway_runner = GatewayRunner(config=config)
            await self._gateway_runner.start()

            self._connected_platforms.clear()
            for platform_enum, adapter in self._gateway_runner.adapters.items():
                if adapter:
                    self._connected_platforms.append(platform_enum.value)

            if platforms:
                self._connected_platforms = [
                    name for name in self._connected_platforms if name in platforms
                ]

            self._last_start_error = None
            logger.info("Hermes gateway started on platforms: %s", self._connected_platforms)
            return True
        except Exception as exc:
            self._last_start_error = str(exc)
            logger.error("Hermes gateway start failed: %s", exc)
            self._gateway_runner = None
            self._connected_platforms.clear()
            return False

    async def stop_gateway(self):
        if not self._gateway_runner:
            return
        try:
            await self._gateway_runner.stop()
        finally:
            self._gateway_runner = None
            self._connected_platforms.clear()

    def send_notification(
        self,
        message: str,
        platform: str | None = None,
        chat_id: str | None = None,
    ) -> bool:
        if not self._available or not self._gateway_runner:
            logger.info("[gateway notification skipped] %s", message[:120])
            return False

        try:
            import asyncio

            loop = asyncio.get_running_loop()
            targets = [platform] if platform else self._connected_platforms
            for platform_name in targets:
                adapter = self._resolve_adapter(platform_name)
                if not adapter:
                    continue

                target_chat_id = chat_id
                if not target_chat_id:
                    platform_key = self._resolve_platform_key(platform_name)
                    if platform_key:
                        home_channel = self._gateway_runner.config.get_home_channel(platform_key)
                        target_chat_id = home_channel.chat_id if home_channel else None
                if not target_chat_id:
                    logger.info(
                        "Skipping notification for %s: no chat_id/home channel configured.",
                        platform_name,
                    )
                    continue

                loop.create_task(adapter.send(target_chat_id, message))
            return True
        except Exception as exc:
            logger.error("Gateway notification failed: %s", exc)
            return False

    def push_consciousness_event(self, event_type: str, data: dict):
        emoji_map = {
            "goal_completed": "goal",
            "evolution_complete": "evolution",
            "learning_complete": "learning",
            "capability_milestone": "milestone",
            "error": "error",
        }
        emoji = emoji_map.get(event_type, "event")
        message = f"[{emoji}] Godhead event: {event_type}\n{data.get('description', '')}\n"
        if "score" in data:
            message += f"Score: {data['score']}/10\n"
        if "domain" in data:
            message += f"Domain: {data['domain']}\n"
        self.send_notification(message)

    def get_stats(self) -> dict:
        from hermes_bridge import get_hermes_runtime_status

        return {
            "available": self._available,
            "runtime_ready": self._available,
            "missing_dependencies": self._missing_dependencies,
            "init_error": self._init_error,
            "last_start_error": self._last_start_error,
            "runtime": get_hermes_runtime_status(),
            "runtime_bootstrap": self._runtime_layout,
            "supported_platforms": len(SUPPORTED_PLATFORMS),
            "connected_platforms": self.get_connected_platforms(),
            "external_runtime_status": self._read_external_runtime_status(),
            "platform_status": self.get_platform_status(),
        }
