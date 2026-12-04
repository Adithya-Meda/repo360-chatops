"""Unit tests for `/proceed` autonomous remediation helpers."""

from scripts.proceed_remediate import CHECK_FILE_MAP, render_proceed_summary


def test_check_file_map_contains_safe_remediations() -> None:
    assert "codeowners" in CHECK_FILE_MAP
    assert "dependabot" in CHECK_FILE_MAP
    assert CHECK_FILE_MAP["codeowners"][0] == ".github/CODEOWNERS"


def test_render_proceed_summary_formats_table() -> None:
    md = render_proceed_summary(
        [
            {
                "repo": "Adithya-Meda/repo360-chatops",
                "check": "codeowners",
                "file": ".github/CODEOWNERS",
                "status": "✅ PR Opened",
                "pr": "https://github.com/Adithya-Meda/repo360-chatops/pull/2",
            }
        ],
        run_url="https://github.com/Adithya-Meda/repo360-chatops/actions/runs/999",
    )
    assert "## 🛠️ Repo360 `/proceed` Autonomous Remediation Summary" in md
    assert "`Adithya-Meda/repo360-chatops`" in md
    assert "https://github.com/Adithya-Meda/repo360-chatops/pull/2" in md
