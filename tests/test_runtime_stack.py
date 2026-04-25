from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from pathlib import Path

import httpx
import yaml
from fastapi.testclient import TestClient


class EnvPatch:
    def __init__(self, **updates):
        self.updates = updates
        self.original = {}

    def __enter__(self):
        for key, value in self.updates.items():
            self.original[key] = os.environ.get(key)
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = str(value)
        return self

    def __exit__(self, exc_type, exc, tb):
        for key, value in self.original.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class RuntimeBootstrapTests(unittest.TestCase):
    def test_runtime_bootstrap_creates_webhook_route(self):
        from core.runtime_bootstrap import ensure_runtime_files

        with tempfile.TemporaryDirectory() as tmpdir:
            info = ensure_runtime_files(tmpdir)
            config_path = Path(info["config_path"])
            self.assertTrue(config_path.exists())

            payload = yaml.safe_load(config_path.read_text(encoding="utf-8"))
            route_name = info["webhook"]["route_name"]
            route = payload["platforms"]["webhook"]["extra"]["routes"][route_name]

            self.assertTrue(info["webhook"]["enabled"])
            self.assertEqual(payload["platforms"]["webhook"]["extra"]["port"], info["webhook"]["port"])
            self.assertEqual(route["deliver"], "log")
            self.assertTrue(route["secret"])


class GatewayBridgeAsyncTests(unittest.IsolatedAsyncioTestCase):
    async def test_webhook_gateway_start_stop(self):
        from hermes_bridge.gateway_bridge import HermesGatewayBridge

        tmpdir = tempfile.mkdtemp()
        try:
            with EnvPatch(
                HERMES_HOME=tmpdir,
                WEBHOOK_PORT=8864,
                WEBHOOK_ENABLED="true",
                WEBHOOK_ROUTE_NAME="cqa-test",
                WEBHOOK_SECRET="test-secret-1234567890",
            ):
                bridge = HermesGatewayBridge()
                stats = bridge.get_stats()
                self.assertTrue(stats["runtime_bootstrap"]["webhook"]["enabled"])

                started = await bridge.start_gateway()
                self.assertTrue(started)
                self.assertIn("webhook", bridge.get_connected_platforms())

                async with httpx.AsyncClient(timeout=5.0) as client:
                    response = await client.get(stats["runtime_bootstrap"]["webhook"]["health_url"])
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.json()["status"], "ok")

                await bridge.stop_gateway()
                await httpx.AsyncClient().aclose()
                self.assertEqual(bridge.get_connected_platforms(), [])
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


class WebConsoleTests(unittest.TestCase):
    def test_web_console_endpoints(self):
        from interfaces.web_chat import create_app

        app = create_app()
        with TestClient(app) as client:
            dashboard = client.get("/api/dashboard")
            self.assertEqual(dashboard.status_code, 200)
            self.assertIn("gateway", dashboard.json())

            platforms = client.get("/api/platforms")
            self.assertEqual(platforms.status_code, 200)
            self.assertIn("platform_status", platforms.json())

    def test_deployment_activation_endpoint(self):
        from core import deployment_activation as activation
        from core import config as config_module
        from core.config import settings
        from interfaces.web_chat import create_app

        tmpdir = tempfile.mkdtemp()
        project_env_path = Path(tmpdir) / ".env"
        hermes_home = Path(tmpdir) / "hermes_home"
        original_project_env_path = activation.PROJECT_ENV_PATH
        original_project_root = config_module.PROJECT_ROOT

        try:
            activation.PROJECT_ENV_PATH = project_env_path
            config_module.PROJECT_ROOT = Path(tmpdir)
            with EnvPatch(
                HERMES_HOME=str(hermes_home),
                OPENAI_API_KEY=None,
                TELEGRAM_BOT_TOKEN=None,
                SLACK_BOT_TOKEN=None,
                SLACK_APP_TOKEN=None,
            ):
                settings.reload_from_env()
                app = create_app()
                with TestClient(app) as client:
                    response = client.get("/api/deployment/credentials")
                    self.assertEqual(response.status_code, 200)

                    activated = client.post(
                        "/api/deployment/activate",
                        json={
                            "credentials": {
                                "OPENAI_API_KEY": "sk-test-1234567890",
                                "TELEGRAM_BOT_TOKEN": "123456:ABCDEF",
                                "SLACK_BOT_TOKEN": "xoxb-test-123456",
                                "SLACK_APP_TOKEN": "xapp-test-123456",
                            }
                        },
                    )
                    self.assertEqual(activated.status_code, 200)

                    payload = activated.json()
                    self.assertTrue(payload["fields"]["OPENAI_API_KEY"]["configured"])
                    self.assertTrue(payload["fields"]["TELEGRAM_BOT_TOKEN"]["configured"])
                    self.assertTrue(payload["platforms_configured"]["telegram"])
                    self.assertTrue(payload["platforms_configured"]["slack"])
                    self.assertTrue(payload["synthesis_ready"])
                    self.assertIn("OPENAI_API_KEY", project_env_path.read_text(encoding="utf-8"))
                    self.assertIn(
                        "TELEGRAM_BOT_TOKEN",
                        (hermes_home / ".env").read_text(encoding="utf-8"),
                    )
        finally:
            activation.PROJECT_ENV_PATH = original_project_env_path
            config_module.PROJECT_ROOT = original_project_root
            settings.reload_from_env()
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
