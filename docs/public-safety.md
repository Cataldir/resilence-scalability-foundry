# Public Safety Notes

This repository is designed for public sharing. Keep examples anonymous, synthetic, and reproducible.

## Do Not Add

- Customer names or individual contact names.
- Internal opportunity evidence or escalation details.
- Real private service hostnames.
- Real cloud environment identifiers.
- Secrets, credentials, tokens, or live API keys.
- Exact quota, availability, or roadmap commitments.

## Use Instead

- `placeholder` for deployment values.
- `validate-target-region` for sample region values.
- `validate in the target tenant, region, model, and deployment mode` for capacity language.
- `synthetic` for demo workloads and endpoint envelopes.

## Required Check

Run the public safety scanner before publishing or reusing these materials:

```powershell
python tools/validate_public_safety.py --root .
```

The scanner includes Markdown, YAML, Python, templates, and editable `.drawio`
diagram sources so architecture artifacts are checked before public reuse.
