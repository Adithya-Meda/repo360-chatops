"""Summarize Repo360 Excel reports using GitHub Copilot SDK (Copilot credits, no external API key)."""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from typing import List

from openpyxl import load_workbook

MAX_SHEETS_PER_FILE = 4
MAX_ROWS_PER_SHEET = 20
MAX_COLS_PER_ROW = 8


def extract_workbook_digest(output_dir: Path) -> str:
    """Extract a bounded, plain-text digest from generated .xlsx reports."""
    workbooks = sorted(output_dir.glob("*.xlsx"))
    if not workbooks:
        return "No .xlsx workbooks were generated in the output directory."

    sections: List[str] = []
    for wb_path in workbooks:
        wb = load_workbook(wb_path, read_only=True, data_only=True)
        try:
            sections.append(f"### Workbook: {wb_path.name}")
            for sheet_name in wb.sheetnames[:MAX_SHEETS_PER_FILE]:
                ws = wb[sheet_name]
                rows_preview: List[str] = []
                for idx, row in enumerate(ws.iter_rows(values_only=True)):
                    if idx >= MAX_ROWS_PER_SHEET:
                        break
                    cells = [
                        str(c).replace("\n", " ").strip()[:80]
                        for c in row[:MAX_COLS_PER_ROW]
                    ]
                    if any(cells):
                        rows_preview.append(" | ".join(cells))
                if rows_preview:
                    sections.append(f"**Sheet: {sheet_name}**\n" + "\n".join(rows_preview))
        finally:
            wb.close()

    return "\n\n".join(sections)


def build_deterministic_fallback(
    command: str,
    digest: str,
    run_url: str,
    artifact_name: str,
    copilot_note: str = "",
) -> str:
    """Build a clean Markdown summary when Copilot SDK is unavailable or skipped."""
    workbooks = sorted(Path("./repo360-output").glob("*.xlsx"))
    file_list = "\n".join(f"- `{p.name}`" for p in workbooks) or "- *(No files found)*"
    note_block = f"\n> **Note:** {copilot_note}\n" if copilot_note else ""
    preview = digest[:3000] + ("\n\n*(truncated)*" if len(digest) > 3000 else "")
    return (
        f"## Repo360 `/{command}` Report Ready\n"
        f"{note_block}\n"
        f"### Generated Workbooks\n{file_list}\n\n"
        f"### Download Full Excel Report\n"
        f"- **Workflow Run & Artifact (`{artifact_name}`):** {run_url}\n\n"
        f"<details>\n<summary>Workbook Preview</summary>\n\n{preview}\n\n</details>\n"
    )


async def generate_copilot_summary(command: str, digest: str, model: str) -> str:
    """Use github-copilot-sdk (GITHUB_TOKEN + copilot-requests: write) to summarize findings."""
    from copilot import CopilotClient  # type: ignore[import-not-found]

    client = CopilotClient()
    await client.start()
    try:
        session = await client.create_session({"model": model, "streaming": False})
        prompt = (
            f"You are a senior DevSecOps & Platform Engineering advisor.\n"
            f"A user ran `/{command}` via Repo360 ChatOps on a GitHub Issue.\n"
            f"Below is a bounded preview of the generated Excel report(s):\n\n"
            f"{digest[:12000]}\n\n"
            f"Write a concise, executive GitHub Issue comment in Markdown with:\n"
            f"1. Key Metrics / Highlights (bullet points)\n"
            f"2. Top Risks or Cost/Delivery Opportunities (if any)\n"
            f"3. Recommended Next Actions (advisory only)\n"
            f"Keep it under 350 words and do not fabricate numbers not present in the digest."
        )
        response = await session.send_and_wait({"prompt": prompt})
        if isinstance(response, dict):
            return str(response.get("text") or response.get("content") or "").strip()
        return str(getattr(response, "text", "") or getattr(response, "content", "") or "").strip()
    finally:
        await client.stop()


def main() -> int:
    """Generate summary.md from Repo360 output using Copilot SDK with deterministic fallback."""
    command = os.environ.get("REPO360_COMMAND", "audit")
    output_dir = Path(os.environ.get("OUTPUT_DIR", "./repo360-output"))
    run_url = os.environ.get("RUN_URL", "")
    artifact_name = os.environ.get("ARTIFACT_NAME", "repo360-chatops-reports")
    model = os.environ.get("COPILOT_MODEL", "claude-sonnet-4.5")
    summary_path = Path(os.environ.get("SUMMARY_PATH", "summary.md"))

    digest = extract_workbook_digest(output_dir)
    workbooks = sorted(output_dir.glob("*.xlsx"))
    file_list = "\n".join(f"- `{p.name}`" for p in workbooks) or "- *(No files found)*"

    try:
        ai_text = asyncio.run(generate_copilot_summary(command, digest, model))
        if not ai_text:
            raise RuntimeError("Copilot returned an empty response.")
        markdown = (
            f"## Repo360 `/{command}` Copilot Executive Summary\n\n"
            f"{ai_text}\n\n"
            f"---\n"
            f"### Generated Workbooks\n{file_list}\n\n"
            f"**Download Full `.xlsx` Artifact (`{artifact_name}`):** {run_url}\n"
        )
    except Exception as exc:  # noqa: BLE001
        markdown = build_deterministic_fallback(
            command=command,
            digest=digest,
            run_url=run_url,
            artifact_name=artifact_name,
            copilot_note=f"Copilot summarization unavailable ({type(exc).__name__}: {exc}); showing workbook preview.",
        )

    summary_path.write_text(markdown, encoding="utf-8")
    print(f"Wrote {summary_path} ({len(markdown)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
