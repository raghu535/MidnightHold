from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, List, Dict
from monitor import run_watchdog
from safety import run_safety_valve
from database import db
from ucp_client import ucp

app = FastAPI(title="Midnight Hold Agent")

# --- 1. Define the Models (Enforcing the Schema) ---

class PaymentMode(str, Enum):
    AUTHORIZE_ONLY = "AUTHORIZE_ONLY"
    COURTESY_HOLD = "COURTESY_HOLD"

class AutoAction(str, Enum):
    VOID = "VOID"
    CAPTURE = "CAPTURE"

class PaymentProcessing(BaseModel):
    mode: PaymentMode
    capture_deadline: datetime
    auto_action_on_expiry: AutoAction = AutoAction.VOID

class HoldExtension(BaseModel):
    payment_processing: PaymentProcessing
    # Using a dict for flexible policy data
    hold_policy: Dict = Field(default_factory=dict)

class UCPCheckoutRequest(BaseModel):
    ucp_version: str = "2026-01-11"
    intent: str = "RESERVE"
    line_items: List[Dict]
    # This maps the specific extension key to our model
    extensions: Dict[str, HoldExtension]

# --- 2. API Endpoints ---

@app.get("/")
def health_check():
    return {"status": "Midnight Hold Agent is active"}

@app.post("/trigger/monitor")
async def trigger_monitor():
    """Endpoint to be called by Cloud Scheduler every 3-6 hours."""
    await run_watchdog()
    return {"message": "Watchdog monitoring task completed"}

@app.post("/trigger/safety")
async def trigger_safety():
    """Endpoint to be called by Cloud Scheduler every 1 hour."""
    await run_safety_valve()
    return {"message": "Safety valve garbage collection completed"}

@app.post("/agent/execute-hold")
async def execute_hold(target_flight_id: str, user_id: str, background_tasks: BackgroundTasks):
    """
    Called when the Monitor finds a price drop.
    """
    # 1. Calculate safe expiry (23 hours from now to be safe)
    expiry_time = datetime.utcnow() + timedelta(hours=23)

    # 2. Construct the UCP Payload
    hold_config = HoldExtension(
        payment_processing=PaymentProcessing(
            mode=PaymentMode.AUTHORIZE_ONLY,
            capture_deadline=expiry_time,
            auto_action_on_expiry=AutoAction.VOID
        ),
        hold_policy={
            "source_policy_id": "POLICY_US_DOT_24H_FREE_CANCEL",
            "guarantee_instrument_token": "tok_ap2_secure_8832a"
        }
    )

    payload = UCPCheckoutRequest(
        line_items=[{"id": target_flight_id, "quantity": 1}],
        extensions={"dev.ucp.payment.deferred": hold_config}
    )

    # 3. Use UCP Client to initiate hold
    hold_result = await ucp.create_hold_with_payload(payload.dict())

    # 4. Save to Firestore
    db.store_hold(
        pnr=hold_result['pnr'],
        expiry=expiry_time.isoformat(),
        transaction_id=hold_result['transaction_id']
    )

    return {"status": "HOLD_INITIATED", "expires_at": expiry_time, "pnr": hold_result['pnr']}
@app.post("/agent/confirm-hold/{pnr}")
async def confirm_hold(pnr: str):
    """
    Endpoint for the user to click in their notification.
    Updates Firestore so the Safety Valve knows to CAPTURE instead of VOID.
    """
    db.update_hold_status(pnr, 'CONFIRMED_BY_USER')
    return {"message": f"Hold {pnr} confirmed. Payment will be captured shortly."}
