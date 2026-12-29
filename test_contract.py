import unittest
from pathlib import Path
from crowdfunding import compile_programs


class ContractTests(unittest.TestCase):
    def test_generated_files(self):
        for name, source in compile_programs():
            self.assertEqual(Path(__file__).with_name(name).read_text(), source)

    def test_group_and_payment_fields(self):
        instructions = dict(compile_programs())["approval.teal"].splitlines()
        for field in ["global GroupSize", "txn GroupIndex", "gtxn 0 Receiver", "gtxn 0 Sender",
                      "gtxn 0 Amount", "gtxn 0 TypeEnum", "gtxn 0 CloseRemainderTo",
                      "gtxn 0 RekeyTo", "txn RekeyTo", "global CurrentApplicationAddress"]:
            self.assertIn(field, instructions)
        self.assertNotIn("txn Amount", instructions)
        self.assertEqual(instructions.count("app_global_put"), 2)
