# Security Policy

## Supported Scope

Security-sensitive areas include:

- credential handling
- deployment activation
- webhook ingestion
- platform gateway integrations
- session persistence
- vendored Hermes bridge behavior

## Reporting a Vulnerability

Do not open a public issue for active vulnerabilities that could expose user data, credentials, or remote execution paths.

When reporting:

1. Include the affected file or subsystem.
2. Include reproduction steps.
3. Include impact and likely exposure.
4. Include whether the issue affects local-only or remote-facing deployments.

## Repository Hygiene

- Never commit `.env`, provider tokens, bot tokens, or runtime state.
- Treat `data/` and `output/` as local runtime areas.
- Keep vendored code notices intact.

## Hardening Expectations

- Secrets must remain out of version control.
- User-facing docs must not claim that unsafe or unbounded autonomy is implemented.
- Runtime boundaries should remain explicit and auditable.
