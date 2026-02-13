"""
MCP server that exposes the Refactoring Orchestrator as a tool for Archestra.
Run this so Archestra can invoke refactoring from the chat UI.

Usage from Archestra: Add MCP server with command:
  python /path/to/wemakedevs2/mcp_server.py
  (with working directory = project root, and venv activated if needed)
"""

import asyncio
import json
import subprocess
import sys
from pathlib import Path

# Project root (directory containing main.py)
PROJECT_ROOT = Path(__file__).resolve().parent
RESULTS_FILE = PROJECT_ROOT / "output" / "results.json"


def run_refactor(codebase_path: str = "demo_project") -> str:
    """
    Run the AI-powered codebase refactoring orchestrator on a codebase.

    Args:
        codebase_path: Path to the codebase directory (relative to workspace), e.g. 'demo_project'.

    Returns:
        A summary of the refactoring run (status, phases, issue counts).
    """
    try:
        cmd = [
            sys.executable,
            str(PROJECT_ROOT / "main.py"),
            "--codebase-path", codebase_path,
            "--no-approval",
        ]
        result = subprocess.run(
            cmd,
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=300,
        )
        # Read results if present
        summary_parts = [f"Exit code: {result.returncode}"]
        if RESULTS_FILE.exists():
            with open(RESULTS_FILE) as f:
                data = json.load(f)
            summary_parts.append(f"Status: {data.get('status', 'unknown')}")
            summary_parts.append(f"Run ID: {data.get('run_id', '')}")
            workflow = data.get("workflow", [])
            for phase in workflow:
                name = phase.get("phase", "?")
                res = phase.get("results", {})
                if isinstance(res, dict):
                    if name == "analysis" and "code_analysis" in res:
                        issues = res["code_analysis"].get("issues", [])
                        summary_parts.append(f"Analysis: {len(issues)} issues found")
                    elif name == "planning" and "refactoring_plan" in res:
                        tasks = res["refactoring_plan"].get("total_tasks", 0)
                        summary_parts.append(f"Planning: {tasks} tasks")
                    elif name == "transformation" and "transformation_results" in res:
                        tr = res["transformation_results"]
                        summary_parts.append(f"Transformation: {tr.get('status', '?')}")
            return "\n".join(summary_parts)
        return "\n".join(summary_parts) + "\n(No results.json found; check project run.)"
    except subprocess.TimeoutExpired:
        return "Error: Refactoring run timed out after 5 minutes."
    except Exception as e:
        return f"Error running refactor: {e}"


def main():
    # Try to use MCP SDK if available (for Archestra / any MCP client)
    try:
        from mcp.server.fastmcp import FastMCP
        mcp = FastMCP("Refactoring Orchestrator")

        @mcp.tool()
        def run_refactor_tool(codebase_path: str = "demo_project") -> str:
            """Run the refactoring orchestrator on a codebase. Use codebase_path like 'demo_project' or your repo path relative to workspace."""
            return run_refactor(codebase_path=codebase_path)

        mcp.run()
    except ImportError:
        # No MCP SDK: run as a simple CLI for testing
        path = sys.argv[1] if len(sys.argv) > 1 else "demo_project"
        print(run_refactor(codebase_path=path))


if __name__ == "__main__":
    main()
