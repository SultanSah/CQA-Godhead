# Contributing

## Scope

This repository is organized as a publishable open source project. Changes should improve code quality, documentation quality, reproducibility, and deployment clarity without introducing local secrets or machine-specific artifacts.

## Before You Submit

1. Keep user-facing behavior and documentation aligned.
2. Avoid committing `.env`, runtime databases, logs, caches, and generated state.
3. Do not edit vendored code unless the change is intentional and documented.
4. Prefer small, reviewable changes.

## Development Workflow

```powershell
pip install -r requirements.txt
# Optional: messaging platform support
pip install -r requirements-comm.txt
.\scripts\check.ps1
```

## Coding Guidelines

- Default to ASCII unless a file clearly needs localized content.
- Preserve project structure and runtime boundaries.
- Prefer clear comments only where they materially improve readability.
- Add or update tests when behavior changes.

## Documentation Guidelines

- Update `README.md` when setup, commands, or repository structure changes.
- Update `docs/` when architecture or integration behavior changes.
- Keep Chinese and English entrypoint docs consistent when both are touched.

## Vendored Code

`vendor/hermes-agent` is upstream vendored code. If a change is required there:

1. Keep the change minimal and targeted.
2. Document why the vendor patch exists.
3. Avoid broad formatting-only churn.

## Pull Request Checklist

- [ ] Documentation updated if needed
- [ ] Tests added or updated if needed
- [ ] `.\scripts\check.ps1` passes
- [ ] No local secrets or runtime artifacts are included
