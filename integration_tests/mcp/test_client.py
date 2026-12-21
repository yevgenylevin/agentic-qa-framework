"""Exercise the independent CLI, including user input, through real stdio."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def run_cli(*arguments: str, input_text: str = "") -> str:
    completed = subprocess.run(
        [sys.executable, "-E", "-s", "-m", "exercises.agentic_qa.mcp_client", *arguments],
        cwd=ROOT,
        input=input_text,
        capture_output=True,
        encoding="utf-8",
        timeout=70,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    return completed.stdout


def test_reproducible_fixture_demo() -> None:
    output = run_cli()
    assert "MCP fixture connected: protocol 2026-07-28" in output
    assert "Tools: qa_analyze_requirement, qa_get_status, qa_request_execution" in output
    assert "Resources: qa://capabilities, qa://workflow/status" in output
    assert 'Fixture status: {"source":"fixture"' in output
    assert 'Fixture analysis: {"source":"fixture"' in output
    assert "Fixture capability policy:" in output
    assert "Execution request: EXECUTION_DISABLED (expected fixture rejection)" in output
    assert "MCP fixture client closed." in output


def test_interactive_menu_and_unsupported_command() -> None:
    output = run_cli(
        "--interactive",
        input_text="help\nstatus\nanalyze\nresources\nexecution-denial\nsecret-marker\nquit\n",
    )
    assert "Commands: discover, status, analyze, resources, execution-denial, help, quit" in output
    assert "Fixture status:" in output
    assert "Fixture analysis:" in output
    assert "Fixture status resource:" in output
    assert "Execution request: EXECUTION_DISABLED" in output
    assert "Unsupported command; use help." in output
    assert "secret-marker" not in output
    assert "MCP fixture client closed." in output
