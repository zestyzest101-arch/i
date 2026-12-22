import os
import tempfile
import unittest
from pathlib import Path

from database import db


class LifeLinkDatabaseTests(unittest.TestCase):
    def setUp(self):
        handle, name = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        self.path = Path(name)
        db.DB_PATH = self.path
        db.init_db()
        db.create_user("Test User", "test@example.com", "StrongPass123", "Community Member", "Chennai")
        self.user = db.verify_user("test@example.com", "StrongPass123")

    def tearDown(self):
        if self.path.exists():
            self.path.unlink()

    def test_password_authentication(self):
        self.assertIsNotNone(self.user)
        self.assertIsNone(db.verify_user("test@example.com", "wrong-password"))

    def test_request_tracking_and_notification(self):
        request_id = db.create_request(self.user["id"], "Food Assistance", "Need food support", "Adyar")
        self.assertEqual(db.list_requests(user_id=self.user["id"])[0]["id"], request_id)
        db.update_request_status(request_id, "Under review", "Being reviewed")
        self.assertEqual(db.list_requests(user_id=self.user["id"])[0]["status"], "Under review")
        self.assertTrue(db.notifications_for(self.user["id"]))

    def test_offer_can_be_closed(self):
        offer_id = db.add_support_offer(self.user["id"], "Books", "Textbooks", "Good condition", "Adyar", "test@example.com")
        self.assertEqual(len(db.list_support_offers()), 1)
        db.close_support_offer(offer_id, self.user["id"])
        self.assertEqual(len(db.list_support_offers()), 0)


if __name__ == "__main__":
    unittest.main()
