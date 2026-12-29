# Design notes

[Українська](../uk/design-notes.md) · [Back to README](../../README.md)

## Dimensions

Dimensions come from the Cebik/MoxGen regression for the chosen frequency and wire diameter
(`cad/moxon_calc.py`). For 433.65 MHz and Ø1.78 mm wire: A = 248.1, B = 32.2, C = 12.2, D = 47.8,
E = 92.3 mm.

![Top view](../../images/antenna_top.png)

## NEC2 model

Free space, bare copper wire, no plastic, no balun.

| MHz | Z, Ω | SWR | Gain, dBi | F/B, dB |
|---|---|---|---|---|
| 423.65 | 32.9 − j22.6 | 1.98 | 6.5 | 13.9 |
| 428.65 | 43.0 − j11.1 | 1.32 | 6.2 | 21.8 |
| **433.65** | **52.9 − j2.4** | **1.08** | **5.9** | **35.8** |
| 438.65 | 61.4 + j4.3 | 1.25 | 5.7 | 20.4 |
| 443.65 | 68.3 + j10.1 | 1.43 | 5.4 | 15.9 |

A metal mast behind the reflector (vertical polarisation, simplified thin-wire model) leaves SWR at 1.11
or below and lowers F/B to 17–23 dB.

## Why the tips are in free air

The coupling between the two elements of a Moxon goes through the gap between their tips. A lumped
capacitance added across the gap in the NEC2 model (`cad/moxon_tip_sensitivity.py`) moves the F/B peak down
by roughly 6 MHz for every 0.01 pF. A geometric cross-check agrees: each millimetre of gap is worth about
1.75 MHz, so 0.01 pF equals narrowing the gap by about 3.5 mm.

The lumped capacitor is an approximation, and the F/B peak is the most sensitive figure; SWR reacts more
slowly. The practical conclusion is that plastic or water between the tips matters a lot. That is why:

- the tails are clamped 10 mm away from the tips and the fork spine is 12 mm to the side;
- the gap is set by a removable gauge, not by plastic stops;
- the covers enclose the tips in air, 10–16 mm from the wall sideways and about 8.5 mm along the wire.

![Tip fork without the cover](../../images/tip_fork_open.png)

How much the covers reduce the effect of rain and ice was not measured.

## What a shift costs at the working frequency

The radio frequency does not move; a tuning shift changes the antenna parameters at that frequency.

| Tuning shift downwards | SWR | Forward gain | F/B |
|---|---|---|---|
| 0 | 1.08 | 5.9 dBi | 36 dB |
| 5 MHz | 1.25 | 5.7 dBi | 20 dB |
| 10 MHz | 1.43 | 5.4 dBi | 16 dB |

Forward gain is robust; rear rejection is what suffers.

## Measurements of the built antenna

Outdoors, with both tip covers fitted, 0.5 m RG-316 feed cable.

| State | SWR minimum | Frequency | Impedance |
|---|---|---|---|
| Before sealing | 1.29 | 433.5 MHz | 40.3 + j6.3 Ω |
| Lacquered, covers welded, box sealed | 1.35 | 433.5 MHz | 38.7 + j6.6 Ω |

No trimming was needed. The SWR curve does not react to a hand on the feed cable.

An indoor measurement of the same antenna showed the minimum at 434.5 MHz with SWR 1.17; it moved with the
position in the room and was discarded.

## Balun

The balun is a common-mode choke: three turns of thin coax on a ferrite ring inside the feed box. The wanted
signal travels inside the coax and does not magnetise the core; only current on the outside of the shield
sees the choke impedance, about 585 Ω at 433.5 MHz, mostly resistive.

Estimated loss budget of the system:

| Where | Loss | Basis |
|---|---|---|
| Feed cable, RG-316, 0.5 m | about 0.3 dB | typical cable data |
| Coax inside the balun, 12–15 cm | 0.1–0.2 dB | typical cable data |
| Mismatch at SWR 1.35 | 0.1 dB | measured SWR |
| Ferrite heating by common-mode current | about 0.05 dB | rough estimate |
| Wire resistance | 0.03 dB | NEC2 model |

A 100 kΩ resistor across the feed point bleeds static from the element half connected to the centre conductor.

## Lessons learned

- **Measure outdoors.** Indoors the minimum moved by about 1 MHz with position.
- **Check the feed cable with a 50 Ω load.** A 1.2 m cable assembly showed a return loss of only about
  −21 dB near 433 MHz, with a null at 391.5 MHz. With it the antenna read SWR 1.46 and the minimum appeared
  several megahertz lower, although the antenna itself had not changed.
- **More turns are worse.** At 433 MHz the winding capacitance dominates; ten turns gave 145 Ω, three gave 585 Ω.
- **A ring cannot be judged by its look or its listing.** See [ring selection](ring-selection.md).

## Variants

- `variants/rod-2.0mm/`: parts for a Ø2.0 mm CuZn39Sn brass rod. Dimensions A = 247.9, B = 31.9, C = 12.5,
  D = 47.9, E = 92.3 mm. NEC2 gives SWR 1.08, 5.90 dBi and F/B 33 dB at 433.65 MHz. Not built.
- `variants/ring-ft50a/`: frame with a 19.5 mm seat for an FT-50A ring. Not built.
