#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown2"]
# ///
"""Convert quarterly report markdown to styled HTML and upload to configured Google Drive folder."""

import json
import os
import subprocess
import sys
from pathlib import Path

try:
    import markdown2
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "markdown2", "-q"], check=True)
    import markdown2

SKILL_DIR = Path(__file__).parent.parent
CONFIG_FILE = SKILL_DIR / "quarterly_report.local.json"


def load_config():
    if not CONFIG_FILE.exists():
        example = SKILL_DIR / "quarterly_report.local.json.example"
        print(f"ERROR: Config file not found: {CONFIG_FILE}", file=sys.stderr)
        print(f"Copy the example and fill in your values:", file=sys.stderr)
        print(f"  cp {example} {CONFIG_FILE}", file=sys.stderr)
        sys.exit(1)
    with open(CONFIG_FILE) as f:
        return json.load(f)


def find_report_file(output_dir: Path):
    """Find the most recent quarterly report markdown in the output dir."""
    reports = sorted(output_dir.glob("Catalyst_Q*_*_Quarterly_Report.md"), reverse=True)
    if not reports:
        print(f"ERROR: No quarterly report found in {output_dir}", file=sys.stderr)
        print("Generate the markdown report first, then run this script.", file=sys.stderr)
        sys.exit(1)
    return reports[0]


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
  body {{
    font-family: 'Google Sans', 'Segoe UI', Arial, sans-serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #202124;
    max-width: 820px;
    margin: 0 auto;
    padding: 40px 60px;
    background: white;
  }}
  h1 {{
    font-size: 20pt;
    color: #ee0000;
    border-bottom: 3px solid #ee0000;
    padding-bottom: 10px;
    margin-top: 0;
    letter-spacing: -0.5px;
  }}
  h2 {{
    font-size: 13pt;
    color: #cc0000;
    margin-top: 28px;
    margin-bottom: 10px;
    border-left: 4px solid #ee0000;
    padding-left: 12px;
  }}
  h3 {{
    font-size: 11pt;
    color: #202124;
    font-weight: 700;
    margin-top: 18px;
    margin-bottom: 6px;
  }}
  p {{ margin: 8px 0; }}
  ul, ol {{ margin: 6px 0; padding-left: 22px; }}
  li {{ margin: 5px 0; line-height: 1.55; }}
  a {{ color: #1a73e8; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  strong {{ color: #202124; }}
  em {{ color: #5f6368; }}
  blockquote {{
    border-left: 4px solid #ee0000;
    margin: 12px 0;
    padding: 10px 18px;
    background: #fff5f5;
    color: #555;
    border-radius: 0 4px 4px 0;
    font-style: italic;
  }}
  table {{ border-collapse: collapse; width: 100%; margin: 14px 0; font-size: 10pt; }}
  th {{ background: #ee0000; color: white; padding: 8px 14px; text-align: left; font-weight: 600; }}
  td {{ border: 1px solid #dadce0; padding: 7px 14px; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #fafafa; }}
  td a {{ word-break: break-all; }}
  hr {{ border: none; border-top: 1px solid #eeeeee; margin: 24px 0; }}
  code {{
    background: #f1f3f4;
    padding: 2px 5px;
    border-radius: 3px;
    font-size: 9.5pt;
    font-family: 'Roboto Mono', 'Courier New', monospace;
  }}
  @media print {{
    body {{ padding: 20px 40px; }}
    h1 {{ font-size: 18pt; }}
    h2 {{ font-size: 12pt; }}
  }}
</style>
</head>
<body>
{content}
</body>
</html>"""


def convert(report_file: Path, output_file: Path) -> Path:
    with open(report_file) as f:
        md_content = f.read()

    title = report_file.stem.replace("_", " ")

    html_body = markdown2.markdown(
        md_content,
        extras=["tables", "fenced-code-blocks", "strike", "target-blank-links", "footnotes"],
    )
    html_full = HTML_TEMPLATE.format(title=title, content=html_body)

    with open(output_file, "w") as f:
        f.write(html_full)

    print(f"HTML written: {output_file}")
    return output_file


def upload(html_path: Path, cfg: dict):
    drive_subfolder = cfg["DRIVE_SUBFOLDER"]
    drive_root_id = cfg["DRIVE_ROOT_FOLDER_ID"]
    drive_url = cfg.get("DRIVE_FOLDER_URL", f"https://drive.google.com/drive/folders/{drive_root_id}")

    result = subprocess.run(
        [
            "rclone", "copy", str(html_path),
            f"gdrive:{drive_subfolder}",
            "--drive-root-folder-id", drive_root_id,
            "-v", "--progress",
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.returncode == 0:
        print(f"\nUploaded to Drive folder: {drive_subfolder}")
        print(f"Folder URL: {drive_url}")
        print(f"\nTo convert to Google Doc:")
        print(f"  Open the folder → right-click the HTML file")
        print(f"  → 'Open with > Google Docs'")
    else:
        print(f"\nUpload error:\n{result.stderr or result.stdout}", file=sys.stderr)
        print(f"HTML saved locally: {html_path}")
        sys.exit(1)


if __name__ == "__main__":
    cfg = load_config()
    output_dir = Path(os.path.expanduser(cfg["OUTPUT_DIR"]))
    report_file = find_report_file(output_dir)
    output_file = report_file.with_suffix(".html")
    print(f"Report: {report_file.name}")
    html_path = convert(report_file, output_file)
    upload(html_path, cfg)
