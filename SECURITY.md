# Security Policy

## Supported Use

This repository is a local-only simulator and workshop scaffold. It does not
require credentials, cloud access, service principals, tokens, or live network
connections.

## Reporting Issues

Use the GitHub Security Advisory flow for this repository when reporting a
security concern. Do not include secrets, customer data, internal hostnames, or
nonpublic operational evidence in an issue or discussion.

## Public Safety Rules

- Keep all examples anonymous and synthetic.
- Use placeholders for cloud resource names and deployment values.
- Validate capacity in the target environment before making any production
  decision.
- Run `python tools/validate_public_safety.py --root .` before sharing changes.
