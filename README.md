# CampaignIQ

CampaignIQ is a full-stack machine-learning application that predicts customer
responses to bank term-deposit campaigns through a web interface and Python API.

## Project layout

```text
src/
├── backend/   # FastAPI application
├── frontend/  # React and TypeScript application
├── model/     # Model development code and artifacts
└── tests/     # Backend and frontend tests
docs/          # Project documentation
```

The root `README.md` is the GitHub project landing page; project design and
planning documents are kept in `docs/`.

## Local setup

Install Node.js 24.x with npm, Python 3.12–3.14, and
[uv](https://docs.astral.sh/uv/getting-started/installation/).

From the repository root, install the locked dependencies:

```powershell
npm ci
uv sync --locked --group dev
```

Start the frontend development server:

```powershell
npm run dev
```

Build and type-check the frontend:

```powershell
npm run typecheck
npm run build
```

Run backend tests after test cases have been added:

```powershell
uv run --locked pytest
```

`package-lock.json` and `uv.lock` pin the resolved frontend and Python
dependencies. The Python environment is created in the ignored `.venv/` folder.

## Project documentation

See [`docs/`](docs/) for the requirements, architecture, development plan, user
stories, and selected technology stack.
