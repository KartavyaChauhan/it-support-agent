# IT Support Agent

A **mock IT admin panel** (Flask) and a **browser automation agent** that accepts **natural-language** requests and completes them by driving the browser UI (not by calling private HTTP APIs for the same operations).

## Contents

- **`admin_panel/`** — Flask app: login, dashboard, user list/search, user detail (reset password, enable/disable, assign license), create user. Data is stored in **SQLite** at `admin_panel/instance/it_admin.db`.
- **`agent/`** — Integrates **browser-use** with an LLM (**Gemini** by default; OpenAI optional) so each NL string becomes real interactions in Chromium.
- **`main.py`** — CLI: optional smoke test (no LLM), or a quoted natural-language task for the agent.

## Architecture

```
Natural-language task (CLI)
        ↓
   main.py loads .env and starts the agent
        ↓
   LLM (Gemini or OpenAI) plans browser actions
        ↓
   browser-use / Playwright controls Chromium
        ↓
   Flask admin panel + SQLite
```

The agent is intended to **use the web application** like an operator, rather than skip the UI with scripted DOM shortcuts or direct `requests` to the same backend routes for those tasks.

## Design notes

| Choice | Rationale |
|--------|-----------|
| **Flask + SQLite** | Simple to run locally without an external database. |
| **Stable HTML `id`s and labels** | Improves accessibility and gives the automation layer reliable targets. |
| **browser-use** | Provides the LLM ↔ browser tool loop without custom orchestration. |
| **Gemini via `GEMINI_API_KEY`** | Default path for cost-effective demos; OpenAI remains an optional fallback (see `.env.example`). |
| **`allowed_domains` on the browser session** | Restricts navigation to the panel host (and required extension URLs) when using `sensitive_data` for the admin password. |
| **`python main.py --smoke`** | Verifies Playwright can log in and reach the user list **without** LLM API usage. |

## Setup

Python **3.11+** recommended. From the repository root:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Copy **`.env.example`** to **`.env`** and set at least **`GEMINI_API_KEY`** ([Google AI Studio](https://aistudio.google.com/apikey)). Other variables are documented in `.env.example`.

## Running

**1. Start the admin panel** (keep the process running):

```bash
python admin_panel\app.py
```

Browse to `http://127.0.0.1:5000`. Panel login: **`admin`** / **`admin123`** (this is the IT administrator for the mock UI, separate from seeded directory users).

**2. Smoke test (no LLM):**

```bash
python main.py --smoke
```

Expected output includes: `OK: smoke passed (login -> dashboard -> users table).`

**3. Run the agent with a natural-language task:**

```bash
python main.py "reset password for john.doe@company.com"
python main.py "assign Enterprise license to bob.wilson@company.com"
```

On Windows PowerShell, **wrap the entire sentence in quotes** so the shell does not treat the first word as a command name.

- **`IT_ADMIN_BASE_URL`** — Override if the panel is not served at `http://127.0.0.1:5000`.
- **`BROWSER_HEADLESS=true`** — Run Chromium without a visible window.

## Demo suggestions

Example tasks suitable for an end-to-end recording:

1. Reset password for `john.doe@company.com`
2. Assign an Enterprise license to `bob.wilson@company.com`

A typical recording shows the terminal and browser together, runs each command to completion, then briefly explains the architecture diagram above.

## Limitations

- **Mock only**: generated passwords appear in **flash messages** by design — not a production security model.
- The first browser navigation may show a blank page briefly; once the Flask app is reachable, the agent normally continues successfully.
- Optional extensions mentioned in the original brief (Slack/Teams triggers, real SaaS targets, cloud deploy) are **not** included in this repository.

## Repository layout

```
it-support-agent/
├── admin_panel/     # Flask app, templates, local SQLite instance
├── agent/           # browser-use integration, LLM configuration, smoke helper
├── main.py          # CLI entrypoint
├── requirements.txt
└── .env.example
```
