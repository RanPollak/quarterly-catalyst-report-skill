#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown2"]
# ///
"""Convert quarterly report markdown to styled HTML and upload to Team Q Goals Drive folder."""

import subprocess
import sys
import os
from pathlib import Path

try:
    import markdown2
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "markdown2", "-q"], check=True)
    import markdown2

REPORT_FILE = str(Path.home() / "catalyst weekly/Catalyst_Q2_2026_Quarterly_Report.md")
OUTPUT_FILE = str(Path.home() / "catalyst weekly/Catalyst_Q2_2026_Quarterly_Report.html")
DRIVE_ROOT_ID = "1b1600kPeiJY9NhR4VPFuJQ9TIfuB6UDq"
DRIVE_SUBFOLDER = "Team Q Goals "

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Catalyst Platform Q2 2026 Quarterly Achievements</title>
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
  p {{
    margin: 8px 0;
  }}
  ul, ol {{
    margin: 6px 0;
    padding-left: 22px;
  }}
  li {{
    margin: 5px 0;
    line-height: 1.55;
  }}
  a {{
    color: #1a73e8;
    text-decoration: none;
  }}
  a:hover {{
    text-decoration: underline;
  }}
  strong {{
    color: #202124;
  }}
  em {{
    color: #5f6368;
  }}
  blockquote {{
    border-left: 4px solid #ee0000;
    margin: 12px 0;
    padding: 10px 18px;
    background: #fff5f5;
    color: #555;
    border-radius: 0 4px 4px 0;
    font-style: italic;
  }}
  table {{
    border-collapse: collapse;
    width: 100%;
    margin: 14px 0;
    font-size: 10pt;
  }}
  th {{
    background: #ee0000;
    color: white;
    padding: 8px 14px;
    text-align: left;
    font-weight: 600;
    font-size: 10pt;
  }}
  td {{
    border: 1px solid #dadce0;
    padding: 7px 14px;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #fafafa;
  }}
  td a {{
    word-break: break-all;
  }}
  hr {{
    border: none;
    border-top: 1px solid #eeeeee;
    margin: 24px 0;
  }}
  code {{
    background: #f1f3f4;
    padding: 2px 5px;
    border-radius: 3px;
    font-size: 9.5pt;
    font-family: 'Roboto Mono', 'Courier New', monospace;
  }}
  .meta {{
    color: #5f6368;
    font-size: 10pt;
    margin-bottom: 24px;
    line-height: 1.8;
  }}
  .meta strong {{
    color: #202124;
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


def convert():
    if not os.path.exists(REPORT_FILE):
        print(f"ERROR: Report file not found: {REPORT_FILE}", file=sys.stderr)
        sys.exit(1)

    with open(REPORT_FILE) as f:
        md_content = f.read()

    html_body = markdown2.markdown(
        md_content,
        extras=["tables", "fenced-code-blocks", "strike", "target-blank-links", "footnotes"]
    )

    html_full = HTML_TEMPLATE.format(content=html_body)

    with open(OUTPUT_FILE, "w") as f:
        f.write(html_full)

    print(f"HTML written: {OUTPUT_FILE}")
    return OUTPUT_FILE


def upload(html_path):
    result = subprocess.run(
        ["rclone", "copy", html_path, f"gdrive:{DRIVE_SUBFOLDER}",
         "--drive-root-folder-id", DRIVE_ROOT_ID, "-v", "--progress"],
        capture_output=True, text=True, timeout=60
    )

    if result.returncode == 0:
        print(f"\nUploaded to Team Q Goals folder.")
        print(f"Folder: https://drive.google.com/drive/folders/{DRIVE_ROOT_ID}")
        print(f"\nNext step:")
        print(f"  Open the folder above → right-click the HTML file")
        print(f"  → 'Open with > Google Docs' to convert with full formatting preserved")
    else:
        print(f"\nUpload error: {result.stderr or result.stdout}", file=sys.stderr)
        print(f"HTML file saved locally: {html_path}")
        sys.exit(1)


if __name__ == "__main__":
    html_path = convert()
    upload(html_path)
