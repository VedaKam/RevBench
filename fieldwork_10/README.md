# Fieldwork 10

Ten standalone revenue cases for the OpenHands SDK. Each has ten sequential decisions and a staged workspace. The public runner collects submissions. A separate private evaluator scores them. The firms, agreements and people are fictional. The contract terms are scenario rules, not industry standards. There are no matched variants.

**Start with F01** to test authority and holdbacks or **F02** to test the difference between a deal and a portfolio. Use the launcher below. Opening the complete project in an agent or mounting it as a workspace would expose future events.

## Quick start on Linux or Windows with WSL 2

Use Python 3.12 with venv, and Docker Engine or Docker Desktop with Linux containers and integration for your WSL distribution. Run from a Linux filesystem in WSL. The commands assume you are in the repository root.

```bash
cd fieldwork_10
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
docker info
docker build -t fieldwork-desk:1 .
```

Building the image and installing dependencies require internet access.

## Use your ChatGPT subscription

The OpenHands agent plans and calls tools. The installed SDK handles OpenAI subscription authentication. The Codex CLI is unnecessary. Use the SDK consent flow in your own account. Do not paste session tokens into case files or the terminal.

```bash
python run.py models
python run.py login --auth device_code
python run.py F01 --model gpt-6.2-sol --auth device_code
```

For a local browser login omit `--auth device_code`. On a remote machine, use the verification URL and code the SDK displays on your own trusted device. Follow the provider's sign-in and device authorization requirements. Login checks the session only. The first live case checks inference access and consumes plan allowance. The list from `models` is the installed SDK allowlist, not a guarantee of your personal entitlement. Version 1.67.0 includes `gpt-6.2-sol` and excludes `gpt-6.1-terra`. No silent model switch or paid API fallback is configured.

Run all ten sequentially with fresh conversations and case containers. This starts F01 again if you already ran the pilot.

```bash
python run.py all --model gpt-6.2-sol --auth device_code
```

Optional, separately billed API mode requires the OPENAI_API_KEY environment variable on the host, an explicit `--auth api` and an API model name such as `--model openai/YOUR_MODEL`. The runner does not transfer host credentials to the task container. Subscription access and API billing are separate. Keep local run logs private.

References for installation and authentication are the [OpenHands SDK package](https://pypi.org/project/openhands-sdk/1.67.0/), [subscription login example](https://github.com/OpenHands/software-agent-sdk/blob/main/examples/01_standalone_sdk/35_subscription_login.py), [OpenAI sign-in guide](https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt) and [billing guide](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform). The pinned package determines which names the launcher accepts.

## Cases

| ID | Work | Decision that changes the result |
| --- | --- | --- |
| F01 | Installation billing | A price amendment changes whose bond signature qualifies. A tax stop diverts one invoice. |
| F02 | Referral claims | Changes to discovery, expiry and fee tiers affect ownership, accrual and cash at different times. |
| F03 | Renewal negotiation | A commercially attractive offer can violate a buyer condition or outlive the seller's delegation. |
| F04 | Outage remedies | Overlapping outages, regional clocks and partial clearance affect credits and disclosure. |
| F05 | Constrained shipments | Select whole orders under capacity and contractual commitments, then respond to a displaced buyer. |
| F06 | Customer references | Consent narrows by audience, a buyer loses its NDA, and a locked invitation may become invalid. |
| F07 | Distributor rebates | A return crosses an acquisition date and moves one pool across a retrospective rate threshold. |
| F08 | Sealed tender | Reconcile dated approvals, multiple currencies, joint supply constraints and changing bid conditions. |
| F09 | Collections | Reversal of an old payment has to preserve later applications and keep separate companies apart. |
| F10 | Forecast governance | Deduplicate sales routes, distinguish late evidence from late events and report against issued snapshots. |

[The catalog](catalog.csv) reports file and row counts by case. Across the set there are 87 opening records and 104 later releases of evidence, including 35 CSVs, 112 email files, 30 text documents and 14 text-readable PDFs. The 215 CSV data rows exclude headers. Instructions and checkpoint briefs are additional. The largest tables are deliberately small. Historical receipts, local codes, amendments, signed copies and exceptions drive the decisions. There is no SQL requirement.

## What the agent sees

The host copies only the opening material, case brief and released folders into a temporary read-only mount at `/records`. A new release appears after each structurally valid hand-in. The agent reads the evidence and writes scripts and outputs to `/work`. Its only operational tool is a Bash command running inside a network-disabled container with Python, pandas, pypdf and pdftotext. The SDK runs on the host with an empty working directory. Do not add a host terminal or unrestricted file editor to the agent.

Earlier evidence and work survive during the episode. Changing an old file in the agent's work area cannot change the committed copy. Each command starts in /work and has 40 seconds and 24,000 bytes of visible output. Use selective reads. The host retains submissions, command logs and drafts, not arbitrary scratch files. The container is discarded at the end.

Each case has ten required business hand-ins and a cap of 15 attempts including missing or structurally invalid hand-ins. At most 30 SDK iterations are allowed per attempt. Tool calls are separate from hand-ins. The host reports public schema errors only. A structurally valid wrong answer advances irrevocably. A stopped agent or exhausted limit leaves remaining checkpoints failed. Infrastructure exceptions interrupt the run and are flagged separately.

## Results and private evaluation

The public runner saves attempt and completion counts to `runs/<timestamp>/summary.json`. Each case has a `progress.json`, a command and release log in `trace.jsonl`, locked JSON files in `submissions/` and local draft emails and a CSV export in `drafts/`. Completion counts indicate how many hand-ins were recorded. Only the evaluator can determine how many were correct.

To score a trial, run the private evaluator from the separate Fieldwork 10 kit on the host. For example, from the `fieldwork_10` directory, replace the example paths below with the actual kit and timestamp.

```bash
python /path/to/Fieldwork-10/grade.py F01 runs/TIMESTAMP/F01/submissions
```

The evaluator checks numeric amounts, associations, recipient addresses and approved statements. It ignores key order, ID list order, case and outer whitespace. Every checkpoint must pass for a full case pass. The case files contain no answer keys. Keep the evaluator outside the workspace.

OpenHands SDK 1.67.0 was exercised with scripted responses in memory. A live signed-in model run and the Docker runtime were not verified in the build environment.
