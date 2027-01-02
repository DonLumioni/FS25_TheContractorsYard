# The Contractors Yard 0.3.31.0 (test version, 2 January 2027)
Three fixes from Stampy's game test of 0.3.30.0 (13:08 and 13:09). Built on 0.3.30.0. Use it with The Contractors Furniture 0.1.31.0. Not tried in the game. Save first, then swap the zip.

- Modern main office: the edge of the tall entrance roof no longer comes through the ceiling of the operations office. The tall roof now stops where it meets the main roof.
- Modern main office: the leftover steel beam in reception is gone. The operations office keeps its own.
- Frosted toilet windows (both main offices and both newer satellite offices): the glass was a solid pale pane. It is now milky and see-through for about a third, with a fine grain. A soft light also comes in from each of these windows between 07:30 and 18:00 game time. Strength and hours are guesses.
- Every other file is the same as in 0.3.30.0. The staircase and lookout are NOT in this version.

Checks, all outside the game: test_headoffices.py (the same four old remarks about a chair near the boardroom door, and "converted parts differ", which is the added frosted glass), flicker.py (nothing new), pictures of the finished model, ZIP test. The glass itself can only be judged in the game.

Sources: as in 0.3.30.0. Order: headoffice.py, merge.py, GIANTS' converter, frost.py <folder>. frost.py needs the four buildings without frost first (Yard 0.3.28.0's files). main-offices/grand.py also holds the two staircase designs; they are drawn only with stair=trad or stair=spiral.

ZIP: 213 files, SHA-256 8fc47dd6ab0c1f9b777dc417b0910e3f910cd2370529903451bce25b6ed0f4f1
