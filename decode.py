"""Offline decoder for the observed Gen 1 EVPlay feed. No vehicle I/O."""
import argparse
import json

# The speed frames use the same CRC-8 with a fixed value instead of their ID.
CRC_CONSTANT = {0x317: 0xAF, 0x318: 0x93, 0x319: 0xD7, 0x31A: 0x8D}
SPEED_KMH_PER_STEP = 0.058128


def crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ (0x1D if crc & 128 else 0)) & 255
    return crc


def valid_crc(identifier, data):
    if not data:
        return False
    if identifier in CRC_CONSTANT:
        return crc8(data[1:]) ^ CRC_CONSTANT[identifier] == data[0]
    return crc8(identifier.to_bytes(2, "little") + data[1:]) == data[0]


def signed(value, bits):
    return value - (1 << bits) if value >> (bits - 1) else value


def decode(identifier, data):
    size = len(data)
    if identifier == 0x150 and size == 6 and valid_crc(identifier, data):
        gear = {1: "P", 2: "R", 3: "N", 4: "D"}.get(data[2] & 15)
        if gear and data[1] & 15 != 15:
            return {"gear": gear}
    if identifier == 0x318 and size == 8 and valid_crc(identifier, data):
        steps = signed(int.from_bytes(data[2:4], "little") & 0x1FFF, 13)
        return {"speed_kmh": round(steps * SPEED_KMH_PER_STEP, 2)}
    if identifier == 0x6DE and size == 8:
        return {"speed_whole_kmh": data[0]}
    if identifier == 0x41F and size == 3 and valid_crc(identifier, data):
        return {"driver_door_open": bool(data[1] & 0x80)}
    if identifier == 0x420 and size == 8:
        return {"driver_door_open": bool(data[1] & 0x01), "candidate_cabin_in_use": bool(data[0] & 0x20)}
    if identifier == 0x207 and size == 8:
        return {"candidate_cabin_in_use": bool(data[1] & 0x02)}
    if identifier == 0x245 and size == 7:
        return {"candidate_cabin_in_use": bool(data[1] & 0x08)}
    if identifier == 0x55B and size == 6:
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
