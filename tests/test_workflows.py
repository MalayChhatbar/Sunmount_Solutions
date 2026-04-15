from decimal import Decimal
from sqlmodel import Session, SQLModel
from sunmount_aic.db import create_db_and_tables, engine
from sunmount_aic.models import Partner, PartnerType, Product, OrderType
from sunmount_aic.schemas import ManufacturingComplete, ManufacturingStart, OrderCreate
from sunmount_aic.services import (
    complete_manufacturing,
    create_order,
    start_manufacturing,
    update_order_stage,
    upsert_partner,
    upsert_product,
    get_dashboard_summary,
    get_history,
)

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

def test_product_upsert() -> None:
    with Session(engine) as session:
        # Create
        p1 = Product(product_code="P1", name="Prod 1", price=Decimal("10.00"), quantity=5)
        upsert_product(session, p1)
        # Update
        p1_mod = Product(product_code="P1", name="Prod 1 Mod", price=Decimal("12.00"), quantity=10)
        upsert_product(session, p1_mod)
        
        saved = session.get(Product, "P1")
        assert saved.name == "Prod 1 Mod"
        assert saved.price == Decimal("12.00")
        assert saved.quantity == 10

def test_partner_upsert() -> None:
    with Session(engine) as session:
        pt = Partner(partner_id="PART-1", partner_type=PartnerType.customer, name="Partner 1")
        upsert_partner(session, pt)
        
        pt_mod = Partner(partner_id="PART-1", partner_type=PartnerType.customer, name="Partner 1 Mod")
        upsert_partner(session, pt_mod)
        
        saved = session.get(Partner, "PART-1")
        assert saved.name == "Partner 1 Mod"

def test_dashboard_summary() -> None:
    with Session(engine) as session:
        _seed(session)
        # Seeded: RM-1 (100 @ 100), FG-1 (10 @ 150) -> Total Value: 10000 + 1500 = 11500
        summary = get_dashboard_summary(session)
        assert summary.total_inventory_value == Decimal("11500.00")
        assert summary.total_inventory_units == 110

def test_history_filtering() -> None:
    with Session(engine) as session:
        _seed(session)
        # Create a sale
        create_order(session, OrderCreate(order_type="sale", partner_id="C1", items=[{"product_code": "FG-1", "quantity": 1}]))
        # Create a purchase
        create_order(session, OrderCreate(order_type="purchase", partner_id="S1", items=[{"product_code": "RM-1", "quantity": 1}]))
        # Start a batch
        start_manufacturing(session, ManufacturingStart(batch_number="B-HIST", raw_materials=[{"product_code": "RM-1", "quantity": 1}]))
        
        all_hist = get_history(session)
        assert len(all_hist) == 3
        
        sales_hist = get_history(session, workflow_type="sales")
        assert len(sales_hist) == 1
        assert sales_hist[0].workflow_type == "sale"
        
        mfg_hist = get_history(session, workflow_type="manufacturing")
        assert len(mfg_hist) == 1
        assert mfg_hist[0].workflow_type == "manufacturing"

def test_order_stage_transition_idempotency() -> None:
    with Session(engine) as session:
        _seed(session)
        order = create_order(session, OrderCreate(order_type="sale", partner_id="C1", items=[{"product_code": "FG-1", "quantity": 2}]))
        
        # Dispatch once
        update_order_stage(session, order.order_id, "dispatch")
        p = session.get(Product, "FG-1")
        assert p.quantity == 8
        
        # Dispatch again (should not deduct again)
        update_order_stage(session, order.order_id, "dispatch")
        p = session.get(Product, "FG-1")
        assert p.quantity == 8
