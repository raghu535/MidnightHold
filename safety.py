from database import db
from ucp_client import ucp
from datetime import datetime, timedelta

async def run_safety_valve():
    """State C: Check for expiring holds and auto-cancel if not confirmed."""
    print("Running Safety Valve...")
    # Get holds expiring in the next 60 minutes
    expiring_holds = db.get_expiring_holds(threshold_seconds=3600)
    
    for hold in expiring_holds:
        if hold['status'] != 'CONFIRMED_BY_USER':
            print(f"Hold {hold['pnr']} expiring soon and not confirmed. Cancelling...")
            await ucp.cancel_hold(hold['transaction_id'])
            db.update_hold_status(hold['pnr'], 'CANCELLED_EXPIRED')
        else:
            print(f"Hold {hold['pnr']} confirmed. Capturing payment...")
            await ucp.capture_payment(hold['transaction_id'])
            db.update_hold_status(hold['pnr'], 'CAPTURED')

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_safety_valve())
