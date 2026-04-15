from __future__ import annotations

import csv
import io
from datetime import UTC, datetime
from decimal import Decimal
from typing import Iterable

from fastapi import HTTPException
from sqlmodel import Session, col, func, select

from .models import (
    BatchStatus,
    ManufacturingBatch,
    ManufacturingItem,
    Order,
    OrderItem,
    OrderStage,
    OrderType,
    Partner,
    Product,
    StockLedger,
)
from .schemas import (
    DashboardSummary,
    HistoryRow,
    ManufacturingComplete,
    ManufacturingStart,
    OrderCreate,
)


def now_utc() -> datetime:
    return datetime.now(UTC)


def format_inr(value: Decimal | float | int) -> str:
    amount = Decimal(value).quantize(Decimal("0.01"))
    sign = "-" if amount < 0 else ""
    amount = abs(amount)
    whole, frac = f"{amount:.2f}".split(".")
    if len(whole) > 3:
        prefix = whole[:-3]
        groups = []
        while len(prefix) > 2:
            groups.insert(0, prefix[-2:])
            prefix = prefix[:-2]
        if prefix:
            groups.insert(0, prefix)
        whole = ",".join(groups + [whole[-3:]])
    return f"{sign}\u20b9{whole}.{frac}"


def upsert_product(session: Session, payload: Product) -> Product:
    model = session.get(Product, payload.product_code)
    if model is None:
        model = payload
        session.add(model)
    else:
        model.name = payload.name
        model.description = payload.description
        model.weight = payload.weight
        model.price = payload.price
        model.quantity = payload.quantity
        model.last_updated = now_utc()
    session.commit()
    session.refresh(model)
    return model


def upsert_partner(session: Session, payload: Partner) -> Partner:
    model = session.get(Partner, payload.partner_id)
    if model is None:
        model = payload
        session.add(model)
    else:
        model.partner_type = payload.partner_type
        model.name = payload.name
        model.email = payload.email
        model.phone = payload.phone
        model.address = payload.address
    session.commit()
    session.refresh(model)
    return model


def _write_stock_ledger(
    session: Session,
    *,
    product_code: str,
    delta_quantity: int,
    event_type: str,
    reference_type: str,
    reference_id: str,
) -> None:
    session.add(
        StockLedger(
            product_code=product_code,
            delta_quantity=delta_quantity,
            event_type=event_type,
            reference_type=reference_type,
            reference_id=reference_id,
        )
    )


def create_order(session: Session, payload: OrderCreate) -> Order:
    if not payload.items:
        raise HTTPException(status_code=400, detail="Order must contain at least one product.")
    partner = session.get(Partner, payload.partner_id)
    if partner is None:
        raise HTTPException(status_code=404, detail=f"Partner {payload.partner_id} not found.")
    order = Order(order_type=payload.order_type, partner_id=payload.partner_id, notes=payload.notes)
    session.add(order)
    session.flush()
    for item in payload.items:
        product = session.get(Product, item.product_code)
        if product is None:
            raise HTTPException(status_code=404, detail=f"Product {item.product_code} not found.")
        unit_price = item.unit_price if item.unit_price is not None else product.price
        session.add(
            OrderItem(
                order_id=order.order_id,
                product_code=item.product_code,
                quantity=item.quantity,
                unit_price=unit_price,
            )
        )
    session.commit()
    session.refresh(order)
    return order


def _get_order_items(session: Session, order_id: int) -> list[OrderItem]:
    return list(session.exec(select(OrderItem).where(OrderItem.order_id == order_id)))


def update_order_stage(session: Session, order_id: int, stage: OrderStage, notes: str = "") -> Order:
    order = session.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")

    previous_stage = order.stage
    order.stage = stage
    if notes:
        order.notes = f"{order.notes}\n{notes}".strip()

    # Trigger inventory events once per lifecycle transition.
    if order.order_type == OrderType.sale and stage == OrderStage.dispatch and previous_stage != OrderStage.dispatch:
        for item in _get_order_items(session, order_id):
            product = session.get(Product, item.product_code)
            if product is None:
                raise HTTPException(status_code=404, detail=f"Product {item.product_code} not found.")
            if product.quantity < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for product {product.product_code}.",
                )
            product.quantity -= item.quantity
            product.last_updated = now_utc()
            _write_stock_ledger(
                session,
                product_code=product.product_code,
                delta_quantity=-item.quantity,
                event_type="sales_dispatch",
                reference_type="order",
                reference_id=str(order_id),
            )

    if (
        order.order_type == OrderType.purchase
        and stage == OrderStage.completed
        and previous_stage != OrderStage.completed
    ):
        for item in _get_order_items(session, order_id):
            product = session.get(Product, item.product_code)
            if product is None:
                raise HTTPException(status_code=404, detail=f"Product {item.product_code} not found.")
            product.quantity += item.quantity
            product.last_updated = now_utc()
            _write_stock_ledger(
                session,
                product_code=product.product_code,
                delta_quantity=item.quantity,
                event_type="purchase_completion",
                reference_type="order",
                reference_id=str(order_id),
            )

    if stage == OrderStage.completed:
        order.status = "completed"

    session.commit()
    session.refresh(order)
    return order


def start_manufacturing(session: Session, payload: ManufacturingStart) -> ManufacturingBatch:
    if session.get(ManufacturingBatch, payload.batch_number):
        raise HTTPException(status_code=400, detail="Batch already exists.")
    batch = ManufacturingBatch(batch_number=payload.batch_number, notes=payload.notes)
    session.add(batch)
    for raw in payload.raw_materials:
        product = session.get(Product, raw.product_code)
        if product is None:
            raise HTTPException(status_code=404, detail=f"Product {raw.product_code} not found.")
        if product.quantity < raw.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for raw material {raw.product_code}.",
            )
        product.quantity -= raw.quantity
        product.last_updated = now_utc()
        session.add(
            ManufacturingItem(
                batch_number=payload.batch_number,
                product_code=raw.product_code,
                quantity=raw.quantity,
                item_role="raw",
            )
        )
        _write_stock_ledger(
            session,
            product_code=raw.product_code,
            delta_quantity=-raw.quantity,
            event_type="wip_start",
            reference_type="batch",
            reference_id=payload.batch_number,
        )
    session.commit()
    session.refresh(batch)
    return batch


def complete_manufacturing(
    session: Session, batch_number: str, payload: ManufacturingComplete
) -> ManufacturingBatch:
    batch = session.get(ManufacturingBatch, batch_number)
    if batch is None:
        raise HTTPException(status_code=404, detail="Batch not found.")
    if batch.status == BatchStatus.completed:
        raise HTTPException(status_code=400, detail="Batch already completed.")
    for output in payload.outputs:
        product = session.get(Product, output.product_code)
        if product is None:
            raise HTTPException(status_code=404, detail=f"Product {output.product_code} not found.")
        product.quantity += output.quantity
        product.last_updated = now_utc()
        session.add(
            ManufacturingItem(
                batch_number=batch_number,
                product_code=output.product_code,
                quantity=output.quantity,
                item_role="output",
            )
        )
        _write_stock_ledger(
            session,
            product_code=output.product_code,
            delta_quantity=output.quantity,
            event_type="wip_completion",
            reference_type="batch",
            reference_id=batch_number,
        )
    batch.status = BatchStatus.completed
    batch.end_date = now_utc()
    if payload.notes:
        batch.notes = f"{batch.notes}\n{payload.notes}".strip()
    session.commit()
    session.refresh(batch)
    return batch


def get_dashboard_summary(session: Session) -> DashboardSummary:
    products = list(session.exec(select(Product)))
    inventory_value = sum((p.price * p.quantity for p in products), start=Decimal("0.00"))
    inventory_units = sum(p.quantity for p in products)
    pending_orders = session.exec(
        select(func.count()).select_from(Order).where(Order.status != "completed")
    ).one()
    active_wip_batches = session.exec(
        select(func.count()).select_from(ManufacturingBatch).where(ManufacturingBatch.status == BatchStatus.in_progress)
    ).one()
    return DashboardSummary(
        total_inventory_value=inventory_value,
        total_inventory_units=inventory_units,
        pending_orders=int(pending_orders),
        active_wip_batches=int(active_wip_batches),
        timestamp=now_utc(),
    )


def get_history(session: Session, workflow_type: str | None = None) -> list[HistoryRow]:
    rows: list[HistoryRow] = []
    if workflow_type in (None, "sales", "purchases"):
        order_type = None
        if workflow_type == "sales":
            order_type = OrderType.sale
        if workflow_type == "purchases":
            order_type = OrderType.purchase
        statement = select(Order).order_by(col(Order.created_at).desc())
        if order_type is not None:
            statement = statement.where(Order.order_type == order_type)
        for order in session.exec(statement):
            rows.append(
                HistoryRow(
                    created_at=order.created_at,
                    entity_type="order",
                    entity_id=str(order.order_id),
                    workflow_type=order.order_type.value,
                    status=order.stage.value,
                )
            )
    if workflow_type in (None, "manufacturing"):
        for batch in session.exec(select(ManufacturingBatch).order_by(col(ManufacturingBatch.start_date).desc())):
            rows.append(
                HistoryRow(
                    created_at=batch.start_date,
                    entity_type="batch",
                    entity_id=batch.batch_number,
                    workflow_type="manufacturing",
                    status=batch.status.value,
                )
            )
    rows.sort(key=lambda row: row.created_at, reverse=True)
    return rows


def history_as_csv(rows: Iterable[HistoryRow]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["created_at", "entity_type", "entity_id", "workflow_type", "status"])
    for row in rows:
        writer.writerow([row.created_at.isoformat(), row.entity_type, row.entity_id, row.workflow_type, row.status])
    return output.getvalue()

