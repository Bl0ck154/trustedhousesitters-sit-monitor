import datetime as dt
import unittest

from telegram_card import CAP_LIMIT, brief_caption
from telegram_priority import alert_lane
from test_upgrade import sample


class AlertTests(unittest.TestCase):
    def test_intro_on_first_card(self):
        item = dict(sample(), introduction="Only women\nNo couples & <friends>")
        caption = brief_caption(item)
        self.assertIn("Only women No couples &amp; &lt;friends&gt;", caption)
        self.assertNotIn("Від власника", brief_caption(dict(item, introduction=" ")))
        caption = brief_caption(dict(item, introduction="Only women " + "&" * 2000 + " more"))
        self.assertLessEqual(len(caption), CAP_LIMIT)
        self.assertIn("Only women", caption)
        self.assertIn("🐾", caption)

    def test_window_takes_precedence_over_watch_source(self):
        window = (dt.date(2030, 1, 1), dt.date(2030, 1, 31))
        near = dict(start="2030-01-10", end="2030-01-16")
        far = dict(start="2030-05-01", end="2030-05-12")
        self.assertEqual(alert_lane(near, window, [], True), alert_lane(near, window, []))
        self.assertLess(alert_lane(near, window, [], True), alert_lane(far, window, []))
        self.assertLess(alert_lane(far, window, []), alert_lane(far, window, [], True))
        self.assertEqual(alert_lane(near, window, [near], True), 2)


    def test_photo_and_text_use_same_card(self):
        from unittest.mock import patch
        import telegram_upgrade as sender
        item = dict(sample(), introduction="Single sitter only")
        with patch.object(sender, "api", return_value={"message_id": 1}) as api, \
             patch.object(sender.photo_cache, "resolve", side_effect=lambda url: url), \
             patch.object(sender.photo_cache, "remember"):
            sender.send_open("test", "test", item)
            sender.send_open("test", "test", dict(item, photo_urls=[]))
        photo, text = api.call_args_list
        self.assertEqual(photo.args[1], "sendPhoto")
        self.assertEqual(text.args[1], "sendMessage")
        self.assertEqual(photo.args[2]["caption"], text.args[2]["text"])
        self.assertIn("Single sitter only", text.args[2]["text"])
