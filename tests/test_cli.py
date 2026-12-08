"""Verify cold-storage-report-freshness through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('clock skew',
          {'report': {'device': 'freezer-7',
                      'collected_at': '2026-03-01T10:00:00Z',
                      'received_at': '2026-03-01T12:00:00Z',
                      'celsius': -18},
           'now': '2026-03-01T12:00:00Z',
           'ttl_seconds': 60},
          {'device': 'freezer-7',
           'collected_at': '2026-03-01T10:00:00Z',
           'received_at': '2026-03-01T12:00:00Z',
           'status': 'fresh',
           'celsius': -18},
          None),
         ('inclusive TTL',
          {'report': {'device': 'freezer-7',
                      'collected_at': '2026-03-01T10:00:00Z',
                      'received_at': '2026-03-01T12:00:00Z',
                      'celsius': -18},
           'now': '2026-03-01T12:01:00Z',
           'ttl_seconds': 60},
          {'device': 'freezer-7',
           'collected_at': '2026-03-01T10:00:00Z',
           'received_at': '2026-03-01T12:00:00Z',
           'status': 'fresh',
           'celsius': -18},
          None),
         ('expired',
          {'report': {'device': 'freezer-7',
                      'collected_at': '2026-03-01T10:00:00Z',
                      'received_at': '2026-03-01T12:00:00Z',
                      'celsius': -18},
           'now': '2026-03-01T12:01:01Z',
           'ttl_seconds': 60},
          {'device': 'freezer-7',
           'collected_at': '2026-03-01T10:00:00Z',
           'received_at': '2026-03-01T12:00:00Z',
           'status': 'lost-contact'},
          None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["cold-storage-report-freshness", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
