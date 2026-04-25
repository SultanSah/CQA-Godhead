# CQA-Godhead

CQA-Godhead is a local-first autonomous agent runtime that merges the original Godhead orchestration model with an embedded `hermes-agent` execution and messaging stack.

[简体中文说明](README.zh-CN.md)

## Highlights

- Embedded `hermes-agent` runtime under `vendor/hermes-agent`
- Unified Web console, REST gateway, and messaging gateway
- Governed autonomy with explicit runtime, budget, and repository boundaries
- Local deployment activation flow for provider and platform credentials
- Built-in runtime bootstrap for webhook routing and Hermes home provisioning

## Repository Layout

```text
core/            Core runtime, autonomy, orchestration, activation
hermes_bridge/   Hermes integration bridge
interfaces/      Web, REST, CLI, bots, and SDK entry points
memory/          Knowledge and persistence helpers
skills/          Skill registry, hub, and built-in skills
tests/           Project test suite
docs/            Technical and user documentation
vendor/          Vendored third-party code
data/            Local runtime state scaffold
output/          Generated runtime output scaffold
scripts/         Developer utility scripts
```

## Quick Start

```powershell
cd CQA-Godhead
pip install -r requirements.txt
# Optional: messaging platform support
pip install -r requirements-comm.txt
python main.py --stack
```

Default local endpoints:

- Web console: [http://127.0.0.1:8080/](http://127.0.0.1:8080/)
- REST gateway: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- Platform gateway health: [http://127.0.0.1:8644/health](http://127.0.0.1:8644/health)

## Documentation

- [Chinese README](README.zh-CN.md)
- [Documentation Index](docs/README.md)
- [Hermes Integration](docs/hermes_integration.md)
- [Architecture](docs/architecture.md)
- [Chinese Whitepaper](CQA-Godhead项目白皮书.txt)
- [Chinese Repository Guide](仓库结构说明.txt)
- [Chinese User Guide](使用说明书.txt)

## Development

Useful commands:

```powershell
python main.py --stack
python main.py --web
python main.py --gateway
python main.py --platform-gateway
python main.py --cli
python main.py --test
.\scripts\check.ps1
```

## Open Source Repository Notes

- Runtime state belongs in `data/` and generated artifacts belong in `output/`.
- Local secrets belong in `.env` or `.env.local` and must never be committed.
- Vendored code keeps its own upstream license and notices.

See:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

## License

This repository is licensed under the Apache 2.0 license. See [LICENSE](LICENSE).
