# Hermes Integration

`hermes-agent` is now vendored into this repository at [vendor/hermes-agent](../vendor/hermes-agent).

## What changed

- CQA-Godhead now resolves Hermes from the embedded vendor copy first.
- Hermes state defaults to `data/hermes_home/`, so memory, skills, and gateway config stay inside the project.
- The bridge exposes runtime metadata: source, root path, home path, and dependency readiness.
- The web management console now surfaces Hermes runtime status and gateway dependency gaps.
- Tool execution now uses Hermes function handlers correctly with structured arguments.
- Windows compatibility was improved by adding a local file-lock fallback for Hermes memory storage.

## Runtime model

This integration is intentionally high-autonomy but governed:

- The agent can choose sub-goals, tools, and learning tasks based on user-provided training goals.
- Learning and evolution stay inside configured budget and repository boundaries.
- Major self-improvement should produce explicit artifacts, logs, or proposals instead of opaque self-mutation.
- Hermes and Godhead remain auditable through session storage, growth logs, and runtime status.

## Key paths

- Embedded Hermes root: `vendor/hermes-agent/`
- Default Hermes home: `data/hermes_home/`
- Main runtime bridge: [hermes_bridge/__init__.py](../hermes_bridge/__init__.py)
- Agent runner: [hermes_bridge/agent_runner.py](../hermes_bridge/agent_runner.py)
- Gateway bridge: [hermes_bridge/gateway_bridge.py](../hermes_bridge/gateway_bridge.py)
- Tool bridge: [hermes_bridge/tool_bridge.py](../hermes_bridge/tool_bridge.py)

## Dependencies

Base Hermes integration dependencies were added to [requirements.txt](../requirements.txt).

For broader messaging support, install [requirements-comm.txt](../requirements-comm.txt) as well.

## Runtime stack

- `python main.py --platform-gateway` starts the embedded Hermes messaging gateway only.
- `python main.py --stack` starts the REST gateway, the web admin console, and the embedded Hermes platform gateway together.
- The runtime bootstrap now provisions a repo-local webhook route automatically under `data/hermes_home/config.yaml`.
- Default local webhook endpoint: `http://127.0.0.1:8644/webhooks/cqa`
- Default webhook health endpoint: `http://127.0.0.1:8644/health`

The admin console platform tab can now:

- show gateway bootstrap metadata
- start the embedded platform gateway
- stop the embedded platform gateway
- display the current webhook URL and masked secret
- accept real provider and platform credentials through the deployment activation panel
- write those credentials to `.env` and `data/hermes_home/.env`
- refresh the in-process web console runtime so model routing can leave Mock mode immediately

Third-party platforms still require real credentials:

- Telegram: `TELEGRAM_BOT_TOKEN`
- Discord: `DISCORD_BOT_TOKEN`
- Slack: `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN`
- Webhook: auto-provisioned locally, or override with `WEBHOOK_SECRET`, `WEBHOOK_PORT`, and `WEBHOOK_ROUTE_NAME`

## Deployment activation

After the stack is installed, the intended last-mile activation flow is:

1. Open the admin console at [http://127.0.0.1:8080/](http://127.0.0.1:8080/).
2. Go to the platform tab and use the `Deployment Activation` panel.
3. Paste real model/provider keys and any platform tokens you want to enable.
4. Click `保存并激活`.

This updates the local runtime config without echoing raw secrets back in the UI. The web console refreshes its own SDK immediately. If you are running a separate REST gateway or a separate platform gateway process, restart those external processes as well so they load the new credentials.

## Notes on autonomy

The repository contains language about "autonomous consciousness" and "self-evolution". In implementation terms, the integrated system is designed as a governed autonomous agent platform, not an unbounded self-modifying system. That keeps it operable on a real machine and reduces the risk of silent breakage or unsafe drift.
