from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from .models import BatchStatus, OrderStage, OrderType, PartnerType


class ProductUpsert(BaseModel):
    product_code: str
    name: str
    description: str = ""
    weight: float = 0.0
    price: Decimal
    quantity: int = 0


class PartnerUpsert(BaseModel):
    partner_id: str
    partner_type: PartnerType
    name: str
    email: str = ""
    phone: str = ""
    address: str = ""


class OrderItemInput(BaseModel):
    product_code: str
    quantity: int = Field(gt=0)
    unit_price: Optional[Decimal] = None


class OrderCreate(BaseModel):
    order_type: OrderType
    partner_id: str
    notes: str = ""
    items: list[OrderItemInput]


class OrderStageUpdate(BaseModel):
    stage: OrderStage
    notes: str = ""


class BatchItemInput(BaseModel):
    product_code: str
    quantity: int = Field(gt=0)


class ManufacturingStart(BaseModel):
    batch_number: str
    raw_materials: list[BatchItemInput]
    notes: str = ""


class ManufacturingComplete(BaseModel):
    outputs: list[BatchItemInput]
    notes: str = ""


class DashboardSummary(BaseModel):
    total_inventory_value: Decimal
    total_inventory_units: int
    pending_orders: int
    active_wip_batches: int
    timestamp: datetime


class HistoryRow(BaseModel):
    created_at: datetime
    entity_type: str
    entity_id: str
    workflow_type: str
    status: str

