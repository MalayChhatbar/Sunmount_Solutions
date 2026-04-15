from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from fastapi import Depends, FastAPI, Form, Request, WebSocket, WebSocketDisconnect, Response
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from .db import create_db_and_tables, get_session_gen
from .models import ManufacturingBatch, Order, OrderItem, OrderStage, Partner, Product
from .realtime import ConnectionManager
from .schemas import ManufacturingComplete, ManufacturingStart, OrderCreate, OrderStageUpdate, PartnerUpsert, ProductUpsert
from .services import (
    complete_manufacturing,
    create_order,
    format_inr,
    get_dashboard_summary,
    get_history,
    history_as_csv,
    start_manufacturing,
    update_order_stage,
    upsert_partner,
    upsert_product,
)

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="Sunmount Inventory Management System", version="0.1.0")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

realtime = ConnectionManager()

# Simple shared password for the hackathon
SHARED_PASSWORD = "aic-sunmount-2026"

def is_authenticated(request: Request) -> bool:
    return request.cookies.get("auth_token") == SHARED_PASSWORD

@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    # Allow login page, static files, and health check without authentication
    if request.url.path in ["/login", "/static/styles.css", "/health"] or request.url.path.startswith("/ws/"):
        return await call_next(request)
    
    if not is_authenticated(request):
        return RedirectResponse(url="/login", status_code=303)
    
    return await call_next(request)

@app.on_event("startup")
def on_startup() -> None:
    create_db_and_tables()

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.post("/login")
async def login(password: str = Form(...)):
    if password == SHARED_PASSWORD:
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(key="auth_token", value=SHARED_PASSWORD, httponly=True)
        return response
    return RedirectResponse(url="/login?error=1", status_code=303)

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("auth_token")
    return response

@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, session: Session = Depends(get_session_gen)) -> HTMLResponse:
    summary = get_dashboard_summary(session)
    recent_orders = list(session.exec(select(Order).order_by(Order.created_at.desc()).limit(10)))
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "summary": summary,
            "recent_orders": recent_orders,
            "format_inr": format_inr,
        },
    )

@app.get("/products", response_class=HTMLResponse)
def products_page(request: Request, session: Session = Depends(get_session_gen)) -> HTMLResponse:
    products = list(session.exec(select(Product).order_by(Product.product_code)))
    return templates.TemplateResponse(
        request=request,
        name="products.html",
        context={"products": products, "format_inr": format_inr},
    )

@app.post("/products")
async def create_or_update_product(
    session: Session = Depends(get_session_gen),
    product_code: str = Form(...),
    name: str = Form(...),
    description: str = Form(""),
    weight: float = Form(0.0),
    price: Decimal = Form(...),
    quantity: int = Form(0),
) -> RedirectResponse:
    payload = ProductUpsert(
        product_code=product_code.strip().upper(),
        name=name.strip(),
        description=description.strip(),
        weight=weight,
        price=price,
        quantity=quantity,
    )
    upsert_product(session, Product.model_validate(payload.model_dump()))
    await realtime.broadcast({"event": "stock_changed", "product_code": payload.product_code})
    return RedirectResponse(url="/products", status_code=303)

@app.get("/partners", response_class=HTMLResponse)
def partners_page(request: Request, session: Session = Depends(get_session_gen)) -> HTMLResponse:
    partners = list(session.exec(select(Partner).order_by(Partner.partner_type, Partner.partner_id)))
    return templates.TemplateResponse(
        request=request,
        name="partners.html",
        context={"partners": partners}
    )

@app.post("/partners")
async def create_or_update_partner(
    session: Session = Depends(get_session_gen),
    partner_id: str = Form(...),
    partner_type: str = Form(...),
    name: str = Form(...),
    email: str = Form(""),
    phone: str = Form(""),
    address: str = Form(""),
) -> RedirectResponse:
    payload = PartnerUpsert(
        partner_id=partner_id.strip().upper(),
        partner_type=partner_type,
        name=name.strip(),
        email=email.strip(),
        phone=phone.strip(),
        address=address.strip(),
    )
    upsert_partner(session, Partner.model_validate(payload.model_dump()))
    return RedirectResponse(url="/partners", status_code=303)

@app.get("/orders", response_class=HTMLResponse)
def orders_page(request: Request, session: Session = Depends(get_session_gen)) -> HTMLResponse:
    orders = list(session.exec(select(Order).order_by(Order.created_at.desc()).limit(100)))
    partners = list(session.exec(select(Partner).order_by(Partner.partner_id)))
    products = list(session.exec(select(Product).order_by(Product.product_code)))
    selected_order = orders[0] if orders else None
    selected_items = (
        list(session.exec(select(OrderItem).where(OrderItem.order_id == selected_order.order_id)))
        if selected_order
        else []
    )
    return templates.TemplateResponse(
        request=request,
        name="orders.html",
        context={
            "orders": orders,
            "partners": partners,
            "products": products,
            "selected_order": selected_order,
            "selected_items": selected_items,
            "format_inr": format_inr,
            "stages": list(OrderStage),
        },
    )

@app.get("/orders/{order_id}", response_class=HTMLResponse)
def order_detail_page(order_id: int, request: Request, session: Session = Depends(get_session_gen)) -> HTMLResponse:
    orders = list(session.exec(select(Order).order_by(Order.created_at.desc()).limit(100)))
    partners = list(session.exec(select(Partner).order_by(Partner.partner_id)))
    products = list(session.exec(select(Product).order_by(Product.product_code)))
    selected_order = session.get(Order, order_id)
    selected_items = list(session.exec(select(OrderItem).where(OrderItem.order_id == order_id)))
    return templates.TemplateResponse(
        request=request,
        name="orders.html",
        context={
            "orders": orders,
            "partners": partners,
            "products": products,
            "selected_order": selected_order,
            "selected_items": selected_items,
            "format_inr": format_inr,
            "stages": list(OrderStage),
        },
    )

@app.post("/orders")
async def create_order_form(
    session: Session = Depends(get_session_gen),
    order_type: str = Form(...),
    partner_id: str = Form(...),
    notes: str = Form(""),
    items_json: str = Form(...),
) -> RedirectResponse:
    items_data = json.loads(items_json)
    payload = OrderCreate(order_type=order_type, partner_id=partner_id, notes=notes, items=items_data)
    order = create_order(session, payload)
    await realtime.broadcast({"event": "order_created", "order_id": order.order_id})
    return RedirectResponse(url=f"/orders/{order.order_id}", status_code=303)

@app.post("/orders/{order_id}/stage")
async def update_order_stage_form(
    order_id: int,
    session: Session = Depends(get_session_gen),
    stage: str = Form(...),
    notes: str = Form(""),
) -> RedirectResponse:
    payload = OrderStageUpdate(stage=stage, notes=notes)
    order = update_order_stage(session, order_id=order_id, stage=payload.stage, notes=payload.notes)
    await realtime.broadcast({"event": "order_updated", "order_id": order.order_id, "stage": order.stage.value})
    return RedirectResponse(url=f"/orders/{order_id}", status_code=303)

@app.get("/manufacturing", response_class=HTMLResponse)
def manufacturing_page(request: Request, session: Session = Depends(get_session_gen)) -> HTMLResponse:
    batches = list(session.exec(select(ManufacturingBatch).order_by(ManufacturingBatch.start_date.desc())))
    products = list(session.exec(select(Product).order_by(Product.product_code)))
    return templates.TemplateResponse(
        request=request,
        name="manufacturing.html",
        context={"batches": batches, "products": products}
    )

@app.post("/manufacturing/start")
async def start_manufacturing_form(
    session: Session = Depends(get_session_gen),
    batch_number: str = Form(...),
    notes: str = Form(""),
    raw_materials_json: str = Form(...),
) -> RedirectResponse:
    payload = ManufacturingStart(
        batch_number=batch_number.strip().upper(),
        notes=notes,
        raw_materials=json.loads(raw_materials_json),
    )
    start_manufacturing(session, payload)
    await realtime.broadcast({"event": "wip_started", "batch_number": payload.batch_number})
    return RedirectResponse(url="/manufacturing", status_code=303)

@app.post("/manufacturing/{batch_number}/complete")
async def complete_manufacturing_form(
    batch_number: str,
    session: Session = Depends(get_session_gen),
    notes: str = Form(""),
    outputs_json: str = Form(...),
) -> RedirectResponse:
    payload = ManufacturingComplete(outputs=json.loads(outputs_json), notes=notes)
    complete_manufacturing(session, batch_number, payload)
    await realtime.broadcast({"event": "wip_completed", "batch_number": batch_number})
    return RedirectResponse(url="/manufacturing", status_code=303)

@app.get("/history", response_class=HTMLResponse)
def history_page(request: Request, workflow_type: str | None = None, session: Session = Depends(get_session_gen)) -> HTMLResponse:
    rows = get_history(session, workflow_type=workflow_type)
    return templates.TemplateResponse(
        request=request,
        name="history.html",
        context={"rows": rows, "workflow_type": workflow_type}
    )

@app.get("/history/export.csv")
def export_history_csv(workflow_type: str | None = None, session: Session = Depends(get_session_gen)) -> PlainTextResponse:
    rows = get_history(session, workflow_type=workflow_type)
    return PlainTextResponse(
        content=history_as_csv(rows),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=history_export.csv"},
    )

@app.websocket("/ws/events")
async def ws_events(websocket: WebSocket) -> None:
    await realtime.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        realtime.disconnect(websocket)
