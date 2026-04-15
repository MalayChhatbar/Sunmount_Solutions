import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from sunmount_aic.db import create_db_and_tables, get_session
from sunmount_aic.schemas import OrderCreate
from sunmount_aic.services import create_order


def run() -> None:
    create_db_and_tables()
    with get_session() as session:
        items = [{"product_code": "RM-BOLT", "quantity": 1} for _ in range(120)]
        payload = OrderCreate(
            order_type="sale",
            partner_id="CUST-1001",
            notes="Benchmark order with 120 line items",
            items=items,
        )
        start = time.perf_counter()
        create_order(session, payload)
        elapsed = time.perf_counter() - start
        print(f"Created 120-line order in {elapsed:.4f}s")


if __name__ == "__main__":
    run()
