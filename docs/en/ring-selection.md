# Selecting a ferrite ring for the 433 MHz balun

[Українська](../uk/ring-selection.md) · [Back to README](../../README.md)

A suitable ring with three spread turns shows an impedance magnitude of 500 Ω or more at 433 MHz, mostly
resistive. This can only be verified with an instrument: a high-frequency ferrite and a power ferrite look
identical, and a seller's description is not a substitute for a measurement.

The selection takes two measurements with a vector network analyser:

1. Inductance of 10 turns at 1 MHz quickly rejects power ferrites.
2. Impedance of 3 turns at 433 MHz shows whether the ring will work as a choke. This one decides.

## What you need

- A VNA (NanoVNA or similar) with an open, short and 50 Ω load calibration kit.
- Thin hook-up or enamelled wire, 0.3–0.5 mm, about 30 cm.
- A connector or adapter that lets you attach the ring with leads no longer than 5 mm.

Calibrate separately for each sweep range, at the point where the ring is attached. A calibration made for
another range is not valid.

## Step 1. Screening at 1 MHz

A power ferrite gives itself away by a large inductance: 10 turns on a 10–13 mm ring give tens or hundreds
of microhenries, while a high-frequency ferrite gives a few.

1. Wind 10 turns of thin wire on the ring.
2. Set the sweep to 0.5–5 MHz and do a full calibration.
3. Attach the ring and put the marker at 1 MHz.
4. Read the inductance from the Smith chart readout.

| Inductance of 10 turns at 1 MHz | Conclusion |
|---|---|
| 3–15 µH | high-frequency ferrite, go to step 2 |
| 15–50 µH | doubtful, step 2 decides |
| 100 µH and more | power ferrite, set it aside |

For an Amidon FT-50A-61 ring (12.7 × 7.92 × 6.35 mm) the datasheet value is 75 nH per turn squared ±25 %,
that is 5.6–9.4 µH for 10 turns.

Two more signs of a power ferrite:

- the inductance drops noticeably between 1 and 5 MHz;
- the Q at 1 MHz is low, the reactance being only 10–12 times the resistance.

Example of a rejected ring: 48 µH at 1 MHz with 26.6 + j307 Ω, about 30 µH at 5 MHz.

This step only removes what is clearly unsuitable. A ring that passes step 2 is usable whatever step 1 showed.

## Step 2. Impedance at 433 MHz

This measurement shows the impedance the choke presents to common-mode current at the working frequency.

1. Reduce the winding to 3 turns and spread them evenly around the ring.
2. Set the sweep to 350–450 MHz and do a full calibration.
3. Attach the ring with leads up to 5 mm long and put the marker at 433.5 MHz.
4. Note the impedance as R + jX and calculate the magnitude: the square root of R² + X².
5. Repeat with 2 turns and compare.

The sign of the reactance tells you where the optimum is. Inductive means the winding is still below its
self-resonance and turns can be added. Capacitive means the resonance has been passed and more turns will
only lower the result.

## Acceptance criteria

| Impedance magnitude at 433 MHz | Decision |
|---|---|
| 500 Ω and more | suitable |
| 300–500 Ω | marginal: try another number of turns and spread them better |
| below 300 Ω | not suitable |

Of two options with a similar magnitude, the one with the larger resistive part is better. The reactance of
a choke can be cancelled by the reactance of the cable; resistance cannot.

Common-mode attenuation in a 50 Ω system can be estimated as 20 · log10(1 + |Z| / 100) dB. This is an
order-of-magnitude estimate, not a measured value.

## Reference measurements at 433.5 MHz

| Core | Turns | Impedance, Ω | Magnitude, Ω | Attenuation, dB (estimate) |
|---|---|---|---|---|
| Unmarked ring 10 × 6 × 5 mm | 2 | 396 + j106 | 410 | 14 |
| Unmarked ring 10 × 6 × 5 mm | 3 | 561 − j165 | 585 | 17 |
| FT-50A (12.7 × 7.92 × 6.35 mm), sold as material 61 | 2 | 450 + j36 | 450 | 15 |
| FT-50A (12.7 × 7.92 × 6.35 mm), sold as material 61 | 3 | 540 − j261 | 600 | 17 |
| Snap-on cable ferrite, single pass | 1 | 265 + j174 | 317 | 12 |

All measurements were made with hook-up wire. Both rings are equivalent and three turns is the optimum on
each. Whether the purchased FT-50A is genuine material 61 was not confirmed: its 1 MHz measurement failed
because of a calibration problem. The limit of about 600 Ω seems to be set by the capacitance of the winding
and leads rather than by the ferrite.

Ten turns do not work at 433 MHz: on the rejected ring they gave only 83 − j119 Ω, about 145 Ω.

Snap-on ferrites in series simply add up, so two on the feed cable are expected to match a ring with three
turns (calculated from the single measurement above, not measured).

## Typical measurement errors

| Symptom | Cause | Remedy |
|---|---|---|
| Negative resistance, point outside the Smith chart, return loss above 0 dB | calibration does not match the range, or the connection changed | recalibrate and discard the measurement |
| Low and strongly reactive result at 433 MHz | long leads: each centimetre of wire adds about 27 Ω of reactance | shorten the leads to 5 mm |
| Strongly capacitive impedance and a small magnitude | too many turns, or turns lying close together | reduce to 3 turns and spread them |
| 20–30 % scatter between repeats above 500 Ω | accuracy limit of a one-port measurement | compare rings only by differences larger than the scatter |

Spreading the turns has a clear effect. On the 10 × 6 × 5 mm ring the same three turns gave 524 − j380 Ω
before spreading and 561 − j165 Ω after: the capacitive part more than halved.

## Checking the finished balun in the antenna

1. Wind three spread turns of thin coax (RG-178 or RG-316) and connect it to the feed point with the
   shortest possible leads.
2. Measure the antenna outdoors, 1.5–2 m from the ground, walls and metal.
3. During the measurement, hold the cable with your hand in several places and change its routing.

If the SWR curve does not move, there is practically no common-mode current on the shield. If the minimum
shifts, the balun is weak.

Minimum ring bore for the turns to pass:

| Cable | 2 turns | 3 turns |
|---|---|---|
| RG-178, Ø1.8 mm | 3.6 mm | 3.9 mm |
| RG-316, Ø2.5 mm | 5.0 mm | 5.4 mm |

Confirmed in practice: the antenna in this repository with the 10 × 6 × 5 mm ring and three turns shows
SWR 1.35 at 433.5 MHz outdoors after sealing, with no reaction to a hand on the cable.
