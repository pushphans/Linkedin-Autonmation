# 03 — Tech Stack

Versions are the current stable releases (verified against PyPI, Dec 2026). Use `>=` constraints in `requirements.txt`.

| Layer | Tech | Version | Why |
|---|---|---|---|
| Frontend hosting | Netlify | static | Free static hosting for the UI; no build step required (vanilla JS) or Vite if preferred. |
| Backend | Python 3.11+ | 3.11 | FastAPI + uvicorn. |
| Web framework | FastAPI | latest | REST API for UI + scheduler trigger. |
| Orchestration | LangGraph | >=1.3 | Explicit workflow sequencing (nodes/edges/conditional edges). |
| LLM framework | LangChain | >=1.7 | Model bindings (langchain-openai, langchain-google-genai, langchain-anthropic). |
| Reasoning agent | Deep Agents | >=0.7 | Autonomous reasoning node (create_deep_agent) for matching and drafting. |
| Browser automation | Playwright (Python) | latest | LinkedIn login/session, job search, apply buttons, DMs. Optional `playwright-stealth`. |
| Database | Supabase (PostgreSQL) | — | Postgres + storage; accessed via SQL from the backend (psycopg / supabase-js). |
| Email | Gmail API | google-api-python | Send cold email from your Gmail + search your mailbox. |
| Job search sources | LinkedIn (Playwright), optional SerpAPI/Tavily | — | LinkedIn via browser automation; web search optional for discovery. |
| Scheduling | Render cron | — | `render.yaml` with `type: cron`, `schedule`, `command`. |

## Python dependencies (backend)

```text
fastapi
uvicorn
langgraph>=1.3
langchain>=1.7
langchain-core>=1.9
langchain-openai>=1.8   # or langchain-google-genai / langchain-anthropic
deepagents>=0.7
playwright
google-api-python
psycopg[binary]        # or supabase-js for Supabase access
pydantic
python-multipart       # for resume file upload
```

Frontend dependencies: none (vanilla JS + fetch) or Vite + React if preferred.

## Model configuration

The Deep Agents node accepts any LangChain chat model. Configure via env, e.g.:

| Provider | Env var | Model string example |
|---|---|---|
| OpenAI | `OPENAI_API_KEY` | `openai:gpt-5` (or an initialized model instance) |
| Google Gemini | `GEMINI_API_KEY` | `google_genai:gemini-4` |
| Anthropic | `ANTHROPIC_API_KEY` | `anthropic:claude-sonnet-4-6` |

Any LangChain chat model works; see the [Deep Agents quickstart](https://docs.langchain.com/oss/python/deepagents/quickstart).
