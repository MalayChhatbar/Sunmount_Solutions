from decimal import Decimal

from sunmount_aic.db import create_db_and_tables, engine
from sunmount_aic.models import Partner, PartnerType, Product
from sunmount_aic.schemas import ManufacturingComplete, ManufacturingStart, OrderCreate
from sunmount_aic.services import (
    complete_manufacturing,
    create_order,
    start_manufacturing,
    update_order_stage,
    upsert_partner,
    upsert_product,
)
from sqlmodel import Session, SQLModel


def setup_function() -> None:
    SQLModel.metadata.drop_all(engine)
    create_db_and_tables()


def _seed(session: Session) -> None:
    upsert_product(
        session,
        Product(
            product_code="RM-1",
            name="Raw Mat",
            description="raw",
            weight=1.0,
            price=Decimal("100.00"),
            quantity=100,
        ),
    )
    upsert_product(
        session,
        Product(
            product_code="FG-1",
            name="Finished",
            description="fg",
            weight=1.0,
            price=Decimal("150.00"),
            quantity=10,
        ),
    )
    upsert_partner(
        session,
        Partner(partner_id="C1", partner_type=PartnerType.customer, name="Customer 1"),
    )
    upsert_partner(
        session,
        Partner(partner_id="S1", partner_type=PartnerType.supplier, name="Supplier 1"),
    )


def test_sale_dispatch_deducts_inventory() -> None:
    with Session(engine) as session:
        _seed(session)
        order = create_order(
            session,
            OrderCreate(
                order_type="sale",
                partner_id="C1",
                items=[{"product_code": "FG-1", "quantity": 2}],
            ),
        )
        update_order_stage(session, order.order_id, "dispatch")
        product = session.get(Product, "FG-1")
        assert product.quantity == 8


def test_purchase_completion_adds_inventory() -> None:
    with Session(engine) as session:
        _seed(session)
        order = create_order(
            session,
            OrderCreate(
                order_type="purchase",
                partner_id="S1",
                items=[{"product_code": "RM-1", "quantity": 15}],
            ),
        )
        update_order_stage(session, order.order_id, "completed")
        product = session.get(Product, "RM-1")
        assert product.quantity == 115


def test_manufacturing_start_and_complete() -> None:
    with Session(engine) as session:
        _seed(session)
        start_manufacturing(
            session,
            ManufacturingStart(batch_number="B-1", raw_materials=[{"product_code": "RM-1", "quantity": 12}]),
        )
        complete_manufacturing(
            session,
            "B-1",
            ManufacturingComplete(outputs=[{"product_code": "FG-1", "quantity": 6}]),
        )
        raw = session.get(Product, "RM-1")
        fg = session.get(Product, "FG-1")
        assert raw.quantity == 88
        assert fg.quantity == 16

