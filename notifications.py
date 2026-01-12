def send_notification(pnr, expiry, flight_id):
    """
    State B Action: Notify the user about the hold.
    In production, replace this with Firebase Cloud Messaging (FCM) or Email (SendGrid).
    """
    message = f"""
    MIDNIGHT HOLD ALERT:
    I found a deal on Flight {flight_id}! 
    I have executed a 24-hour courtesy hold (PNR: {pnr}).
    Expires at: {expiry}
    
    To confirm and capture payment, visit:
    [Your-App-URL]/agent/confirm-hold/{pnr}
    
    If you do nothing, the hold will automatically be released in 23 hours.
    """
    print("----- NOTIFICATION SENT -----")
    print(message)
    print("-----------------------------")
    # TODO: Add FCM/Email API call here
