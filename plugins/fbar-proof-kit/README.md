# FBAR Proof Kit plugin

Checks whether your foreign bank accounts went over the $10,000 FBAR (FinCEN
Form 114) threshold, from your own statement PDFs, on your own machine. Ask it
a question such as "Did my foreign bank accounts go over the $10,000 FBAR
threshold in 2025?" and point it at a folder of statements.

Install in Claude Code:

```text
/plugin marketplace add zztimur/skills-to-pay-the-bills
/plugin install fbar-proof-kit@skills-to-pay-the-bills
```

Install in Codex:

```bash
codex plugin marketplace add zztimur/skills-to-pay-the-bills
codex plugin add fbar-proof-kit@skills-to-pay-the-bills
```

The plugin bundles exactly three skills:

- `fbar-threshold-check`, the entry point
- `statement-intake-preflight`, which checks the statement PDFs first
- `get-year-end-fx-rate`, which finds the Treasury year-end exchange rate

The Python your agent uses must be version 3.11, 3.12 or 3.13 and have the
`pdfplumber` package. The
[repository README](https://github.com/zztimur/skills-to-pay-the-bills#readme)
has the full guide, a demo on invented statements, and when not to use the kit.

## For maintainers

Do not edit `skills/` or the copied preview assets directly. The top-level skill
folders and `docs/assets/` are canonical. Regenerate the bundle with:

```bash
python3 -B scripts/sync-plugin-bundles.py
```

CI verifies it without changing files:

```bash
python3 -B scripts/sync-plugin-bundles.py --check
```

The plugin does not add hosted services, telemetry, OCR, filing, or new tax
calculation behavior. See the repository's
[privacy boundary](https://github.com/zztimur/skills-to-pay-the-bills/blob/main/PRIVACY.md)
and [disclaimer](https://github.com/zztimur/skills-to-pay-the-bills/blob/main/DISCLAIMER.md).

The bundled FBAR workflow classifies formal, reconstructed, and attested
evidence separately; reports interval answers when a maximum date is unknown;
and emits a portable postflight manifest that verifies the exact ledger, FX,
JSON, CSV, and PDF set after copying.
