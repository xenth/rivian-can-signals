"""Offline decoder for the observed Gen 1 EVPlay feed. No vehicle I/O."""
import argparse
import json


def valid_crc(identifier, data):
    if not data:
        return False
    crc = 0
    for byte in identifier.to_bytes(2, "little") + data[1:]:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ (0x1D if crc & 128 else 0)) & 255
    return crc == data[0]


def decode(identifier, data):
    if len(data) != 6:
        return {}
    if identifier == 0x150 and valid_crc(identifier, data):
        gear = {1: "P", 2: "R", 3: "N", 4: "D"}.get(data[2] & 15)
        if gear and data[1] & 15 != 15:
            return {"gear": gear}
    if identifier == 0x55B:
        high, low, middle = (int.from_bytes(data[i:i+2], "big") for i in (0, 2, 4))
        if 0 <= low <= middle <= high <= 10000:
            return {"candidate_pack_soc_pct": middle / 100}
    return {}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("identifier", type=lambda value: int(value, 16))
    parser.add_argument("hex_data", type=bytes.fromhex)
    args = parser.parse_args()
    print(json.dumps(decode(args.identifier, args.hex_data)))
