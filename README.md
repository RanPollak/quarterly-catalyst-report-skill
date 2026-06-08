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

#### 3. Shared config (reuses weekly-jira-report settings)

This skill reads `~/.claude/skills/weekly-jira-report/weekly_report.local.json`:

```json
{
  "START_ISSUE": "AIPCC-5516",
  "TEAM_NAME": "Catalyst",
  "OUTPUT_DIR": "/home/youruser/catalyst weekly"
}
```

Create it if it doesn't exist, or install [weekly-jira-report-skill](https://github.com/RanPollak/weekly-jira-report-skill) which creates it during setup.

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

**Google Doc folder:** https://drive.google.com/drive/folders/1b1600kPeiJY9NhR4VPFuJQ9TIfuB6UDq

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

The script:
1. Reads `~/catalyst weekly/Catalyst_Q[N]_[YEAR]_Quarterly_Report.md`
2. Converts to styled HTML (Red Hat brand colors, hyperlinks preserved)
3. Uploads to `gdrive:Team Q Goals ` with `--drive-root-folder-id 1b1600kPeiJY9NhR4VPFuJQ9TIfuB6UDq`

To convert the uploaded HTML to a native Google Doc: right-click the file in Drive → **Open with > Google Docs**.

To overwrite an existing Google Doc directly:

```bash
rclone copyto /tmp/quarterly_updated.docx \
  "gdrive:Team Q Goals /Catalyst_Q2_2026_Quarterly_Report.docx" \
  --drive-root-folder-id 1b1600kPeiJY9NhR4VPFuJQ9TIfuB6UDq \
  --drive-import-formats docx
```

## Data Sources

| Source | Path | Purpose |
|--------|------|---------|
| Local weekly reports | `~/catalyst weekly/*.md` | Ground truth for completed items |
| Jira | `AIPCC-5516` + children | Epic status, owners, priorities |
| Weekly sync meeting notes | `AIPCC Shared Drive/.../Weekly Group Meeting/Notes - Weekly AI Catalyst Group Sync.docx` | Context missed in weekly reports |
| Team presentations | `AIPCC Shared Drive/.../Presentation/AI Catalyst Platform [Month YEAR].pptx` | Upstream contributions, lab stack detail |
| Team Demos folder | `AIPCC Shared Drive/.../Team Demos & Blog Post Drafts` | Demo video inventory |
| Q deliverables doc | `Team Q Goals /AI Catalyst Q[N]-[YEAR] Deliverables.docx` | Strategic framing for the quarter |

## Related

- [weekly-jira-report-skill](https://github.com/RanPollak/weekly-jira-report-skill) — weekly team status reports (shares config)
