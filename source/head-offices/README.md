# How the main offices were made

The scripts for the modern head office and the stone farmhouse, as used for 0.2.0.0 to 0.3.6.0. They work on an unpacked copy of the version before, not from nothing. They need Python with Pillow and NumPy, Blender's `bpy`, and GIANTS' i3d converter, which isn't included here.

- `plan.py`, `plan_house.py`, `scene.py`, `house.py`: the drawings. They expect the pictures in `/tmp/ho/tex`; `prep.py` and `tex_old.py` make those.
- `shapes.py`: turns a drawing into shapes for the game.
- `farmhouse.py <Yard> <Furniture>` and `headoffice.py <Yard> <Furniture>`: build the two offices into the mod.
- `yard32.py <Yard>`: 0.3.1.0 to 0.3.2.0 (map icon, names for the light switches, one wardrobe per boot room, earlier offices out of the shop).
- `yard33.py <Yard>`: 0.3.2.0 to 0.3.3.0 (prompts keep to their own floor). Run before `farmhouse.py` and `headoffice.py`.
- `yard34.py <Yard>`: 0.3.3.0 to 0.3.4.0 (staff prompts keep to their floor). Run before `farmhouse.py`. `icon_mod.png` becomes `icon.dds`.
- `yard36.py <Yard>`: 0.3.5.0 to 0.3.6.0 (each building keeps a list of its furniture in the save).
- `conv.sh <Yard> stoneFarmhouse headOffice`: runs the converter.
- `look.py`: draws the finished model.

Checks: `test_headoffices.py <headOffice|stoneFarmhouse> <Yard> <Furniture> <name>_text.i3d furn.pkl`, `test_colour.py <Yard>`, `test_extras.py <Yard> <source folder of The Contractor>` and `../test_yard_furnished.py <Yard>`. `dump_b.py` makes `furn.pkl` from the Furniture mod's scripts. It's 50 MB, so it isn't here.
