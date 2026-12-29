# Variants

Generated from the same scripts, not built by the author.
Згенеровано тими самими скриптами, автором не збиралися.

| Folder | What differs | Command |
|---|---|---|
| `ring-ft50a/` | frame with a 19.5 mm seat for an FT-50A ring (12.7 × 7.92 × 6.35 mm); all other parts are taken from `stl/` | `python3 moxon_cad.py 433.65 1.78` |
| `rod-2.0mm/` | all wire-dependent parts for a Ø2.0 mm brass rod, with the FT-50A ring seat; mast clamp and wall bracket are taken from `stl/` | `python3 moxon_cad.py 433.65 2.0` |

For the Ø2.0 mm rod the gap gauge tooth is 12.5 mm and the bending jig must be regenerated:
`python3 moxon_bend_jig.py 433.65 2.0`.
