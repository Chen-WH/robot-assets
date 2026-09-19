# Reorientation Cylinder

Assets for the 60 mm diameter by 100 mm tall cylinder (118.65 g, measured
2026-09-19) used by the DexHand in-hand experiments. Until 2026-09-19 these files
described a nominal 60 x 80 mm design.

- `mjcf/reorientation_cylinder.xml`: free-body MuJoCo cylinder with frame sensors;
- `apriltag/physical_cylinder_tag_layout.yaml`: planned top/bottom tag attachment;
- `apriltag/generate_cylinder_apriltags.py`: reproducible tag36h11 print assets.

Diameter, height and mass are the physical specimen's. Friction, printed tag size
and tag-to-cylinder transforms are still design values until measured.
