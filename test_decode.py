import unittest
from decode import decode


class DecodeTest(unittest.TestCase):
    def test_gears(self):
        for gear, frame in zip("PRND", ["020301000000", "b80302000000",
                                       "250303000000", "d10304000000"]):
            self.assertEqual(decode(0x150, bytes.fromhex(frame)), {"gear": gear})

    def test_corruption_and_unknown_gear(self):
        for frame in ("020302000000", "4c0305000000", "02030100000000"):
            self.assertEqual(decode(0x150, bytes.fromhex(frame)), {})

    def test_soc(self):
        self.assertEqual(decode(0x55B, bytes.fromhex("1b581a901af4")),
                         {"candidate_pack_soc_pct": 69.0})

    def test_bad_range_or_order(self):
        for frame in ("ffff00001af4", "1a901b581af4", "1b581a901a"):
            self.assertEqual(decode(0x55B, bytes.fromhex(frame)), {})

    def test_unverified_door_signal(self):
        self.assertEqual(decode(0x245, bytes(7)), {})
