import sys
from pathlib import Path
from decimal import Decimal

sys.path.append(str(Path(__file__).resolve().parents[1]))

from sunmount_aic.db import create_db_and_tables, get_session
from sunmount_aic.models import Partner, PartnerType, Product
from sunmount_aic.services import upsert_partner, upsert_product


def seed() -> None:
    create_db_and_tables()
    with get_session() as session:
        products = [
            Product(
                product_code="RM-STEEL",
                name="Steel Rail",
                description="Raw structural rail",
                weight=12.5,
                price=Decimal("2200.00"),
                quantity=500,
            ),
            Product(
                product_code="RM-BOLT",
                name="Industrial Bolt",
                description="M12 fastening bolt",
                weight=0.05,
                price=Decimal("12.00"),
                quantity=10000,
            ),
            Product(
                product_code="FG-MOUNT-A",
                name="Solar Mount Kit A",
                description="Finished mounting assembly",
                weight=18.0,
                price=Decimal("5200.00"),
                quantity=100,
            ),
        ]
        partners = [
            Partner(
                partner_id="CUST-1001",
                partner_type=PartnerType.customer,
                name="Shakti Industrial Park",
                email="ops@shakti.example",
                phone="+91-9876500001",
                address="Jaipur",
            ),
            Partner(
                partner_id="SUP-2001",
                partner_type=PartnerType.supplier,
                name="MetalFab Suppliers",
                email="sales@metalfab.example",
                phone="+91-9876500002",
                address="Faridabad",
            ),
        ]

        for product in products:
            upsert_product(session, product)
        for partner in partners:
            upsert_partner(session, partner)

    print("Seed completed.")


if __name__ == "__main__":
    seed()
