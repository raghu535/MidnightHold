from database import db
from mcp_client import mcp
from ucp_client import ucp
from datetime import datetime, timedelta
from notifications import send_notification

async def run_watchdog():
    """State A: fetch preferences, query MCP, trigger State B if deal found."""
    print("Running Watchdog...")
    trips = db.get_trip_requests()
    
    for trip in trips:
        rates = await mcp.find_holdable_rates(trip['source'], trip['dest'], trip['dates'])
        
        for rate in rates:
            if rate['price'] < trip['max_price'] and rate['inventory'] < 5:
                print(f"Deal found! Price: {rate['price']}")
                
                # State B: Execute Hold
                expiry_time = (datetime.now() + timedelta(hours=24)).isoformat()
                hold_result = await ucp.create_hold(rate['id'], trip['user_token'], expiry_time)
                
                db.store_hold(
                    pnr=hold_result['pnr'],
                    expiry=expiry_time,
                    transaction_id=hold_result['transaction_id']
                )
                
                # Trigger notification
                send_notification(hold_result['pnr'], expiry_time, rate['id'])
                print(f"Hold executed for {hold_result['pnr']}. Expires at {expiry_time}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_watchdog())
