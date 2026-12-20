# FBAR Proof Kit by Skills To Pay The Bills

**Did my foreign bank accounts go over $10,000 this year, and can I show my work?**

US persons must file an FBAR (FinCEN Form 114) for any calendar year in which
their foreign financial accounts together held more than $10,000 at any moment.
This kit lets a coding agent such as Claude Code or Codex run that test on your
own statement PDFs, on your own computer. You get a one-page answer, the
day-by-day balances behind it, and the Treasury year-end exchange rate it used.
Every balance it read is traced to its statement page, and the rate to its
public source.

**When a statement is missing, it refuses to answer instead of guessing.** The
recording below runs both cases on invented statements. A full year gets "no".
The same year without its second quarter gets "insufficient records".

![A 36-second terminal recording: a full year of invented statements gets an answer, and the same year with one quarter removed gets a refusal](docs/assets/demo/fbar-proof-demo-terminal.gif)

**For:** US persons with bank accounts outside the United States, and the tax
preparers who work with them. Statements must be PDFs with selectable text.<br>
**Not for:** scanned statements, filing the form, or deciding whether you must
file. See [when not to use this](#when-not-to-use-this).

Install it in Claude Code:

```text
/plugin marketplace add zztimur/skills-to-pay-the-bills
/plugin install fbar-proof-kit@skills-to-pay-the-bills
```

Then ask: *"Did my foreign bank accounts go over the $10,000 FBAR threshold in
2025? The statements are in ~/Documents/statements-2025."*

[Other ways to install](#install) · [Run the demo first](#run-the-demo) ·
[Sample summary (invented data)](docs/assets/demo/fbar-proof-summary.pdf)

This is support software, not tax or legal advice, and it files nothing. See
the [disclaimer](DISCLAIMER.md). The scripts read your statements on your
machine and upload nothing, but your agent's model provider sees whatever your
agent reads. See [privacy](#privacy).

[![Skill CI](https://github.com/zztimur/skills-to-pay-the-bills/actions/workflows/skill-ci.yml/badge.svg)](https://github.com/zztimur/skills-to-pay-the-bills/actions/workflows/skill-ci.yml)
[![GitHub release](https://img.shields.io/github/v/release/zztimur/skills-to-pay-the-bills)](https://github.com/zztimur/skills-to-pay-the-bills/releases/latest)
[![Python 3.11–3.13](https://img.shields.io/badge/python-3.11%E2%80%933.13-3776AB)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## What the demo shows

The demo runs the kit's real scripts on four invented quarterly statements from
a fictional bank, in Colombian pesos (COP), twice.

| | All four statements | Second quarter removed |
| --- | --- | --- |
| Over $10,000? | No | `insufficient-records` |
| Highest balance | 10,500,000 COP on 2025-10-10, which is 2,782.47 USD at the year-end rate | `not-determinable` |
| What happens next | The answer is written as PDF, CSV and JSON, then re-verified from those files | The kit refuses to confirm the account, so no answer can be built on it |

| What you get | What it is |
| --- | --- |
| <img src="docs/assets/demo/fbar-proof-summary-page-1.png" alt="One-page summary from the invented statements, showing that the $10,000 threshold was not crossed" width="430"> | The one-page summary. The same result is also written as JSON and as a CSV with one row per day of the year. |
| <img src="docs/assets/demo/fbar-fx-proof-page-1.png" alt="Workpaper showing the Treasury year-end rate for Colombian pesos, with its source and date" width="430"> | The exchange-rate workpaper: the Treasury year-end rate, the source address, the date it was fetched, and a saved copy of the response. |

## Install

All three routes install the same three skills.

**Claude Code plugin**

```text
/plugin marketplace add zztimur/skills-to-pay-the-bills
/plugin install fbar-proof-kit@skills-to-pay-the-bills
```

**Codex plugin**

```bash
codex plugin marketplace add zztimur/skills-to-pay-the-bills
codex plugin add fbar-proof-kit@skills-to-pay-the-bills
```

**Any agent that supports Agent Skills**, through the
[`skills` CLI](https://www.skills.sh/docs/cli):

```bash
npx skills add zztimur/skills-to-pay-the-bills \
  --skill statement-intake-preflight \
  --skill get-year-end-fx-rate \
  --skill fbar-threshold-check
```

Keep the three `--skill` flags. Without them the CLI offers all six skills in
this repository, and three of those are not part of the FBAR check.

That CLI is a third-party tool and sends anonymous install telemetry by
default. To install without it:

```bash
DISABLE_TELEMETRY=1 npx skills add zztimur/skills-to-pay-the-bills \
  --skill statement-intake-preflight \
  --skill get-year-end-fx-rate \
  --skill fbar-threshold-check
```

To avoid the CLI entirely, download the `fbar-proof-kit` ZIP and `SHA256SUMS`
from the
[latest release](https://github.com/zztimur/skills-to-pay-the-bills/releases/latest).

**One requirement.** The skills run Python scripts on your machine. The Python
your agent uses must be version 3.11, 3.12 or 3.13 and have the `pdfplumber`
package, which reads the text in statement PDFs:

```bash
python3 -m pip install pdfplumber
```

If it is missing, the kit stops and says so.

## Use it on your own statements

1. Put one account's statement PDFs for the whole calendar year in a folder.
   They must have selectable text. If you can highlight a line of text in a PDF
   viewer, the statement will work. A scan or a photo will not.
2. Ask your agent, in your own words. For example: *"Did my foreign bank
   accounts go over the $10,000 FBAR threshold in 2025? The statements are in
   ~/Documents/statements-2025."*
3. Answer when it stops. It stops on purpose, up to three times per account:
   - **After checking the statements**, if something could not be established
     from the PDFs, such as the bank's name or the currency. You confirm it.
   - **After reading the balances.** It shows the day-by-day ledger it built.
     Compare it with your statements and confirm it. This is the step that
     takes your time; the commands themselves take seconds.
   - **Before adding everything up.** It asks whether you have another foreign
     account for that year. If you do, it repeats the steps for that account.
4. Open the summary PDF first. It states the answer and the highest combined
   balance in US dollars. Keep the whole output folder together: the summary,
   the ledgers and the exchange-rate workpaper are checked as one packet.

The parsers recognise a limited set of statement layouts: tables with a running
balance column, and tables of debits and credits that add up from a labelled
opening balance to a labelled closing balance. If your bank's layout is not one
of them, the kit says so. It does not produce numbers from a layout it does not
understand. You can then supply the balances yourself, and the packet labels
them as your own figures.

Files made from real statements are as sensitive as the statements. Keep them
out of any public repository.

## Run the demo

The demo uses only invented statements, so you can try the kit before you point
it at anything real. You need git and Python 3.11, 3.12 or 3.13. Nothing else.

```bash
git clone https://github.com/zztimur/skills-to-pay-the-bills.git
cd skills-to-pay-the-bills
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
examples/fbar-proof-demo/run_demo.py
```

The run takes a few seconds and makes no network request. It prints
`[9/9] PASS`, then says what it showed and which files to open. Everything it
writes goes to `work/fbar-proof-demo/`, which git ignores, so your checkout
stays clean. Open these two files first:

- `work/fbar-proof-demo/artifacts/happy-path/fbar-2025-summary.pdf`: the
  answer for a complete year of statements.
- `work/fbar-proof-demo/artifacts/refusal-path/refusal.json`: the refusal when
  one quarter is missing.

The run also writes the four invented statement PDFs, the statement check and
review records, the 365-day ledger, the Treasury rate workpaper, a transcript
and a SHA-256 manifest. The [demo guide](examples/fbar-proof-demo/README.md)
explains each one. The same packet is committed under
[`examples/fbar-proof-demo/artifacts/`](examples/fbar-proof-demo/artifacts/) if
you would rather read than run.

To check that the current code still passes both cases, and that the committed
sample packet still verifies against its own hashes, without writing any files:

```bash
examples/fbar-proof-demo/run_demo.py --check
```

## When not to use this

- **Your statements are scans or photos.** The kit does no OCR.
- **You want the form prepared or filed.** It does not touch FinCEN Form 114.
- **You want to be told whether you must file.** It runs the $10,000 test on
  the accounts you give it. It does not decide who is a US person, which
  accounts count, or what applies to joint accounts and signature authority.
- **You need help with late filings or Form 8938.** Neither is covered.
- **You do not want an AI provider to see your statements.** The scripts run
  locally, but the agent that runs them reads your PDFs, and its model provider
  receives what it reads.
- **You need an answer nobody has to check.** The kit is built to be checked.
  You confirm the ledger yourself, and the result is support for a person's
  judgement, not a replacement for it.

## How it works

1. [`statement-intake-preflight`](statement-intake-preflight/) checks the PDFs:
   readable text, the whole year covered with no missing period, one account,
   one bank, one currency. It lists whatever you need to confirm.
2. You confirm those points. The kit records what you confirmed and ties it to
   the exact files it checked.
3. [`fbar-threshold-check`](fbar-threshold-check/) reads the balances and
   builds a ledger with one row per day. You review and confirm it.
4. [`get-year-end-fx-rate`](get-year-end-fx-rate/) fetches the Treasury
   year-end rate for the account's currency and keeps the response as proof.
   Accounts in US dollars skip this step.
5. `fbar-threshold-check` converts the ledgers, adds the accounts together, and
   writes the answer as PDF, CSV and JSON with a manifest of file hashes. It
   then re-verifies the packet from those files.

`fbar-threshold-check` is the entry point. Ask it the question and it calls for
the other two when it needs them.

## What is in this repository

**The kit: three skills.** The plugin installs exactly these.

| Skill | What it does |
| --- | --- |
| [`fbar-threshold-check`](fbar-threshold-check/) | The entry point. Builds the daily ledgers and answers the $10,000 question. |
| [`statement-intake-preflight`](statement-intake-preflight/) | Step 1. Checks that the statement PDFs are readable, complete and for one account. |
| [`get-year-end-fx-rate`](get-year-end-fx-rate/) | Finds the Treasury year-end exchange rate and keeps the source as proof. |

**Also in this repository: three more skills.** They are not part of the FBAR
check and the plugin does not install them. Each can be installed on its own
with the `skills` CLI or from a release ZIP.

| Skill | What it does |
| --- | --- |
| [`get-yearly-fx-rate`](get-yearly-fx-rate/) | Finds a yearly-average exchange rate for income-tax figures. Do not use it for FBAR, which needs the year-end rate. |
| [`statements-to-interest`](statements-to-interest/) | Extracts foreign-bank interest for Schedule B support. |
| [`privacy-gate`](privacy-gate/) | Scans files and commits for secrets and private data before you share them. |

That makes six installable skills in total. [`workpaper-kit`](workpaper-kit/)
is shared code for rendering workpapers, not a skill.

## Privacy

- Reading statements, building ledgers and writing the summary all happen on
  your machine. The project has no upload service and collects no telemetry.
- Your agent and its model provider are outside the project. Whatever the agent
  reads from your PDFs goes to that provider under its own terms. Check them
  before you use real statements.
- Looking up an exchange rate contacts a public US government source. The
  request contains the currency and the year, nothing from your statements.
- If you ask for help in an issue or a discussion, describe the problem with
  invented data. Never post a real statement, even a redacted one.

[PRIVACY.md](PRIVACY.md) and [SECURITY.md](SECURITY.md) have the full detail.

## Limits and cautions

- **The $10,000 test is one part of the FBAR rules.** Thresholds, deadlines and
  who must file can change. Check the current
  [IRS FBAR guidance](https://www.irs.gov/businesses/small-businesses-self-employed/report-of-foreign-bank-and-financial-accounts-fbar)
  and ask a qualified adviser about your own situation.
- **No approval is implied.** The project is not connected to the IRS, FinCEN
  or the Treasury, and a packet from this kit does not guarantee compliance or
  protect anyone from penalties.
- **Every figure is labelled by where it came from:** read directly from a
  statement, reconstructed from debits and credits that reconcile, or supplied
  by you. Reconstructed and supplied figures are never presented as read from a
  statement.
- **A maximum with no known date stays a range.** The answer is then reported
  with a lower and an upper bound. No date is invented.
- **A statement layout the parsers cannot read is reported as a gap in the
  parser**, not as missing data, and nothing is calculated from it.
- **File formats can gain fields.** The summary and the statement-check files
  carry a schema version, currently 1.4 and 1.3. Older files in a compatible
  format are still read. If you load the CSV in your own tools, select columns
  by their header, not by position.
- **Examples are invented.** Every public sample uses a fictional bank and
  made-up account numbers.

## Compatibility

The kit needs an agent host that can load `SKILL.md` instructions, read local
files, run Python and shell commands, and stop to ask you a question.

| Agent host | Suggested model | Status |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/model-config) | `sonnet` for the demo and routine runs; `opus` when statements are ambiguous. | Plugin available. Not yet verified per model. |
| [Codex](https://developers.openai.com/codex/models/) | The current recommended default; the strongest reasoning model when statements are ambiguous. | Plugin available. Not yet verified per model. |
| [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/) | Its current tool-capable default. | Agent Skills format. Not yet verified. |
| [Kimi Code CLI](https://moonshotai.github.io/kimi-cli/en/customization/skills.html) | Its current managed default. | Agent Skills format. Not yet verified. |
| Other hosts | A tool-capable model in a host with Agent Skills, local files, Python and shell. | Not verified. |

A host and model count as verified once they pass both demo cases, the full
year and the missing quarter, in a clean session. Until a combination is
verified, try it on the invented statements first.

## Contributing

Work in progress is aimed at making installation and the demo easier to finish
unaided, verifying more agent hosts, and adding invented statement layouts
where they expose a gap. Contributions must use invented fixtures and never a
real statement. See [CONTRIBUTING.md](CONTRIBUTING.md). Security problems go
through the private process in [SECURITY.md](SECURITY.md).

## For maintainers

CI runs on Python 3.11, 3.12 and 3.13. It runs the official Agent Skills
reference validator, plugin-bundle drift checks, a version-agreement check, the
privacy scan, the unit and integration suites, both demo cases, and the PDF
generation tests. To run the same gate locally:

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt \
  'git+https://github.com/agentskills/agentskills.git@38a2ff82958afee88dadf4831509e6f7e9d8ef4e#subdirectory=skills-ref'
bash scripts/release-check.sh
```

The repository has one release stream. `VERSION` and
[CHANGELOG.md](CHANGELOG.md) define each `vX.Y.Z` release, and the plugin and
marketplace manifests must carry the same version. A tag publishes one ZIP per
skill, one for the kit, and `SHA256SUMS`. Before a release:

```bash
scripts/release-diff.sh
scripts/release-repo.sh --dry-run minor
```

The top-level skill folders are the source of truth. The copies under
`plugins/fbar-proof-kit/skills/` are generated by
`scripts/sync-plugin-bundles.py` and checked for drift.
[CONTRIBUTING.md](CONTRIBUTING.md) has the full setup and validation commands.

## License

MIT. See [LICENSE](LICENSE).
