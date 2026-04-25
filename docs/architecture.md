# CQA-Godhead V4.0 Architecture Overview

## Summary

The current project is a merged local-first runtime that combines CQA-Godhead's autonomous orchestration model with the embedded `hermes-agent` execution and messaging stack.

The implementation target is governed autonomy:

- autonomous task decomposition
- tool orchestration
- session and knowledge persistence
- embedded messaging gateway
- web-based deployment activation

It is not implemented as an unbounded self-modifying system.

## Runtime Layers

```text
main.py
  -> Web Console (interfaces/web_chat.py)
  -> REST Gateway (interfaces/gateway.py)
  -> Platform Gateway (interfaces/platform_gateway.py)

core/
  -> config.py
  -> consciousness.py
  -> router.py
  -> synthesizer.py
  -> multi_agent.py
  -> distributed_trainer.py
  -> tool_orchestrator.py
  -> session_manager.py
  -> runtime_bootstrap.py
  -> deployment_activation.py

hermes_bridge/
  -> agent_runner.py
  -> tool_bridge.py
  -> gateway_bridge.py
  -> session_bridge.py

memory/
  -> vault.py
  -> vector_store.py

vendor/hermes-agent/
  -> embedded Hermes runtime, tools, gateway, plugins, skills
```

## Key Runtime Paths

- Project root: `<project-root>/`
- Embedded Hermes root: `<project-root>/vendor/hermes-agent/`
- Hermes home: `<project-root>/data/hermes_home/`
- Runtime logs: `<project-root>/output/runtime_logs/`

## Service Endpoints

- Web Console: `http://127.0.0.1:8080/`
- REST Gateway: `http://127.0.0.1:8000/`
- Platform Gateway: `http://127.0.0.1:8644/health`
- Local webhook route: `http://127.0.0.1:8644/webhooks/cqa`

## Activation Model

The intended production path is:

1. Install dependencies.
2. Start the full stack with `python main.py --stack`.
3. Open the web console.
4. Enter real provider and platform credentials in the deployment activation panel.
5. Let the runtime write updated values into the local `.env` files and refresh the in-process SDK.

## Deployment Notes

- The repository can run without real secrets in Mock mode.
- Real third-party platform activation still requires user-supplied tokens.
- The web console can refresh its own process after activation.
- Separately started external processes should be restarted after credentials change.
