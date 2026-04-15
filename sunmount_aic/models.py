from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from sqlalchemy import Column, Numeric
from sqlmodel import Field, SQLModel


class PartnerType(str, Enum):
    customer = "customer"
    supplier = "supplier"


class OrderType(str, Enum):
    sale = "sale"
    purchase = "purchase"


class OrderStage(str, Enum):
    quotation = "quotation"
    packing = "packing"
    dispatch = "dispatch"
    completed = "completed"


class BatchStatus(str, Enum):
    in_progress = "in_progress"
    completed = "completed"


class Product(SQLModel, table=True):
    product_code: str = Field(primary_key=True, index=True, max_length=32)
    name: str = Field(max_length=120)
    description: str = Field(default="", max_length=500)
    weight: float = Field(default=0.0)
    price: Decimal = Field(sa_column=Column(Numeric(12, 2)), default=Decimal("0.00"))
    quantity: int = Field(default=0, ge=0)
    last_updated: datetime = Field(default_factory=lambda: datetime.now(UTC), index=True)


class Partner(SQLModel, table=True):
    partner_id: str = Field(primary_key=True, index=True, max_length=32)
    partner_type: PartnerType = Field(index=True)
    name: str = Field(max_length=120)
    email: str = Field(default="", max_length=120)
    phone: str = Field(default="", max_length=32)
    address: str = Field(default="", max_length=255)


class Order(SQLModel, table=True):
    order_id: Optional[int] = Field(default=None, primary_key=True)
    order_type: OrderType = Field(index=True)
    partner_id: str = Field(foreign_key="partner.partner_id", index=True)
    stage: OrderStage = Field(default=OrderStage.quotation, index=True)
    status: str = Field(default="active", index=True, max_length=32)
    notes: str = Field(default="", max_length=500)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC), index=True)


class OrderItem(SQLModel, table=True):
    order_item_id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="order.order_id", index=True)
    product_code: str = Field(foreign_key="product.product_code", index=True)
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(sa_column=Column(Numeric(12, 2)), default=Decimal("0.00"))


class ManufacturingBatch(SQLModel, table=True):
    batch_number: str = Field(primary_key=True, index=True, max_length=32)
    status: BatchStatus = Field(default=BatchStatus.in_progress, index=True)
    start_date: datetime = Field(default_factory=lambda: datetime.now(UTC), index=True)
    end_date: Optional[datetime] = Field(default=None, index=True)
    notes: str = Field(default="", max_length=500)


class ManufacturingItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    batch_number: str = Field(foreign_key="manufacturingbatch.batch_number", index=True)
    product_code: str = Field(foreign_key="product.product_code", index=True)
    quantity: int = Field(gt=0)
    item_role: str = Field(index=True, max_length=16)  # raw or output


class StockLedger(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_code: str = Field(foreign_key="product.product_code", index=True)
    delta_quantity: int
    event_type: str = Field(index=True, max_length=32)
    reference_type: str = Field(index=True, max_length=32)
    reference_id: str = Field(index=True, max_length=64)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC), index=True)

