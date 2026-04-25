"""
Standalone embedded Hermes platform gateway runner.
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

logger = logging.getLogger("CQA-Godhead.PlatformGateway")


async def _run_gateway_forever():
    from interfaces.agent_sdk import GodheadSDK

    sdk = GodheadSDK()
    started = await sdk.gateway_bridge.start_gateway()
    stats = sdk.gateway_bridge.get_stats()
    webhook = stats.get("runtime_bootstrap", {}).get("webhook", {})

    if not started:
        print("❌ Embedded Hermes platform gateway failed to start.")
        last_error = stats.get("last_start_error") or stats.get("init_error")
        if last_error:
            print(f"   Error: {last_error}")
        return 1

    print("🌐 Embedded Hermes platform gateway is running.")
    print(f"   Connected platforms: {', '.join(stats.get('connected_platforms', [])) or 'none'}")
    if webhook:
        print(f"   Webhook URL: {webhook.get('url')}")
        print(f"   Webhook Secret: {webhook.get('secret_masked')}")

    try:
        while True:
            await asyncio.sleep(3600)
    except KeyboardInterrupt:
        pass
    finally:
        await sdk.gateway_bridge.stop_gateway()
        print("Platform gateway stopped.")

    return 0


def start_platform_gateway():
    """Start the embedded Hermes platform gateway."""
    return asyncio.run(_run_gateway_forever())


if __name__ == "__main__":
    raise SystemExit(start_platform_gateway())
