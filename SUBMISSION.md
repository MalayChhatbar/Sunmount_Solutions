# Sunmount Solutions AIC 2026 - Submission Overview

## 1. Project Overview
This Inventory Management System (IMS) is a specialized prototype built for **Sunmount Solutions** to streamline procurement, sales, and manufacturing workflows. It addresses the fragmentation of manual record-keeping by providing a centralized, real-time platform for tracking stock levels, order lifecycles, and WIP batches.

### Key Features Implemented:
- **Unified Inventory Management:** Centralized product master with automatic quantity updates triggered by operational events.
- **Advanced Order Processing:** Supports complex sales and purchase orders with unlimited line items and clear stage transitions (Quotation → Packing → Dispatch → History).
- **Manufacturing (WIP) Tracking:** Robust batch tracking lifecycle from raw material consumption to output generation.
- **Intelligent Dashboard:** Real-time summary of inventory value, unit counts, pending orders, and active WIP batches.
- **Enterprise-Grade UI:** A clean, master/detail interface with searchable filters, color-coded status tags, and responsive design.
- **Cloud-Ready Sync:** Integrated WebSocket channel for near real-time updates across multiple sessions.
- **Security:** Implemented a single-point shared login as per system requirements for controlled internal access.

## 2. Technology Stack & Architecture
- **Backend:** Python 3.12 (FastAPI) - Chosen for high performance, type safety (via Pydantic/SQLModel), and rapid development of ASGI services.
- **Database:** SQLite/SQLModel - Provides a robust relational schema with easy migration paths to PostgreSQL for production cloud deployment.
- **Frontend:** Vanilla JavaScript + CSS + Jinja2 - Delivers a lightweight, zero-latency interface inspired by enterprise tools like Zoho Inventory.
- **Packaging:** `uv` (Astral) - Ensures deterministic builds and lightning-fast dependency management.
- **Deployment:** Dockerized for seamless deployment to AWS, Azure, or GCP.

## 3. How it addresses the Problem Statement
The system eliminates "disconnected tools" by linking procurement (Purchases), sales (Dispatches), and manufacturing (WIP) through a single **Stock Ledger**. Every transaction creates an immutable record, ensuring that stock inaccuracies are minimized and managers have 100% visibility into historical data.

## 4. Instructions to Run
### Local Setup (using `uv`)
1. **Sync dependencies:** `uv sync`
2. **Seed demo data:** `uv run python scripts/seed_demo.py`
3. **Start the app:** `uv run sunmount-ims`
4. **Login:** Access `http://localhost:8000` and use the password: `aic-sunmount-2026`

### Desktop Mode (Windows)
Run `uv run python desktop_launcher.py` to launch as a standalone desktop browser window.

### Cloud/Docker
Build and run via: `docker build -t sunmount-ims . && docker run -p 8000:8000 sunmount-ims`

## 5. Participant Details
- **Name:** [Your Name]
- **Email:** [Your Email]
- **Team:** [Your Team Name]
