import unittest
from v2.campaign import compile_campaign


class CampaignCompilation(unittest.TestCase):
    def test_storage_and_settlement(self):
        lines = compile_campaign().splitlines()
        self.assertEqual(lines[0], "#pragma version 8")
        for op in ("box_get", "box_put", "box_del", "min_balance", "global CreatorAddress", "global Round"):
            self.assertIn(op, lines)
        self.assertEqual(lines.count("itxn_submit"), 2)
        self.assertEqual(lines.count("itxn_field Fee"), 2)
