import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import dispatch_telegram as queue
from test_upgrade import sample


class QueueTests(unittest.TestCase):
    def test_unicode_breaks_preserved_and_expired_sits_excluded(self):
        item = dict(sample(), introduction="First\u2028Second\u2029Third",
                    discovered_at="2026-10-01T00:00:00+00:00")
        with tempfile.TemporaryDirectory() as tmp, patch.object(queue, "QUEUE", Path(tmp)/"queue"):
            queue.QUEUE.write_text(json.dumps(item, ensure_ascii=False) + "\n", encoding="utf-8")
            rows = queue.read_events(active_on=dt.date(2026, 10, 28))
            self.assertEqual(rows[0]["introduction"], item["introduction"])
            self.assertEqual(queue.read_events(active_on=dt.date(2026, 11, 4)), [])
            self.assertEqual(len(queue.read_events()), 1)
