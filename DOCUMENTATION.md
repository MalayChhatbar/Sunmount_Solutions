# Project Documentation: Sunmount Solutions IMS
## APOGEE Innovation Challenge (AIC) 2026

### 1. Executive Summary
The Sunmount Solutions Inventory Management System (IMS) is a high-performance prototype designed to modernize the fragmented inventory processes common in SMEs. Built using a robust event-driven architecture, it seamlessly integrates Procurement (Purchases), Sales (Dispatches), and Manufacturing (WIP) workflows into a single, real-time platform.

### 2. Key Features & Functionality
- **Dynamic Inventory Mutation:** Stock levels are automatically updated based on real-time business events.
  - *Sales Dispatch:* Deducts finished goods from inventory.
  - *Purchase Completion:* Adds raw materials or products to stock.
  - *Manufacturing Start:* Deducts raw materials (WIP start).
  - *Manufacturing Complete:* Adds finished outputs (WIP completion).
- **Infinite Order Scalability:** The "Unlimited Product Rows" feature allows users to add any number of items to a single sales or purchase order using a dynamic UI.
- **Enterprise UI/UX:** Features a professional "List-Detail" interface (inspired by Zoho/Odoo) for rapid navigation, searching, and filtering of orders.
- **Live Cloud Sync:** Utilizes WebSocket technology to push stock and order updates to all active sessions in real time.
- **Shared Authentication:** Implements a streamlined, shared login system to manage internal access for team members.
- **Data Export:** Integrated CSV export for historical reporting and auditability.

### 3. Architecture & Technology Stack
- **Backend:** Python 3.12 + FastAPI (ASGI).
- **ORM/Schema:** SQLModel (SQLAlchemy + Pydantic) for high-performance, type-safe data handling.
- **Frontend:** Vanilla JS, CSS3, and Jinja2 templates (Zero-latency, Lightweight).
- **Database:** SQLite (embedded) for development; designed for easy migration to PostgreSQL for production.
- **Real-Time Layer:** WebSocket event channel for server-side broadcasts.
- **Environment Management:** `uv` (Astral) for deterministic builds and dependency isolation.

### 4. How the System Addresses the Problem Statement
The primary challenge of fragmented spreadsheet-based systems is the lack of a "Single Source of Truth." Our solution addresses this through a **Stock Ledger** system. Every inventory change is recorded as an immutable transaction, providing a clear audit trail. By linking purchasing and manufacturing directly to the inventory database, the system eliminates stock inaccuracies and provides managers with real-time visibility into WIP status and total inventory value.

### 5. Deployment & Execution Instructions
#### **Prerequisites**
- Python 3.12+
- `uv` (Fastest Python package manager)

#### **Quick Start (Development Mode)**
1. **Initialize Environment:**
   ```bash
   uv sync
   ```
2. **Seed Initial Data:**
   ```bash
   uv run python scripts/seed_demo.py
   ```
3. **Launch Application:**
   ```bash
   uv run python main.py
   ```
4. **Access the App:**
   - URL: `http://localhost:8000`
   - **Shared Password:** `aic-sunmount-2026` (Visible on the login screen for convenience).

#### **Testing & Benchmarks**
- **Run Workflow Tests:** `uv run python -m pytest tests/test_workflows.py`
- **Run Performance Benchmark:** `uv run python scripts/benchmark_order.py` (Verified 120-item order in <0.05s).

#### **Docker Deployment**
```bash
docker build -t sunmount-ims .
docker run -p 8000:8000 sunmount-ims
```

### 6. Team Details
- **Team Name:** machhatbar2005
- **Member:** Malay Chhatbar (machhatbar2005@gmail.com)
- **Phone:** +91 9157060922
