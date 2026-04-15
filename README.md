# Sunmount AIC 2026 - Inventory Management System (Python + uv)

This repository contains a hackathon-ready prototype for the Sunmount Solutions AIC 2026 problem statement.

## What is implemented
- Inventory management with product master and stock quantity updates.
- Unified sales/purchase order flows.
- Manufacturing WIP flow with batch start and completion.
- Dashboard with inventory, pending orders, and WIP summaries.
- List-detail UI for order operations.
- Unlimited line items per order via dynamic form rows.
- History filters (`sales`, `purchases`, `manufacturing`) and CSV export.
- INR currency formatting.
- WebSocket event channel for near real-time cloud sync behavior.
- Tests for core inventory mutation workflows.

## Tech stack
- Python 3.12
- FastAPI + Jinja2 templates
- SQLModel + SQLite
- uv for dependency and runtime management

## Project structure
- `sunmount_aic/app.py`: FastAPI app and routes.
- `sunmount_aic/models.py`: DB models.
- `sunmount_aic/services.py`: business workflow logic.
- `sunmount_aic/templates/`: responsive web UI.
- `sunmount_aic/static/`: CSS and JS assets.
- `scripts/seed_demo.py`: demo data bootstrap.
- `scripts/benchmark_order.py`: performance check for 100+ order rows.
- `tests/test_workflows.py`: core workflow tests.
- `docs/requirements_traceability.md`: SRS-to-implementation mapping.
- `docs/research_notes.md`: judging/pattern research notes.

## Quick start
```bash
uv sync
uv run python scripts/seed_demo.py
uv run uvicorn sunmount_aic.app:app --reload
```
Open: `http://127.0.0.1:8000`

## Desktop-style launch (Windows)
```bash
uv run python desktop_launcher.py
```
This runs the same app locally and opens it in a desktop-like browser window.

## Run tests
```bash
uv run pytest -q
```

## Performance check (FR target: 100+ items under 3s)
```bash
uv run python scripts/benchmark_order.py
```

## Submission mapping
- Working application: implemented.
- Code repository: this repo.
- 1-2 page documentation: use `docs/requirements_traceability.md` + condensed summary from `docs/research_notes.md`.
- Participant details: add in final submission document.

## Notes for cloud deployment
- Deploy with managed Postgres for production.
- Enforce HTTPS and encryption-at-rest at infrastructure layer.
- Add daily DB backups in cloud scheduler.
