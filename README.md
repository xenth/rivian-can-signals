# Rivian Gen 1 CAN signals

A community reference for passive Rivian R1T and R1S telemetry research. All recordings came from one **Gen 1 Rivian R1T Quad Motor** through an EVPlay feed: classic CAN at 500 kbit/s, about 2,700 frames per second, listened to without ever sending. The R1S, other motor configurations and later generations still need independent validation. Match the vehicle generation, connection point, frame ID and payload length before applying a definition. Byte offsets start at zero.

## Findings

| ID | Bytes | Confidence | Interpretation on this feed |
| --- | ---: | --- | --- |
| 0x150 | 6 | In use | Gear is the low nibble of byte 2. Values 1, 2, 3 and 4 mean Park, Reverse, Neutral and Drive. No speed in this frame. |
| 0x150 | 6 | Measured | Byte 0 holds a CRC. The low nibble of byte 1 is a rolling counter from 0 through 14. |
| 0x318 | 8 | Measured | **Vehicle speed.** Bytes 2–3 little-endian, lower 13 bits, signed, 0.058128 km/h per step. 93 frames per second, no smoothing. See [Speed](#speed). |
| 0x6DE | 8 | Measured | Byte 0 is the speed in whole km/h, 10 times per second. |
| 0x317, 0x318, 0x319, 0x31A | 8 | Measured | Byte 0 is the same CRC with a fixed value instead of the ID. The low nibble of byte 1 is a counter from 0 through 14. |
| 0x41F | 3 | Measured | **Driver's door** open is bit 0x80 of byte 1. This frame has a CRC and a counter. |
| 0x420 | 8 | Measured | Driver's door open is bit 0x01 of byte 1. |
| 0x207, 0x420, 0x245 | 8, 8, 7 | Candidate | **Cabin in use**: bit 0x02 of byte 1, bit 0x20 of byte 0, bit 0x08 of byte 1. All three change together. Any of the four doors switches it on, but it stays on with the doors shut while somebody drives or sits inside. It is **not** "a door is open". |
| 0x245 | 7 | Incompatible layout | The published five-byte passenger-door definition does not fit this frame. |
| 0x55B | 6 | Candidate | Average pack state of charge may be the unsigned big-endian word at bytes 4–5 divided by 100. It is **not** the percentage on the truck's screen: 41.3 here at 36% shown, about 67.3 at 65% shown. |
| 0x307–0x30A | 4 | Candidate | Bytes 0–1 little-endian: 0 when parked, up to about 24,000, highest when pulling away. Four alike, so perhaps one for each motor. Not speed. |
| 0x153 | 8 | Conflicting evidence | A published temperature interpretation gives a maximum of 9 °C and minimum of 11 °C on common samples. |
| 0x160 | 8 | Conflicting evidence | The first two bytes strongly match a CRC and counter layout. Treating them as current as in another feed produces implausible parked readings. |

**In use** describes field experience on the reference installation. **Measured** means directly checked against captured traffic. **Candidate** requires independent comparison with ground truth. Negative results are scoped to this feed.

## Speed

Checked on one drive with three stops, up to about 42 mph, against the truck's own whole-number speed and a GPS receiver.

- The step that looks intended, 0.05625 km/h, came out 3.3% below both references at steady speed. **0.058128 km/h** agrees with them within 0.3 mph. That value was fitted on the same drive, so check it on your truck: it may depend on the wheels and tires.
- It reads zero in Park and at every stop, with at most 0.1 mph of noise. It can be a hair below zero.
- **Do not use GPS speed as a fast reference.** The receiver smooths. It ran 1 to 3 seconds behind, and up to 8 when pulling away: 2.7 mph while the truck already did 14.7. Compare at a steady speed only.
- Check the CRC: `crc8(bytes 1 to 7) ^ 0x93 == byte 0`. It held for 81,322 of 81,325 frames in both recordings. The constants for 0x317, 0x319 and 0x31A are 0xAF, 0xD7 and 0x8D.
- Other fields that follow the speed: 0x317, 0x319, 0x31A, 0x305 (from bit 0, 13 bits, 0.0976 km/h per step, minus 198.9) and 0x6E1 (bytes 1–2 big-endian, 0.01 per step). Their exact meaning is open.

## Doors and lids

One run: every door, lid and the charge port opened and closed two or three times, each step marked in the recording.

| Opened | On this feed |
| --- | --- |
| Driver's door | Its own bit in 0x41F and 0x420, in step with all three rounds and once more before a drive |
| Rear left, rear right, front passenger door | No bit of their own. They only switch "cabin in use" on |
| Left and right gear tunnel, tailgate, front trunk | Nothing found, not even "cabin in use". Weaker than the rows above: nothing in the recording proves they were open at the marked moments |
| Charge port | No open or closed. 0x300 byte 4 and 0x291 only move while its motor runs |

"Cabin in use" looks like a door signal as long as you only walk around the parked truck: it comes on with the first door and goes off about 5 seconds after the last one. On a drive it stayed on throughout, with every door shut. Compare any door signal with a drive before trusting it.

For the four doors the times are certain. This truck has power running boards, and their motors most likely cause the load that shows in 0x400 bytes 6 and 7 about 1.1 seconds after each movement of the driver's door. The same loads appear at the other three doors. A search of every bit, of every code of 2 to 4 bits and of every message's rate against those times finds the driver's door and nothing for the other three. One truck, one run.

Not explained: byte 1 bit 10 (hex) of 0x420 follows the driver's door with a short delay and also moves at the two doors on the right, but not in step with them.

False trails: 0x260, 0x219, 0x592 and 0x6DD count on by themselves and can match a door by chance. 0x705, 0x727, 0x728, 0x745 and 0x768 are diagnostic traffic between the truck's own boxes.

## Evidence and limitations

[messages.csv](messages.csv) lists 143 ID and length pairs with at least 20 frames in both a drive and a parked recording, with their rate and checksum (`id`: CRC over the ID and the data as described below; a hex value: the fixed value used instead). The recorder missed about 4 to 5% of the frames, so the real rates are a little higher.

[observations.csv](observations.csv) is the older table: aggregate counts for 137 ID and length pairs with at least 20 samples in each of two earlier parked recordings. The recordings contained 37,118 and 44,653 frames. Logging was intermittent, so counts cannot establish bus rates. The CSV tests the same CRC hypothesis against every pair. Coincidental matches are possible.

For 0x150, start at zero and process the low ID byte, high ID byte, then payload bytes 1 through 5. Use CRC-8 polynomial 0x1D, MSB first, without reflection or final XOR. Compare to byte 0. Of 276 six-byte samples, 267 passed and all 267 indicated Park. Two rejected samples would have produced false Reverse indications without validation. Those two sessions validate only Park. The later recordings add Drive, and all 37,935 six-byte frames in them passed the CRC. Reverse has been seen in everyday use only.

For 0x55B the three words generally follow a high, low, intermediate pattern. The last word yielded session medians of 67.50% and 67.07% across 113 and 102 six-byte frames respectively. The [Battery-Emulator Rivian implementation](https://github.com/dalathegreat/Battery-Emulator/blob/3288283311d9a71b128e5da2ecddf389927d640b/Software/src/battery/RIVIAN-BATTERY.cpp) independently uses this word for average SOC. The truck's screen showed 65% that day, and 36% on a later day when this word said 41.29%. The gap grows as the battery empties, so a fixed offset will not do. Compare several charge levels before displaying it. Range and ordering checks cannot detect all corruption.

The [running-board project](https://github.com/bassrock/rivian-running-board/blob/db8c85b18c47f753bf86015c745d44944d730cdc/re/can/DOORS.md) describes a different 0x245 layout on a passenger-footwell connection. Its [vehicle notes](https://github.com/bassrock/rivian-running-board/blob/db8c85b18c47f753bf86015c745d44944d730cdc/docs/VEHICLE_NOTES.md) give each of the four doors two bits of byte 2 there; only the passenger door was captured moving. So that connection, and not this feed, is the place to look for the other doors. Its bytes 3 and 4 hold more such fields that nobody has mapped yet. Neither the 0x5FF door message nor the 0x208 speed message in [opendbc](https://github.com/commaai/opendbc/blob/0f11193e0e7ee83e6ab190f896a1c563fd9b0c50/opendbc/dbc/rivian_primary_actuator.dbc) appeared in these recordings. Two apparent frunk correlations failed further inspection. Byte 2 of 0x400 stepped periodically and byte 5 of 0x539 drifted through multiple unrelated transitions.

## Try the offline decoder

Use Python 3 with no additional packages. The examples are synthetic.

```sh
python3 decode.py 150 020301000000
python3 decode.py 55B 1B581A901AF4
python3 decode.py 318 81035C0300000000
python3 decode.py 41F 1A8200
python3 -m unittest -v
```

They return Park, a candidate pack SOC of 69%, 49.99 km/h and an open driver's door. An empty object means unsupported or rejected. Expire old readings if updates stop. This research tool has no vehicle connection and sends no CAN messages. Do not rely on it for vehicle control or safety decisions.

## Contribute

Open an issue or pull request with the model, generation, motor configuration, connection point, CAN ID, byte count, bit numbering, byte order, scaling, unit and evidence. Include repeated positive and negative observations and a synthetic test case. For closures, compare at least two full open and close cycles with an idle baseline and separate any automatic lighting changes. Test the R1S upper and lower tailgates independently.

Keep raw captures, timestamps, locations, VINs, account details, device identifiers and private app files out of issues and commits. Publish only sanitized aggregate evidence and synthetic examples. Record conflicting results alongside the original finding and scope each interpretation to the feed where it was observed.

Independent research with no affiliation to Rivian.
