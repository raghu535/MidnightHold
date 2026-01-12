from google.cloud import firestore
import os

class Database:
    def __init__(self):
        # Assumes GOOGLE_APPLICATION_CREDENTIALS is set in environment
        self.db = firestore.Client()
        self.trips_ref = self.db.collection('TripRequests')
        self.holds_ref = self.db.collection('ActiveHolds')

    def get_trip_requests(self):
        """Fetch User_Preferences from Firestore."""
        docs = self.trips_ref.stream()
        return [doc.to_dict() for doc in docs]

    def store_hold(self, pnr, expiry, transaction_id):
        """Store Active_Holds in Firestore."""
        self.holds_ref.document(pnr).set({
            'pnr': pnr,
            'expiry': expiry,
            'transaction_id': transaction_id,
            'status': 'HELD'
        })

    def get_expiring_holds(self, threshold_seconds):
        """Find holds expiring within threshold."""
        # Query logic for expiry < now + threshold
        pass

    def update_hold_status(self, pnr, status):
        """Update hold status (e.g., CONFIRMED_BY_USER)."""
        self.holds_ref.document(pnr).update({'status': status})

db = Database()
