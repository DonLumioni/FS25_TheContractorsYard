# The Contractors Yard 0.3.33.0 (test version, 2 January 2027)
The spiral staircase and lookout in the modern main office, chosen by Stampy on the mock-ups at 13:30. Built on 0.3.32.0 (soft foam spray), so that and the fixes of 0.3.31.0 are in it. Use it with The Contractors Furniture 0.1.31.0. Not tried in the game. Save first, then swap the zip.

- A black steel spiral with oak steps in reception, on the canteen side. It is 2.3 m across, wider than on the mock-up (1.9 m), so that the player fits and the climb is gentler.
- A floor upstairs, 3.22 m up, from the glass to 4.7 m from the middle of the building, with a glass rail. Floor, rails, steps and pole are solid; the steps are walked as a slope.
- The sofa and coffee table of reception stand upstairs, facing the yard, with two plants. New offices come like that.
- An office in a saved game: its sofa and table move upstairs by themselves a few seconds after loading, if they still stand where they came. Anything else a player put where the stairs are has to be moved by hand. The two extra plants only come with a new office.
- The two hanging lamps moved clear of the stairs; three small lamps under the new floor. Flat side walls up to the timber roof. Price unchanged.
- Changed files: headOffice (model, settings) and PlaceableYardFurnished.lua. Everything else is the same as in 0.3.32.0.

Checks, all outside the game: test_headoffices.py (the four old remarks about a chair near the boardroom door, and "converted parts differ", which is the added frosted glass), walk_full_width.py (a player of the game's real width gets up to the lookout and cannot step off the stairs), test_lookout_move.py and test_yard_furnished.py (moving, saving, selling), flicker.py, ZIP test.

Sources: headoffice.py, merge.py, GIANTS' converter, lookout_settings.py <folder> (once, on a 0.3.32.0 or older settings file), frost.py <folder> headOffice. grand.py holds the stairs.

ZIP: 213 files, SHA-256 f4b9ca7dfe1cc6bc2ac404c3182abce606826279c46715ece9aa69bb80b065f3
