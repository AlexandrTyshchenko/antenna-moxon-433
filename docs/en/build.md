# Build guide

[Українська](../uk/build.md) · [Back to README](../../README.md)

## Bill of materials

| Item | Qty | Notes |
|---|---|---|
| Solid copper wire 2.5 mm² (Ø1.78 mm), insulation removed | about 0.7 m | elements |
| Ferrite ring for the balun | 1 | see [ring selection](ring-selection.md); the built antenna uses a 10 × 6 × 5 mm ring |
| SMA bulkhead jack with RG-316 or RG-178 pigtail, 15 cm | 1 | about 125 mm is used |
| Resistor 100 kΩ, 0.25 W, leaded | 1 | static bleed across the feed point |
| Filament, ABS or ASA | roughly 250 g for all parts (estimate) | no carbon or metal fill |
| Acetone | — | welding ABS parts |
| Neutral-cure silicone sealant | — | wire entries, ring fixing |
| Cyanoacrylate glue | — | locking the wire in the clamps |
| UV-resistant acrylic lacquer | — | ABS degrades in sunlight without a coating |
| Self-amalgamating tape | — | sealing the SMA joint |
| Feed cable with SMA plug | 1 | keep it short |

For the mast clamp: 4 × M4×35 A2 screws with nuts, one stainless worm-drive hose clamp with a band up to 12 mm.

For the wall bracket: 4 × countersunk wood screws 4.5 × 40 mm A2, 4 × M4×25 A2 screws with washers and nuts.

## Printing

Settings used for ABS in an enclosed, heated printer with a 0.4 mm nozzle:

| Setting | Value |
|---|---|
| Layer height | 0.2 mm |
| Nozzle | 250–260 °C, follow the spool label |
| Bed | 95–100 °C |
| Chamber | 55–60 °C, preheat 15–20 min |
| Part cooling | off, up to 20 % on bridges |
| Top and bottom | 5 layers |
| Elephant-foot compensation | 0.15 mm |
| Supports | none |

| Part | Perimeters | Infill | Notes |
|---|---|---|---|
| Frame | 4 | 30–40 % gyroid | orientation as in the file, 5 mm brim |
| Feed box lid | 3 | 30 % | enable thin-wall printing, the fingers are 1.3 mm wide |
| Wire caps | 3 | 100 % | tongue is 1.3 mm wide |
| Tip cover halves | 3 | — | 1.2 mm wall is perimeters only; must be watertight |
| Gap gauge | 3 | 30 % | measure the tooth after printing: 12.2 mm |
| Mast clamp | 5 | 40–50 % | nut pockets on top |
| Wall bracket | 5 | 50 % | L-profile on the bed so layers run along the bend |
| Bending jig | 4 | 30–40 % | any material, PLA or PETG is fine |

The wire channels have 0.25 mm clearance. Print one wire cap and the gap gauge first and test the fit;
if it is tight, add 0.05–0.1 mm of hole compensation in the slicer.

## Bending the elements

Use the [bending jig](bending-jig.md). Blank lengths for a 3 mm bend radius on the wire axis:

- reflector: 341.2 mm, cut about 355 mm
- driven element half: 153.0 mm, cut about 165 mm, two pieces

## Assembly

1. Tin the feed ends of both driven halves before fitting them: ABS softens near 100 °C.
2. Snap the wires into the channels: fork clamps, the groove across the boom for the reflector, the slots in
   the feed box walls.
3. Lay the frame on a flat surface. Insert the gap gauge into a fork between the two clamps, tooth up, against
   the spine. Trim the tails until both tips touch the tooth. Repeat on the other side.
4. Lock the wires in the clamps with a drop of cyanoacrylate, weld the four wire caps with acetone, remove the gauge.
5. Wind the balun: 3 turns of the pigtail through the ring, spread evenly around it. Fit the SMA jack in the rear
   wall and place the ring in its seat.
6. Solder the free end: centre conductor to one driven half, braid to the other, leads as short as possible.
   Solder the 100 kΩ resistor across the same two points.

![Feed box](../../images/feedbox.png)

## Tuning

Measure outdoors, 1.5–2 m away from the ground, walls and metal, pointing into open space. Indoors the curve
moves with every change of position.

1. Fit the tip covers dry, held with tape, and measure SWR.
2. If the minimum is below the target, trim all four tips by 0.5 mm at a time: this raises the frequency.
3. If it is above the target, regenerate the frame for a corrected frequency:
   `python3 moxon_cad.py <433.65 × 433.65 / f_measured>`.
4. Hold the feed cable with your hand and move it. The curve must not react; if it does, the balun is weak.

The built antenna needed no trimming.

## Sealing

1. Lacquer the wire and the frame, let it dry.
2. Weld the flat of each tip cover half to the fork spine with acetone, weld the halves together, seal the
   wire entries with silicone.
3. Feed box: drill a 2 mm drain hole at the lowest point for your mounting position, weld the lid with acetone.
   Do not pot the box completely: sealant between the balun turns changes their capacitance.
4. After connecting the feed cable, wrap the SMA joint with self-amalgamating tape.
5. Measure again at the installation site.

## Mounting

The antenna radiates towards the feed box side.

**Mast clamp**, for 25–50 mm tube. The V-groove on the top face runs along the elements and gives vertical
polarisation; the V-groove on the end face gives horizontal polarisation. Bolt the clamp to the side of the
frame opposite the wire channels.

![Mast clamp](../../images/mast_clamp.png)

**Wall bracket**, 72 × 80 × 64 mm. The antenna points away from the wall and the reflector ends up about
106 mm from it. Shelf vertical gives vertical polarisation, shelf horizontal gives horizontal. Arc slots
allow ±20° of adjustment. Fix the bracket to the wall first, then the frame. The bracket cannot aim the
antenna along the wall.

![Wall bracket](../../images/wall_bracket.png)
