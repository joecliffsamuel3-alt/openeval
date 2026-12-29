# OpenEval

**Open-source evaluation infrastructure for AI applications.** OpenEval helps teams build repeatable checks for AI outputs, compare model runs, and inspect quality signals before shipping.

> Status: initial working reference implementation. The deterministic evaluator is intentionally transparent; it is not a substitute for expert review or a validated safety benchmark.

## Why OpenEval?

AI teams often keep evaluation prompts in spreadsheets or one-off scripts. That makes regressions hard to reproduce and model comparisons difficult to audit. OpenEval provides a small API-first foundation with datasets, repeatable evaluation runs, metric results, and a lightweight dashboard.

## Included in this repository

- FastAPI service with SQLite persistence
- Dataset and example CRUD endpoints
- Evaluation runner with exact-match, token-overlap, required-term, and unsupported-claim heuristic checks
- Run history and aggregate score summaries
- Model-agnostic adapter interface (bring your own model/provider)
- Next.js dashboard starter with dataset/run views
- Pytest suite, sample dataset, Docker Compose, CI workflow, and contribution guidance

## Quick start (API)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API. The database is created at `backend/openeval.db` on first launch.

Run tests:

```bash
cd backend
pytest -q
```

## Quick start (dashboard)

Requires Node.js 20+.

```bash
cd frontend
npm install
npm run dev
```

The dashboard expects the API at `http://127.0.0.1:8000`. Set `NEXT_PUBLIC_API_URL` to override it. Start the API first.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Service health |
| `POST` | `/datasets` | Create a dataset |
| `GET` | `/datasets` | List datasets |
| `GET` | `/datasets/{id}` | Get dataset and examples |
| `POST` | `/datasets/{id}/examples` | Add an evaluation example |
| `POST` | `/evaluate` | Evaluate one response |
| `POST` | `/runs` | Evaluate a batch and persist a run |
| `GET` | `/runs` | List previous runs |
| `GET` | `/runs/{id}` | Inspect a run |

### Example request

```bash
curl -X POST http://127.0.0.1:8000/evaluate \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"What is the capital of France?","expected":"Paris","actual":"Paris","required_terms":["Paris"]}'
```

## Evaluation methodology

- **Exact match:** normalized equality of expected and actual output.
- **Token overlap:** F1 score over normalized word tokens; useful as a simple lexical signal, not semantic understanding.
- **Required terms:** fraction of configured terms present in the response.
- **Unsupported-claim heuristic:** flags numeric or certainty-style claims when no reference context is supplied. This is a review signal only, not factuality verification.

The overall score is the mean of available metric scores. Teams should configure thresholds for their use case and add human review for high-impact decisions. Do not use this starter as the sole gate for medical, legal, financial, employment, or other consequential systems.

## Architecture

```text
Next.js dashboard  --->  FastAPI REST API  --->  SQLite (starter persistence)
                               |
                               +--> evaluation engine
                               +--> model adapter interface (bring your own provider)
```

SQLite is suitable for local development and demos. For multi-user production deployments, use PostgreSQL, authentication, rate limiting, secret management, migrations, observability, and a documented data-retention policy.

## Roadmap

1. PostgreSQL + Alembic migrations and authenticated workspaces
2. Provider adapters with secret-safe configuration
3. Semantic similarity and retrieval-grounded factuality evaluators
4. CI action that comments on evaluation regressions
5. Dataset versioning, export/import, and reviewer workflows
6. Public benchmark packs and community-contributed metrics

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Issues and pull requests are welcome. Please include tests for new metrics and document known limitations.

## License

MIT. See [LICENSE](LICENSE).
