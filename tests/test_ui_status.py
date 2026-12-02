import unittest
from app import status_kind
from health import UNKNOWN

class StatusTests(unittest.TestCase):
    def test_enabled(self):
        self.assertEqual(status_kind('Enabled'), 'good')
        self.assertEqual(status_kind('Enabled for all three profiles'), 'good')

    def test_review(self):
        self.assertEqual(status_kind('Disabled / review needed'), 'review')
        self.assertEqual(status_kind('One or more profiles disabled / review needed'), 'review')

    def test_unknown_is_never_good(self):
        for value in (UNKNOWN, 'Not checked', '', None, 'Enabled but unverified'):
            with self.subTest(value=value):
                self.assertEqual(status_kind(value), 'unknown')
