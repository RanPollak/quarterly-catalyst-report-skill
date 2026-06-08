---
name: quarterly-catalyst-report
description: Use when the user asks to generate a quarterly report, Q-summary, catalog of quarterly achievements, or quarterly review for the Catalyst Platform team — covering Demos, POCs, UBI images, Dev Preview pipeline, GPU as a Service, and POC Explorer milestones.
---

# Catalyst Platform Quarterly Report Generator

## Overview

Generates a concise (~2-page) quarterly achievement report for the Catalyst Platform team by synthesizing Jira data and local weekly markdown reports, then publishing a Google Doc to the Team Q Goals Drive folder.

**Core principle:** Synthesize across the quarter — don't mechanically list. Group by theme, highlight outcomes and impact, and make it executive-readable in 2 minutes.

## Step 1: Load Config

Read `~/.claude/skills/quarterly-catalyst-report/quarterly_report.local.json` (gitignored — never committed):

```json
{
  "START_ISSUE": "YOUR-JIRA-ROOT-KEY",
  "TEAM_NAME": "Your Team",
  "OUTPUT_DIR": "/home/youruser/team-reports",
  "DRIVE_ROOT_FOLDER_ID": "your-google-drive-folder-id",
  "DRIVE_SUBFOLDER": "Team Q Goals",
  "DRIVE_FOLDER_URL": "https://drive.google.com/drive/folders/your-folder-id",
  "SHARED_DRIVE_NAME": "Your Shared Drive Name",
  "SHARED_DRIVE_BASE_PATH": "Your Team Folder",
  "WEEKLY_NOTES_DOC": "Weekly Group Meeting/Notes - Weekly Group Sync.docx",
  "JIRA_KEY_DEV_PREVIEW": "PROJ-100",
  "JIRA_KEY_GPU_SERVICE": "PROJ-200",
  "JIRA_KEY_LAB": "PROJ-300"
}
```

Copy `quarterly_report.local.json.example` to `quarterly_report.local.json` and fill in your values. If the file is missing, the conversion script will tell you.

If any required field is missing, ask the user to fill it in.

## Step 2: Determine Quarter Scope

Calculate which quarter to report on based on today's date (or ask user if ambiguous):
- Q1: Jan–Mar | Q2: Apr–Jun | Q3: Jul–Sep | Q4: Oct–Dec

Identify weekly report files covering the quarter period:
```bash
ls "$OUTPUT_DIR"/*.md | sort
```

Filter to files within the quarter's date range.

## Step 3: Read Weekly Reports

Read ALL weekly markdown reports for the quarter from the local `OUTPUT_DIR`. Extract:
- Completed items (Section 3 "Completed This Week") — these are ground truth
- Team Celebrations / WIN — signals demos, published work, milestones
- Initiative Deep Dives — narrative context per workstream

## Step 4: Fetch Jira Quarterly Data

**Fetch all closed epics under the root issue for the quarter period:**
```bash
# Values come from quarterly_report.local.json
jira issue list --parent "$START_ISSUE" --plain --columns KEY,SUMMARY,STATUS,ASSIGNEE,TYPE,PRIORITY

# For each key initiative, fetch children:
jira issue list --parent "$JIRA_KEY_DEV_PREVIEW" --plain --columns KEY,SUMMARY,STATUS,ASSIGNEE
jira issue list --parent "$JIRA_KEY_GPU_SERVICE"  --plain --columns KEY,SUMMARY,STATUS,ASSIGNEE
jira issue list --parent "$JIRA_KEY_LAB"          --plain --columns KEY,SUMMARY,STATUS,ASSIGNEE
```

Filter to items with status `Closed` or `Done`.

## Step 5: Synthesize the Quarterly Report

**CRITICAL: This is NOT a list dump.** Analyze and narrate — group by theme, identify outcomes, highlight what moved the needle.

### Required Focus Areas

Always include these thematic sections:

1. **Demos & External Visibility** — published articles, video demos, blog posts
2. **Dev Preview Pipeline** — AutoPOC, POCExplorer pipeline, UBI images, automation phases
3. **POC Explorer** — scout automation, portal evolution, strategic alignment
4. **GPU as a Service** — Kueue management, upstream research, UI POC, Cloudability integration
5. **AI Guardrails & Security** — Red Team evaluations, security testing, safety validation
6. **Infrastructure & Lab** — LLM stack validation, OpenShift cluster, IBM Cloud

### What to Extract Per Section

For each section, identify:
- **Shipped / Closed:** Concrete deliverables with Jira keys and owners
- **Video/Demo links:** Highlight any 3-min showcases or published demos
- **Blog posts:** Links to Red Hat Developers articles
- **In-flight (if notable):** Significant work nearly done or clearly progressing

### Report Format (2-page target)

See `references/report-format.md` for the Google Doc template.

**Page 1:**
```
[Team header + quarter label]
Executive Summary (bullet list — one bullet per strategic outcome + one for external visibility)

Section 1: Demos & External Visibility
  [bullet per item with link]

Section 2: Dev Preview Pipeline
  [bullet per milestone with Jira key]

Section 3: POC Explorer
  [bullet per milestone]
```

**Page 2:**
```
Section 4: GPU as a Service
  [bullet per milestone]

Section 5: Security & AI Guardrails
  [bullet per item]

Section 6: Additional Highlights
  [anything else worth noting]

Links & References
  [All Jira links, video links, article links]
```

### Writing Guidelines

- **Max 2 pages** — ruthlessly trim. Merge bullets where possible.
- **Executive Summary must be bullets** — one bullet per strategic outcome (typically 3–4 bullets), not a prose paragraph. Bold the theme label, follow with specifics.
- **Lead with outcomes**, not activities. "Shipped X, enabling Y" > "Worked on X."
- **Include hyperlinks** in the output for all Jira keys, articles, videos.
- **Avoid jargon dumps** — assume the reader is a VP who doesn't know the acronyms.
- **Use bold** for key deliverables and owner names.
- Emoji indicators are OK for status: ✅ shipped, 🔄 in progress, 📹 demo, 📝 blog.

## Step 6: Read Additional Context from Drive (via rclone)

Before synthesizing, download and read these Drive sources for cross-validation:

```bash
# Values from quarterly_report.local.json
SHARED="--drive-shared-with-me"
BASE="gdrive:$SHARED_DRIVE_NAME/$SHARED_DRIVE_BASE_PATH"

# Weekly sync meeting notes (primary enrichment source)
rclone copy "$BASE/$WEEKLY_NOTES_DOC" /tmp/catalyst_q_docs/ $SHARED

# Team Demos & Blog Post Drafts (video demos, blog drafts)
rclone ls "$BASE/$DEMOS_PATH" $SHARED

# Quarter presentation (if exists)
rclone copy "$BASE/$PRESENTATIONS_PATH/[Team Name] [Month YEAR].pptx" /tmp/catalyst_q_docs/ $SHARED

# Existing Q deliverables doc from the Q Goals folder
rclone copy "gdrive:$DRIVE_SUBFOLDER/[Team] Q[N]-[YEAR] Deliverables.docx" /tmp/catalyst_q_docs/ \
  --drive-root-folder-id "$DRIVE_ROOT_FOLDER_ID"
```

Extract text from .docx files with Python zipfile + lxml. Filter meeting notes to Q dates only.

## Step 7: Write Google Doc via rclone

**The Google Workspace MCP OAuth is not configured — use rclone instead.**

### Step 7a: Generate local files

Run the conversion script:
```bash
uv run ~/.claude/skills/quarterly-catalyst-report/scripts/convert_and_upload.py
```

This produces:
- `~/catalyst weekly/Catalyst_Q[N]_[YEAR]_Quarterly_Report.md` — markdown source
- `~/catalyst weekly/Catalyst_Q[N]_[YEAR]_Quarterly_Report.html` — styled HTML

### Step 7b: Check if Google Doc already exists

```bash
# DRIVE_ROOT_FOLDER_ID and DRIVE_SUBFOLDER come from quarterly_report.local.json
rclone lsf "gdrive:$DRIVE_SUBFOLDER" \
  --drive-root-folder-id "$DRIVE_ROOT_FOLDER_ID" \
  --format "ip"
```

### Step 7c: Upload / overwrite

**If the Google Doc exists** (appears as `.docx` in rclone listing):
```bash
# Build modified docx with Python (zipfile + lxml), then overwrite:
rclone copyto /tmp/quarterly_updated.docx \
  "gdrive:$DRIVE_SUBFOLDER/Catalyst_Q[N]_[YEAR]_Quarterly_Report.docx" \
  --drive-root-folder-id "$DRIVE_ROOT_FOLDER_ID" \
  --drive-import-formats docx
```

**If no Google Doc exists yet** (first run):
```bash
# Upload HTML — user right-clicks → "Open with > Google Docs" to convert
rclone copy "$OUTPUT_DIR/Catalyst_Q[N]_[YEAR]_Quarterly_Report.html" \
  "gdrive:$DRIVE_SUBFOLDER" \
  --drive-root-folder-id "$DRIVE_ROOT_FOLDER_ID"
```

### Step 7d: Verify upload
```bash
rclone ls "gdrive:$DRIVE_SUBFOLDER" --drive-root-folder-id "$DRIVE_ROOT_FOLDER_ID"
```

## Step 8: Report to User

Print:
1. Google Doc URL: `https://docs.google.com/document/d/[ID]/edit`
2. Summary: sections covered, quarter date range, key counts (blog posts, demos, shipped epics)
3. Any items that couldn't be categorized

## Error Handling

- **jira-cli fails:** Use only local weekly reports + Drive sources (still produces useful output)
- **rclone not configured:** Run `rclone config` to add `gdrive` remote
- **Rate limit (403):** Wait 15 seconds, retry
- **`can't update google document type`:** Add `--drive-import-formats docx` flag
- **No weekly reports for quarter:** Use Jira + Drive sources only, flag the gap

## Common Mistakes

**DON'T** list every epic — pick the 3–5 most impactful per section.

**DON'T** include items that are purely In Progress with no milestone shipped.

**DO** include video demos even if they're just "completed" milestones — demos are high-signal deliverables.

**DO** preserve all hyperlinks (Jira, articles, videos, drive links) — they're the connective tissue for leadership.

**DON'T** use a generic title like "Q2 Update" — make it informative: "Catalyst Platform Q2 2026 — Dev Preview Pipeline, Demos & GPU Enablement."
