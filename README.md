# 🤖 AI-Powered Codebase Refactoring Orchestrator

**2 Fast 2 MCP · Hackathon Project**

An intelligent multi-agent system that analyzes codebases, identifies technical debt, plans refactoring strategies, and safely executes code improvements. Built with **MCP** (Model Context Protocol) and deployable on **Archestra** for centralized orchestration, security, and observability.

---

## 📌 For Judges (2 Fast 2 MCP)

| Criterion | How this project addresses it |
|-----------|-------------------------------|
| **Potential Impact** | Reduces manual refactoring time and technical debt; automates analyze → plan → transform → test → validate with safety (backups, rollback). |
| **Best Use of Archestra** | MCP server (`mcp_server.py`) deploys to Archestra; refactoring runs from Archestra chat. Uses MCP for tools, centralized orchestration, and observability. Docker image provided (`Dockerfile.mcp`). |
| **Technical Implementation** | 6-agent pipeline, MCP-style integrations (GitHub, File System, Git), config-driven orchestration, multiple LLM providers (Groq/OpenAI/Anthropic). |
| **Aesthetics & UX** | CLI output + **Streamlit dashboard** for run visualization; optional **Archestra chat** to trigger refactors. |
| **Creativity** | Rule-based planner (no LLM) for reliable plans; multi-agent orchestration for a single, production-style refactoring workflow. |

**Quick run (no Archestra):** Clone → `pip install -r requirements.txt` → add `.env` with `GROQ_API_KEY` → `python main.py --codebase-path demo_project --no-approval` → `streamlit run web_dashboard.py` for the dashboard.

---

## 🎯 Problem It Solves

- **Technical debt** — Automatically finds and addresses code smells, anti-patterns, and duplication  
- **Risky refactoring** — Runs refactors with validation, backups, and rollback  
- **Manual toil** — Automates the full lifecycle: analyze → plan → transform → test → validate  
- **Code quality** — Keeps behavior the same while improving structure and maintainability  

---

## 🏗️ Architecture

### 6 Specialized Agents

| Agent | Role |
|-------|------|
| **Code Analyzer** | Scans code and reports issues (smells, security, performance) |
| **Pattern Detector** | Finds duplicate code and inconsistent patterns |
| **Refactoring Planner** | Builds a safe, prioritized refactoring plan |
| **Code Transformer** | Applies refactors (with guardrails) |
| **Test Generator** | Generates tests for refactored code |
| **Safety Validator** | Validates syntax, runs tests, and can roll back |

### MCP & Archestra

- **MCP-style integrations**: GitHub, File System, Git (used by the orchestrator)  
- **MCP server**: `mcp_server.py` exposes a **run_refactor** tool for Archestra (or any MCP client)  
- **Archestra**: Deploy as a self-hosted MCP server; run refactoring from Archestra’s chat UI  

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- An LLM API key (**Groq** recommended — free tier, no card required)

### 1. Clone and setup

```bash
git clone <your-repo-url>
cd wemakedevs2
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure

Copy `.env.example` to `.env` and add your Groq API key:

```bash
cp .env.example .env
# Edit .env and set GROQ_API_KEY=your_key
```

Get a free key: [console.groq.com](https://console.groq.com/)

### 3. Run

```bash
# Refactor the demo codebase
python main.py --codebase-path demo_project --no-approval
```

### 4. View results

- **CLI**: Summary is printed and written to `output/results.json`  
- **Web dashboard**: `streamlit run web_dashboard.py` → open the URL shown  

---

## 📋 Features

- ✅ **Multi-agent orchestration** — 6 agents in a clear pipeline  
- ✅ **Rule-based + LLM** — Planner uses deterministic rules; analysis/transforms use LLM  
- ✅ **Security guardrails** — Approval for destructive steps, backups, rollback on failure  
- ✅ **Observability** — Streamlit dashboard over latest run  
- ✅ **Archestra-ready** — MCP server + Dockerfile for deployment  
- ✅ **Free to run** — Works with Groq (and other free-tier LLMs)  

---

## 🛠️ Tech Stack

- **Language**: Python 3.9+  
- **LLM**: Groq (default), OpenAI, Anthropic, Gemini, Ollama  
- **MCP**: Custom MCP server (`mcp_server.py`) + GitHub / File System / Git integrations  
- **UI**: Streamlit (dashboard), Archestra (chat + MCP)  
- **Deploy**: Docker (`Dockerfile.mcp`) for Archestra / containerized MCP  

---

## 📁 Project Structure

```
├── agents/           # Six refactoring agents
├── mcp_servers/      # GitHub, File System, Git clients
├── orchestrator/     # Workflow coordination
├── utils/            # Base agent, helpers
├── config/           # Agent config (YAML)
├── workspace/        # Code to refactor (demo_project included)
├── main.py           # CLI entrypoint
├── mcp_server.py     # MCP server for Archestra
├── web_dashboard.py  # Streamlit dashboard
├── Dockerfile.mcp    # Image for MCP deployment
├── DEMO.md           # Demo scenarios
└── ARCHITECTURE.md   # Design details
```

---

## 🎬 Demo & Archestra

- **Local demo**: Use `workspace/demo_project` and the commands above.  
- **Demo flow**: See `DEMO.md` for scenarios and talking points.  
- **Archestra**: Build the MCP image (`docker build -f Dockerfile.mcp -t refactoring-orchestrator-mcp .`), push to a registry, and add it as a self-hosted MCP server in Archestra; then run refactoring from the chat.

---

## 📝 License

MIT License. Hackathon project — contributions welcome.
