import unittest
from unittest.mock import patch

import telegram_card as card
from test_upgrade import sample


class ReserveCaptionTests(unittest.TestCase):
    def setUp(self):
        self.item = dict(sample(), pets={"dog": 1, "cat": 1}, pet_tier="B",
                         start="2030-02-11", end="2030-03-13", nights=30)

    def test_pet_type_alone_never_implies_urgency(self):
        for reason in (None, "unknown"):
            text = card.caption(dict(self.item, backup_reason=reason))
            self.assertNotIn("Резерв", text)
            self.assertNotIn("наближається виїзд", text)

    def test_confirmed_reserve_has_neutral_label(self):
        text = card.caption(dict(self.item, backup_reason="deadline"))
        self.assertIn("Резерв", text)
        self.assertNotIn("наближається виїзд", text)

    def test_cache_refresh_removes_outdated_reason(self):
        import monitor
        with patch.object(monitor, "get_confirmed", return_value=[]), \
             patch.object(monitor.plan, "should_alert", side_effect=[True, False]):
            monitor.refresh_alert_policy(self.item)
            self.assertEqual(self.item["backup_reason"], "deadline")
            monitor.refresh_alert_policy(self.item)
            self.assertNotIn("backup_reason", self.item)
