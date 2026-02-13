"""
Streamlit web dashboard for visualizing refactoring runs.

Run with:
    streamlit run web_dashboard.py
"""

import json
from pathlib import Path

import streamlit as st


RESULTS_PATH = Path("output/results.json")


def load_results():
    if not RESULTS_PATH.exists():
        return None
    try:
        with RESULTS_PATH.open("r") as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Failed to load results: {e}")
        return None


def show_overview(results: dict):
    st.subheader("Run Overview")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Run ID", results.get("run_id", "-"))
    with col2:
        st.metric("Status", results.get("status", "-"))
    with col3:
        st.metric("Started At", results.get("started_at", "-"))


def show_phases(results: dict):
    st.subheader("Workflow Phases")
    phases = results.get("workflow", [])
    rows = []
    for phase in phases:
        name = phase.get("phase", "-")
        phase_results = phase.get("results", {})
        status = "unknown"
        details = ""

        if isinstance(phase_results, dict):
            # Try to infer status and details per phase
            if name == "analysis":
                ca = phase_results.get("code_analysis", {})
                status = ca.get("status", "unknown")
                total_issues = ca.get("summary", {}).get("total_issues", 0)
                details = f"{total_issues} issues found"
            elif name == "planning":
                rp = phase_results.get("refactoring_plan", {})
                status = rp.get("status", "unknown")
                total_tasks = rp.get("total_tasks", 0)
                details = f"{total_tasks} tasks planned"
            elif name == "transformation":
                tr = phase_results.get("transformation_results", {})
                status = tr.get("status", "unknown")
                msg = tr.get("message", "")
                details = msg or f"{len(tr.get('changes', []))} file groups changed"
            elif name == "test_generation":
                tg = phase_results.get("test_results", {})
                status = tg.get("status", "unknown")
                details = tg.get("message", "") or f"{len(tg.get('tests', []))} tests"
            elif name == "validation":
                vr = phase_results.get("validation_results", {})
                status = vr.get("status", "unknown")
                all_passed = vr.get("all_passed", False)
                details = "All checks passed" if all_passed else "Some checks failed"

        rows.append(
            {
                "Phase": name,
                "Status": status,
                "Details": details,
            }
        )

    st.table(rows)


def show_issues(results: dict):
    st.subheader("Detected Issues")
    phases = results.get("workflow", [])
    analysis = next((p for p in phases if p.get("phase") == "analysis"), None)
    if not analysis:
        st.info("No analysis phase found.")
        return

    ca = analysis.get("results", {}).get("code_analysis", {})
    issues = ca.get("issues", [])
    if not issues:
        st.success("No issues found in last run.")
        return

    for issue in issues:
        severity = issue.get("severity", "unknown").upper()
        issue_type = issue.get("type", "Issue")
        file = issue.get("file", "")
        line = issue.get("line_number", "-")
        desc = issue.get("description", "")
        suggestion = issue.get("suggestion", "")

        with st.expander(f"[{severity}] {issue_type} in {file}:{line}"):
            st.write(desc)
            if suggestion:
                st.markdown(f"**Suggestion:** {suggestion}")


def main():
    st.set_page_config(page_title="Refactoring Orchestrator Dashboard", layout="wide")
    st.title("AI-Powered Codebase Refactoring Dashboard")
    st.caption("Visual view of the latest refactoring run (powered by MCP-style agents).")

    if not RESULTS_PATH.exists():
        st.warning(
            "No results found yet. Run the orchestrator first:\n\n"
            "`python main.py --codebase-path demo_project --no-approval`"
        )
        return

    results = load_results()
    if not results:
        return

    # Layout: overview + phases + issues
    show_overview(results)
    st.markdown("---")
    show_phases(results)
    st.markdown("---")
    show_issues(results)


if __name__ == "__main__":
    main()

