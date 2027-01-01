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

    def test_speed(self):
        for frame, speed in (("81035c0300000000", 49.99), ("a705000000000000", 0.0), ("2704fe1f00000000", -0.12)):
            self.assertEqual(decode(0x318, bytes.fromhex(frame)), {"speed_kmh": speed})
        for frame in ("82035c0300000000", "81035d0300000000", "81035c03000000"):
            self.assertEqual(decode(0x318, bytes.fromhex(frame)), {})
        self.assertEqual(decode(0x6DE, bytes([50]) + bytes(7)), {"speed_whole_kmh": 50})

    def test_doors(self):
        self.assertEqual(decode(0x41F, bytes.fromhex("1a8200")), {"driver_door_open": True})
        self.assertEqual(decode(0x41F, bytes.fromhex("d30200")), {"driver_door_open": False})
        self.assertEqual(decode(0x41F, bytes.fromhex("d38200")), {})
        self.assertEqual(decode(0x420, bytes([0x20, 0]) + bytes(6)), {"driver_door_open": False, "candidate_cabin_in_use": True})
        self.assertEqual(decode(0x420, bytes([0x20, 1]) + bytes(6)), {"driver_door_open": True, "candidate_cabin_in_use": True})
        self.assertEqual(decode(0x207, bytes([0, 2]) + bytes(6)), {"candidate_cabin_in_use": True})
        self.assertEqual(decode(0x245, bytes([0, 8]) + bytes(5)), {"candidate_cabin_in_use": True})

    def test_other_lengths_are_unknown(self):
        for identifier, size in ((0x245, 5), (0x420, 4), (0x207, 7), (0x41F, 8)):
            self.assertEqual(decode(identifier, bytes(size)), {})
