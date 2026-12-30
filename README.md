# Rivian Gen 1 CAN signals

A community reference for passive Rivian R1T and R1S telemetry research. Both parked recordings in this dataset came from one **Gen 1 Rivian R1T Quad Motor** through an EVPlay feed. The R1S, other motor configurations and later generations still need independent validation. Match the vehicle generation, connection point, frame ID and payload length before applying a definition. Byte offsets start at zero.

## Findings

| ID | Bytes | Confidence | Interpretation on this feed |
| --- | ---: | --- | --- |
| 0x150 | 6 | In use | Gear is the low nibble of byte 2. Values 1, 2, 3 and 4 mean Park, Reverse, Neutral and Drive. No speed established here. |
| 0x150 | 6 | Measured | Byte 0 holds a CRC. The low nibble of byte 1 is a rolling counter from 0 through 14. |
| 0x55B | 6 | Candidate | Average pack state of charge may be the unsigned big-endian word at bytes 4–5 divided by 100. The displayed battery percentage remains unverified. |
| 0x245 | 7 | Incompatible layout | The published five-byte passenger-door definition does not fit. Our seven-byte data stayed constant through a driver-door cycle. |
| 0x153 | 8 | Conflicting evidence | A published temperature interpretation gives a maximum of 9 °C and minimum of 11 °C on common samples. |
| 0x160 | 8 | Conflicting evidence | The first two bytes strongly match a CRC and counter layout. Treating them as current as in another feed produces implausible parked readings. |

**In use** describes field experience on the reference installation. **Measured** means directly checked against captured traffic. **Candidate** requires independent comparison with ground truth. Negative results are scoped to this feed.

## Evidence and limitations

[observations.csv](observations.csv) contains aggregate counts for 137 ID and length pairs with at least 20 samples in each of two parked recordings. The recordings contained 37,118 and 44,653 frames. Logging was intermittent, so counts cannot establish bus rates. The CSV tests the same CRC hypothesis against every pair. Coincidental matches are possible.

For 0x150, start at zero and process the low ID byte, high ID byte, then payload bytes 1 through 5. Use CRC-8 polynomial 0x1D, MSB first, without reflection or final XOR. Compare to byte 0. Of 276 six-byte samples, 267 passed and all 267 indicated Park. Two rejected samples would have produced false Reverse indications without validation. The other gear values come from the field decoder. These parked sessions alone validate only Park.

For 0x55B the three words generally follow a high, low, intermediate pattern. The last word yielded session medians of 67.50% and 67.07% across 113 and 102 six-byte frames respectively. The [Battery-Emulator Rivian implementation](https://github.com/dalathegreat/Battery-Emulator/blob/3288283311d9a71b128e5da2ecddf389927d640b/Software/src/battery/RIVIAN-BATTERY.cpp) independently uses this word for average SOC. Compare several charge levels with a separate reference before displaying it. Range and ordering checks cannot detect all corruption.

The [running-board project](https://github.com/bassrock/rivian-running-board/blob/db8c85b18c47f753bf86015c745d44944d730cdc/re/can/DOORS.md) describes a different 0x245 layout on a passenger-footwell connection. Neither the 0x5FF door message nor the 0x208 speed message in [opendbc](https://github.com/commaai/opendbc/blob/0f11193e0e7ee83e6ab190f896a1c563fd9b0c50/opendbc/dbc/rivian_primary_actuator.dbc) appeared in these recordings. Two apparent frunk correlations failed further inspection. Byte 2 of 0x400 stepped periodically and byte 5 of 0x539 drifted through multiple unrelated transitions.

## Try the offline decoder

Use Python 3 with no additional packages. Both examples are synthetic.

```sh
python3 decode.py 150 020301000000
python3 decode.py 55B 1B581A901AF4
python3 -m unittest -v
```

The first example returns Park and the second returns a candidate pack SOC of 69%. An empty object means unsupported or rejected. Expire old readings if updates stop. This research tool has no vehicle connection and sends no CAN messages. Do not rely on it for vehicle control or safety decisions.

## Contribute

Open an issue or pull request with the model, generation, motor configuration, connection point, CAN ID, byte count, bit numbering, byte order, scaling, unit and evidence. Include repeated positive and negative observations and a synthetic test case. For closures, compare at least two full open and close cycles with an idle baseline and separate any automatic lighting changes. Test the R1S upper and lower tailgates independently.

Keep raw captures, timestamps, locations, VINs, account details, device identifiers and private app files out of issues and commits. Publish only sanitized aggregate evidence and synthetic examples. Record conflicting results alongside the original finding and scope each interpretation to the feed where it was observed.

Independent research with no affiliation to Rivian.
