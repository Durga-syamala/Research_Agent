# OpenRouter Research Agent (VS Code / Windows)

A beginner-friendly ReAct research agent using an OpenRouter free-model route, local Markdown/TXT retrieval, web search, reflection, human approval, checkpoints, and Markdown + JSON reports.

> **Important:** OpenRouter's free model availability and rate limits can change. The `openrouter/free` router chooses an available free model, but free models may have different tool-calling capabilities. If a selected model does not support tool calling reliably, choose a free model that advertises tool support and set its model slug in `.env`.

## Features

- **Planning:** creates 2–5 research sub-questions.
- **ReAct:** model chooses `search_documents` and `web_search` tools.
- **Local retrieval:** keyword search over files in `docs/` (`.md` and `.txt`).
- **Web search:** uses DuckDuckGo Search via `ddgs`.
- **Reflection:** asks the model to critique and improve the draft.
- **Human approval:** approve, reject, or provide feedback before report files are saved.
- **Checkpoints:** saves run state after research steps; resume with `--resume`.
- **Guardrails:** maximum steps, tool calls, approximate prompt-token budget, and revision count.
- **Outputs:** approved reports are saved as Markdown and JSON in `reports/`.

## 1. Requirements

- Windows 10/11
- Python 3.10 or newer (Python 3.11 recommended)
- VS Code and the Python extension
- An OpenRouter account and API key

Create an API key at <https://openrouter.ai/keys>. Free model availability is not guaranteed; free routes may be rate-limited.

## 2. Open the project in VS Code

1. Extract the ZIP file.
2. In VS Code, choose **File → Open Folder**.
3. Select the extracted `research_agent_openrouter` folder.
4. Open **Terminal → New Terminal**.

## 3. Create and activate a virtual environment

PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt instead:

```cmd
py -m venv .venv
.venv\Scripts\activate.bat
```

## 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Configure your API key

PowerShell:

```powershell
Copy-Item .env.example .env
```

Or Command Prompt:

```cmd
copy .env.example .env
```

Open `.env` and replace the placeholder:

```dotenv
OPENROUTER_API_KEY=your_real_key_here
OPENROUTER_MODEL=openrouter/free
```

Keep `.env` private. It is excluded by `.gitignore`. Never upload it to GitHub or share screenshots containing the key.

## 6. Add local research documents

Put `.md` or `.txt` files in `docs/`. A sample `vector-dbs-notes.md` is included. Retrieval is keyword-based in this starter version; it is not yet embeddings/semantic RAG.

## 7. Run your first task

```bash
python agent.py "Which vector database should a student use for a local RAG project, and why?"
```

The agent will:
1. Print a research plan.
2. Run a bounded ReAct tool loop.
3. Search local notes and the web when it decides those tools are useful.
4. Reflect on its draft.
5. Ask you to `[a]pprove`, `[r]eject`, or provide `[f]eedback`.
6. Save approved reports under `reports/`.

Feedback example: `Add a comparison of free-tier costs and local setup complexity.`

## 8. Resume a checkpoint

Check `checkpoints/` for a file such as `research_20260101_120000_ab12cd.json`. Copy the run ID (filename without `.json`) and run:

```bash
python agent.py --resume research_20260101_120000_ab12cd
```

The checkpoint stores the conversation and progress. Resume continues the research loop from the saved message history. If the process is interrupted in the middle of a network request, the latest completed checkpoint is used.

## 9. Configure guardrails

Edit `.env`:

```dotenv
MAX_STEPS=6
MAX_TOOL_CALLS=8
TOKEN_BUDGET=12000
MAX_REVISIONS=1
```

- `MAX_STEPS`: maximum model/tool-loop iterations.
- `MAX_TOOL_CALLS`: maximum total tool invocations in a run.
- `TOKEN_BUDGET`: approximate prompt-token budget, estimated from message text. This is a safety heuristic, not exact provider token accounting.
- `MAX_REVISIONS`: number of human-feedback revisions.

## Project structure

```text
research_agent_openrouter/
├── agent.py                 # Planning, ReAct loop, reflection, HITL
├── tools.py                 # Tool schemas, validation, implementations
├── storage.py               # Checkpoint and report persistence
├── requirements.txt
├── .env.example
├── .gitignore
├── docs/
│   └── vector-dbs-notes.md
├── checkpoints/              # Runtime checkpoint JSON files
└── reports/                  # Approved Markdown + JSON reports
```

## Troubleshooting

### `OPENROUTER_API_KEY is missing`
Make sure `.env` is in the same folder as `agent.py`, and that the key line has no surrounding quotes or extra spaces.

### Authentication or 401 error
Create/check your key at <https://openrouter.ai/keys>. Ensure the account/key is active.

### Model unavailable / no free model available
Free model availability changes. Check <https://openrouter.ai/collections/free-models>, then set `OPENROUTER_MODEL` to an available free model slug that supports tool calling.

### Tool calls are not returned
Some free models do not reliably support function calling. Choose a model whose OpenRouter model page lists tool/function calling support. The agent cannot use the tools unless the model emits valid tool calls.

### Web search fails
DuckDuckGo search may be temporarily rate-limited or unavailable. The agent reports a tool error and can continue with local evidence. Retry later if needed.

### PowerShell activation is blocked
Use Command Prompt activation (`.venv\Scripts\activate.bat`) or configure your PowerShell execution policy according to your organization's security guidance.

## Current limitations / next upgrades

- Local document search uses simple keyword overlap, not embeddings.
- Web search uses DuckDuckGo snippets; verify important claims against the linked pages.
- Token budget is approximate and does not equal exact model billing tokens.
- Free model availability, tool calling, context windows, and rate limits vary by model/provider.
- This is an educational starter project, not a production security-reviewed system.

Suggested next upgrades: ChromaDB + sentence-transformers, source-page fetching and citation verification, deterministic baseline comparison, structured evaluation, and a Streamlit UI.
