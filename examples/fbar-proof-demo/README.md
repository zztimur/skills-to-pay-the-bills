# Synthetic FBAR Proof Demo

This example runs the repository's real statement-preflight, FBAR threshold,
and year-end FX command-line tools against four invented quarterly COP
statements. Every person, account identifier, balance, transaction, and
institution name is fictional. The PDFs say so on the page.

This is a software demonstration and support-artifact example. It does not
prepare or file FinCEN Form 114, decide whether anyone must file, or provide tax
or legal advice.

## Run it

You need Python 3.11, 3.12 or 3.13. From the repository root:

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
examples/fbar-proof-demo/run_demo.py
```

Every output goes to `work/fbar-proof-demo/`, which git ignores. A run never
changes a tracked file, so `git status` stays clean. Use `--out <folder>` to
write somewhere else. `--out` refuses the two folders that hold the tracked
samples.

| Command | What it does |
| --- | --- |
| `run_demo.py` | Runs both paths and writes the packet to `work/fbar-proof-demo/`. |
| `run_demo.py --check` | Runs both paths in a temporary folder and rechecks the committed samples. Writes nothing. Takes no other options. |
| `run_demo.py --media` | Also renders the PDF screenshots and the terminal GIF into `work/fbar-proof-demo/media/`. Needs Poppler's `pdftoppm` (`brew install poppler` or `sudo apt install poppler-utils`). |
| `run_demo.py --update-committed` | Maintainers only. Regenerates the tracked sample packet in this folder and the README media in `docs/assets/demo/`. Needs Poppler. |

If the required packages are missing, the script stops with one line that names
them. One exception: on a machine with Codex Desktop, it relaunches itself with
Codex's bundled Python at `~/.cache/codex-runtimes/` and prints a note saying
so.

The demo deliberately uses the frozen
`get-year-end-fx-rate/tests/fixtures/treasury-2025-12-31.json` response. It does
not call the network. Source PDFs are generated deterministically; the workflow
CLIs still record the current run time and local artifact paths in their normal
provenance fields. Before the final packet is sealed, the committed text samples
replace any private checkout prefix with the literal `${REPO_ROOT}` token and
rebind the reviewed handoff's source-preflight hash. Aggregation then records
safe packet-relative paths, binds the final published bytes, and successfully
reverifies the packet after relocation. The generated PDF evidence is unchanged
by path sanitization.

## What it proves

The happy path:

1. Generates four machine-readable, quarterly synthetic statements for account
   `00000042`.
2. Runs `statement-intake-preflight --scope one-account
   --require-institution` and gets exactly one review gate:
   `unknown-institution`.
3. Creates a source-bound reviewed handoff with the conspicuously fictional
   institution `Fictional Orbit Bank - Synthetic Demo Only`.
4. Extracts the real 365-row ledger and asserts 20 observed dates, zero missing
   days, no long carry gap, and a maximum native balance of 10,500,000 COP on
   2025-10-10.
5. Retains the frozen Treasury/Fiscal Data source response and workpaper for
   `1 USD = 3773.62 COP` on 2025-12-31.
6. Confirms the reviewed synthetic ledger, then writes the schema 1.4 aggregate
   JSON, interval-aware CSV, PDF, and portable postflight manifest. It reruns
   `verify-packet` against the published bytes. Both the daily threshold and
   FinCEN maximum-value views are `no` for this fixture, with lower/upper answers
   both `no` and an integrity result of `pass`.

The refusal path omits Q2, then asserts all fail-closed behavior:

- Preflight returns exit `3` with `possible-missing-statement-period`.
- Extraction reports `daily_threshold: insufficient-records` and
  `maximum_account_value: not-determinable`.
- No daily threshold decision field is emitted.
- `confirm-account` returns exit `2` and writes no confirmed ledger because the
  91-day carry-forward gap was not explicitly accepted.

`ledger-review.json` is a demo-only record of deterministic fixture assertions.
In a real workflow, the process must stop at that point and wait for the user to
review and confirm the ledger.

## Retained artifacts

The links below open the committed copy of the packet. Your own run writes the
same files under `work/fbar-proof-demo/`.

Key happy-path outputs:

- [`fbar-2025-summary.json`](artifacts/happy-path/fbar-2025-summary.json)
- [`fbar-2025-summary.csv`](artifacts/happy-path/fbar-2025-summary.csv)
- [`fbar-2025-summary.pdf`](artifacts/happy-path/fbar-2025-summary.pdf)
- [`fbar-2025-summary-postflight.json`](artifacts/happy-path/fbar-2025-summary-postflight.json)
- [`fbar-2025-summary-verification.json`](artifacts/happy-path/fbar-2025-summary-verification.json)
- [`account-ledger.csv`](artifacts/happy-path/account-ledger.csv)
- [`statement-preflight-reviewed.json`](artifacts/happy-path/statement-preflight-reviewed.json)
- [`FX workpaper.json`](artifacts/happy-path/fx-proof/cop-2025-treasury-reporting-rates-of-exchange-fiscal-data/workpaper.json)
- [`FX workpaper.pdf`](artifacts/happy-path/fx-proof/cop-2025-treasury-reporting-rates-of-exchange-fiscal-data/workpaper.pdf)

Refusal evidence:

- [`refusal.json`](artifacts/refusal-path/refusal.json)
- [`insufficient account ledger`](artifacts/refusal-path/account-ledger.json)
- [`missing-period preflight`](artifacts/refusal-path/statement-preflight.json)

Run-level evidence:

- [`demo-manifest.json`](demo-manifest.json)
- [`demo-run.txt`](demo-run.txt)
- [`checksums.sha256`](checksums.sha256)
- [36-second terminal recording](../../docs/assets/demo/fbar-proof-demo-terminal.gif)
- [reduced-motion terminal poster](../../docs/assets/demo/fbar-proof-demo-terminal-poster.png)
- [rendered summary page](../../docs/assets/demo/fbar-proof-summary-page-1.png)
- [rendered FX proof page](../../docs/assets/demo/fbar-fx-proof-page-1.png)

The checksum manifest covers the statement fixtures, retained workflow packet
including postflight/verification JSON, run transcript, demo manifest, and
public media. It intentionally excludes both copies of the checksum manifest
itself. `run_demo.py --check` runs the current code in scratch and separately
rechecks the committed samples: their schema versions, the expected answers, and
that the packet still verifies against its own postflight hashes. It does not
compare fresh output with the committed files byte for byte.
