# Bending jig

[Українська](../uk/bending-jig.md) · [Back to README](../../README.md)

One printed part, `stl/moxon_bend_jig.stl`, forms both the reflector and the two halves of the driven element
from Ø1.78 mm copper wire.

![Bending jig](../../images/bend_jig.png)

## How it works

- **Form.** A bar 246.3 mm wide, which is dimension A minus the wire diameter, with corners rounded to a
  2.1 mm radius. Wire bent around the corners ends up with exactly A = 248.1 mm between the tail axes and
  the same 3 mm bend radius on the wire axis that the frame assumes.
- **Front side, reflector.** The wire lies in a channel between the form and a fence.
- **Rear side, driven element halves.** A 4 mm wide stop in the middle of the channel stands for the feed gap.
- **Length marks.** Grooves in the base at both ends show the tail lengths: the one further from the front
  side is the reflector (47.8 mm), the nearer one is the driven element (32.2 mm).
- **Two holes** for 4 mm countersunk screws to fix the jig to a bench or a board.

![Jig end with the length marks](../../images/bend_jig_end.png)

## Using it

1. **Reflector.** Cut about 355 mm of wire. Lay it in the front channel with equal overhang on both sides and
   bend each end around its corner, pressing it against the side face.
2. **Driven element half.** Cut about 165 mm. Butt one end against the stop in the rear channel and bend the
   free end around the corner. Bend the second half on the other side of the stop: it comes out mirrored.
3. Cut the tails 2–3 mm beyond the marks. Final trimming is done in the frame with the gap gauge.

## Printing

- Size 262 × 64 × 10 mm. The STL is already rotated 45° and occupies 231 × 231 mm.
- It is a tool, so any material works. PLA or PETG are easier than ABS because they do not warp.
- 4 perimeters, 30–40 % infill, no supports.

## Notes

- Copper springs back by a degree or two. Correct by hand; the frame channels hold the shape anyway.
- After bending the first reflector, measure the distance between the tail axes: it should be 248.1 mm.
- The jig is specific to the wire diameter. For a Ø2.0 mm rod generate another one:
  `python3 moxon_bend_jig.py 433.65 2.0`.
