# Sunmount AIC 2026 - Requirement Traceability

## Source files reviewed
- `b8984b9c-4684-4bec-b9f3-2fce7ca908b0.pdf` (problem statement)
- `0f9e4354-5e84-4d83-b194-38349e61a96d (1).docx` (system requirements sheet)

## Coverage matrix
- Inventory management (products schema with code/name/description/weight/price/quantity/last_updated): Implemented in `Product` model and `/products` UI.
- Inventory auto-updates from events:
  - Sales dispatch deducts quantity: `update_order_stage(...dispatch...)`.
  - Purchase completion adds quantity: `update_order_stage(...completed...)`.
  - WIP start deducts raw materials: `start_manufacturing`.
  - WIP completion adds outputs: `complete_manufacturing`.
- Sales and purchase order processing: Implemented with `Order` + `OrderItem`, stage transitions, and list/detail order UI.
- Unlimited products per order (FR21): Implemented through dynamic row builder in `static/app.js`.
- Customer/supplier auto-fill via ID: Implemented through `Partner` master data and select-by-ID during order creation.
- Manufacturing/WIP tracking: Batch lifecycle with start/complete and batch list in `/manufacturing`.
- Order history filters (FR23): `/history?workflow_type=sales|purchases|manufacturing`.
- Export to CSV: `/history/export.csv`.
- INR formatting (FR22): `format_inr` helper (e.g., `₹1,23,456.78`).
- Cloud sync (FR24): WebSocket event stream at `/ws/events` with server-side broadcasts on stock/order/WIP changes.
- Dashboard requirements: summary cards and recent orders on `/`.
- Responsive web layout: CSS grid + mobile breakpoint.
- List-detail interface requirement: `/orders` page uses master list (left) and detail panel (right).

## Non-functional alignment
- Performance target (<3s for 100+ items): `scripts/benchmark_order.py` creates 120-line order and reports latency.
- Data security/deployment:
  - HTTPS + encryption at rest are deployment concerns documented in README.
  - App is cloud-ready via ASGI (`uvicorn` + FastAPI).

## Known scope decisions for hackathon MVP
- Single shared login and roleless access modeled as non-authenticated prototype flow.
- PDF export marked optional in SRS; CSV export implemented now.

