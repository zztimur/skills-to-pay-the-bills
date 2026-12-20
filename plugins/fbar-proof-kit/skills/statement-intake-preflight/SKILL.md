---
name: statement-intake-preflight
description: Step 1 of the FBAR $10,000 check (fbar-threshold-check), and the first step before statements-to-interest. Use when foreign bank statement PDFs or account certificates need checking before anything is calculated from them. Checks that the PDFs have readable text, cover the whole year with no missing months, and belong to one account, one bank and one currency, then lists anything the user must confirm. Writes the handoff file the next step requires. Does not calculate balances, interest or exchange rates.
---

# Statement Intake Preflight

Preflight one bank statement set before a downstream statement workflow. Produce a review JSON and CSV that `fbar-threshold-check` and `statements-to-interest` can consume; do not extract interest totals, build FBAR daily ledgers, choose FX rates, prepare forms, or give tax/legal advice.

## Where This Skill Sits

This is step 1 of the FBAR check, whose entry point is `fbar-threshold-check`, and step 1 before `statements-to-interest`. If the user asked an FBAR question and you opened this skill first, read the `fbar-threshold-check` skill once for the order of steps, then use the commands below. This skill's work ends when the ready or reviewed handoff JSON is written. The command that consumes that JSON is in the downstream skill's own SKILL.md, not here.

## Required Workflow

Read `references/workflow.md` before analysis. It defines the intake gates, command sequence, JSON handoff contract, and final-response shape.

Run the deterministic preflight:

```bash
python3 -B "<package-root>/scripts/statement_intake_preflight.py" preflight \
  --pdf statement-01.pdf statement-02.pdf \
  --tax-year 2025 \
  --scope one-account \
  --out work/statement-preflight.json
```

Before `fbar-threshold-check`, use `--scope one-account --require-institution`: the FBAR handoff must also prove which institution issued the statements, or carry a typed reviewed confirmation. Before `statements-to-interest`, use `--scope one-institution`.

The command writes:

- JSON handoff at `--out`.
- Review CSV beside the JSON unless `--csv` is supplied. Period intervals preserve both start and end source references; the aggregated JSON binds each endpoint to its source file, page, and extracted line. A `direct-anchor` interval also records its period-header and date-anchor references. A `medium` `inferred-chain` interval is derived only from exact source-linked account evidence and directly adjacent resolved periods. `unresolved_periods` holds stable opaque IDs for source-labelled ranges that need one exact year confirmation.

Review the JSON and CSV before passing the JSON to downstream tools. Schema 1.3 recognizes compact month-name headers such as `1 SEP - 30 SEP` with an optional decorative `(30 días)` suffix, binds a plausible identifier after an explicit account label or directly beneath an exact stacked `Número de cuenta` label, records parser hints, and classifies dates by role: statement period, movement, opening boundary, generated-on, or certificate-issued. A printed day count is not calendar evidence, and certificate/generated dates never manufacture tax-year coverage. Stop for the review gates listed in `references/workflow.md`, including an out-of-period certificate issue date. A graphic logo or filename is never automatic issuer evidence. Never ask for a full account number by default.

## Downstream Handoff

Pass a `ready-for-domain-extraction` JSON directly into downstream extraction. For FBAR, and for interest extraction when its typed reviewed-handoff contract applies, turn a `review-required` preflight with no structural `stop` gates into a separate reviewed handoff after the user confirms every review gate:

```bash
python3 -B "<package-root>/scripts/statement_intake_preflight.py" review-handoff \
  --input work/statement-preflight.json \
  --accept-gate ambiguous-dollar \
  --confirm-currency COP \
  --confirm-one-account \
  --user-review-confirmed \
  --out work/statement-preflight-reviewed.json
```

Repeat `--accept-gate` for every code shown in `review_gates`. Add resolution flags only when the corresponding gate requires them: `--confirm-period-year PERIOD_ID=TAX_YEAR`, `--confirm-currency ISO`, `--confirm-one-account`, `--confirm-institution "Name"`, `--confirm-statement-year TAX_YEAR` with any `--classify-contextual-year PRIOR_YEAR`, `--confirm-generated-on-date YYYY-MM-DD`, or `--confirm-certificate-issued-date YYYY-MM-DD`. An optional `--confirm-account-migrated-or-reissued-on YYYY-MM-DD` must exactly match the confirmed certificate date and include a specific `--migration-note`; it stays `user-confirmed-unverified`. For one continuous leading gap, use either exact `--confirm-account-opened-on YYYY-MM-DD` or month-resolution `--confirm-account-opened-month YYYY-MM`, never both. The exact date must equal the first source-supported period start; the month must match that period's month. Neither form edits raw coverage or excuses an internal/trailing gap. Never create a handoff for a structural `stop` gate or use reviewer input to override conflicting source evidence.

Then hand the JSON to the downstream skill through its `--preflight-json` option: `extract-account` in `fbar-threshold-check`, or `extract` in `statements-to-interest`. Each skill's SKILL.md has the exact command. Pass `work/statement-preflight.json` when it is ready as written, or `work/statement-preflight-reviewed.json` after a reviewed handoff.

FBAR extraction rejects absent, raw review-required, stale, mismatched, or incomplete handoffs. Both downstream skills retain schema 1.2 compatibility and validate schema 1.3 source bindings, exact interval provenance, metadata-date resolutions, account-opening resolution, accepted gates, and ordered PDF fingerprints. Preflight warnings and gate resolutions remain visible downstream; domain-specific parsers still own balance or interest evidence.

## Runtime

Requires Python 3.11 or newer. `preflight` also requires machine-readable PDFs and `pdfplumber`. Check availability with:

```bash
python3 -B "<package-root>/scripts/statement_intake_preflight.py" dependency-check
```

In Codex Desktop, if the default `python3` reports `pdfplumber missing`, call `load_workspace_dependencies` and rerun with the bundled Python executable before treating the dependency as unavailable.

`self-test` uses only Python standard-library modules. `smoke-test` and `tests/run_pressure_suite.py` use `pdfplumber` and `reportlab` to exercise the real PDF extraction path.

## Maintainer Checks

After changing this skill, run:

```bash
python3 -B "<package-root>/scripts/statement_intake_preflight.py" dependency-check
python3 -B "<package-root>/scripts/statement_intake_preflight.py" self-test
python3 -B "<package-root>/scripts/statement_intake_preflight.py" smoke-test
python3 -B "<package-root>/tests/run_pressure_suite.py"  # real-PDF adversarial corpus; skips without reportlab
claude plugin validate --strict "<package-root>"  # when Claude tooling is available
```

## Package Compatibility

This is a single multi-agent package. The root `SKILL.md`, `references/`, and `scripts/` are the source of truth. `agents/openai.yaml` is OpenAI/Codex discovery metadata only. `.claude-plugin/plugin.json` and `commands/statement-intake-preflight.md` are Claude adapters only; do not duplicate workflow or source policy in adapter files.
