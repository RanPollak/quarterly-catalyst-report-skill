# Quarterly Catalyst Report — Claude Code Skill

A Claude Code skill that generates concise (~2-page) quarterly achievement reports for the Catalyst Platform team by synthesizing Jira data, local weekly markdown reports, weekly sync meeting notes, and Drive presentations — then publishing the result as a Google Doc.

## What Makes This AI-Native

This skill has Claude:

- **Cross-reference multiple sources** — Jira epics, weekly markdown reports, meeting notes (docx), team presentations (pptx), and demo folders are all read and reconciled
- **Synthesize by theme** — groups work into strategic themes (Dev Preview Pipeline, GPU as a Service, Upstream Contributions, etc.) rather than mechanically listing epics
- **Identify what moved the needle** — distinguishes shipped milestones from in-flight work, and highlights external impact (blog posts, demos, KubeCon appearances, upstream PRs merged)
- **Write executive-readable output** — bullet-point Executive Summary, one bullet per strategic outcome, with concrete numbers and hyperlinks throughout
- **Publish via rclone** — overwrites the existing Google Doc in the Team Q Goals Drive folder without requiring Google Workspace MCP credentials

## Prerequisites

- [jira-cli](https://github.com/ankitpokhrel/jira-cli) — Modern Jira CLI tool
- [rclone](https://rclone.org/) — configured with a `gdrive` remote for Google Drive uploads
- [uv](https://docs.astral.sh/uv/) — Python package manager (for HTML conversion)

## Installation

### As a Claude Code Skill

```bash
cd ~/.claude/skills
git clone https://github.com/RanPollak/quarterly-catalyst-report-skill.git quarterly-catalyst-report
```

Claude Code will automatically discover the skill.

### Setup

#### 1. Configure jira-cli

```bash
jira init
```

Follow the interactive prompts to configure your Jira instance and authentication.

#### 2. Configure rclone for Google Drive

```bash
rclone config
```

1. Type `n` (new remote)
2. Name: `gdrive`
3. Storage type: find "Google Drive" and enter its number
4. client_id / client_secret: press Enter (leave blank to use rclone's defaults)
5. Scope: enter `1` (Full access)
6. Auto config: type `y` (browser will open for OAuth)
7. Confirm and quit

Test the connection:

```bash
rclone lsd gdrive:
```

#### 3. Configure the skill

Copy the example config and fill in your values:

```bash
cp ~/.claude/skills/quarterly-catalyst-report/quarterly_report.local.json.example \
   ~/.claude/skills/quarterly-catalyst-report/quarterly_report.local.json
```

Edit `quarterly_report.local.json` with your Jira root issue key, team name, output directory, Google Drive folder ID, and shared Drive paths. This file is gitignored and never committed.

## Usage

In any Claude Code session, simply invoke:

```
/quarterly-catalyst-report
```

Or describe what you want:

> "Generate the Q2 quarterly report for the Catalyst team"

Claude will:
1. Determine the quarter scope from today's date
2. Read all local weekly markdown reports for the quarter
3. Fetch Jira data via jira-cli
4. Download and parse weekly sync meeting notes + presentations from Drive
5. Synthesize a themed ~2-page report (markdown → styled HTML)
6. Overwrite the existing Google Doc in the Team Q Goals folder via rclone

## Output

| File | Location |
|------|----------|
| Markdown source | `~/catalyst weekly/Catalyst_Q[N]_[YEAR]_Quarterly_Report.md` |
| Styled HTML | `~/catalyst weekly/Catalyst_Q[N]_[YEAR]_Quarterly_Report.html` |
| Google Doc | Team Q Goals folder → `Catalyst_Q[N]_[YEAR]_Quarterly_Report.docx` |

**Google Doc folder:** configured via `DRIVE_FOLDER_URL` in `quarterly_report.local.json`

## Report Structure

```
Header (team, quarter, period, Jira root link)
──────────────────────────────────────
Executive Summary (bullet list — one bullet per strategic outcome)
──────────────────────────────────────
📡 Demos & External Visibility
🔧 Dev Preview Automated Pipeline
🔍 POC Explorer
⚡ GPU as a Service
🔬 Upstream Contributions & Infrastructure
🛡️ AI Security & Guardrails
🧪 Catalyst e2e Lab
🔬 Additional Highlights
🔗 Links & References
```

## Scripts

### `scripts/convert_and_upload.py`

Converts the quarterly report markdown to styled HTML and uploads it to the Team Q Goals Google Drive folder via rclone.

```bash
uv run scripts/convert_and_upload.py
```

The script reads `DRIVE_ROOT_FOLDER_ID`, `DRIVE_SUBFOLDER`, and `OUTPUT_DIR` from `quarterly_report.local.json`. It:
1. Finds the most recent `Catalyst_Q*_Quarterly_Report.md` in your output directory
2. Converts to styled HTML (hyperlinks preserved)
3. Uploads to your configured Google Drive folder via rclone

To convert the uploaded HTML to a native Google Doc: right-click the file in Drive → **Open with > Google Docs**.

To overwrite an existing Google Doc directly:

```bash
rclone copyto /tmp/quarterly_updated.docx \
  "gdrive:YOUR_SUBFOLDER/Catalyst_Q[N]_[YEAR]_Quarterly_Report.docx" \
  --drive-root-folder-id "YOUR_DRIVE_ROOT_FOLDER_ID" \
  --drive-import-formats docx
```

## Data Sources

| Source | Path (configured via `quarterly_report.local.json`) | Purpose |
|--------|------|---------|
| Local weekly reports | `OUTPUT_DIR/*.md` | Ground truth for completed items |
| Jira | `START_ISSUE` + `JIRA_KEY_*` children | Epic status, owners, priorities |
| Weekly sync meeting notes | `SHARED_DRIVE_NAME/SHARED_DRIVE_BASE_PATH/WEEKLY_NOTES_DOC` | Context missed in weekly reports |
| Team presentations | `SHARED_DRIVE_NAME/SHARED_DRIVE_BASE_PATH/PRESENTATIONS_PATH/` | Upstream contributions, lab stack detail |
| Team Demos folder | `SHARED_DRIVE_NAME/SHARED_DRIVE_BASE_PATH/DEMOS_PATH/` | Demo video inventory |
| Q deliverables doc | `DRIVE_SUBFOLDER/[Team] Q[N] Deliverables.docx` | Strategic framing for the quarter |

## Related

- [weekly-jira-report-skill](https://github.com/RanPollak/weekly-jira-report-skill) — weekly team status reports (shares config)
