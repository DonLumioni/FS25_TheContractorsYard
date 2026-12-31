# Test version: Yard 0.3.9.4 (use with Furniture 0.1.24.0 from yard-0.3.9.0-test/)
As 0.3.9.3, but the vehicle lift and the overhead crane of the two workshops and the two 2-in-1s work. Replaces 0.3.9.0 to 0.3.9.3.
- PlaceableYardLift.lua: four-post lift. The deck is a kinematic body moved by the server; one prompt for up, stop, down. Stops for people or things under it and below the crane (headroom). Height is synchronised and saved.
- PlaceableYardCrane.lua: remote control taken at the yellow box; number pad 8 2 4 6 moves (as the player looks), 9 3 hook up and down, 5 hooks up or unhooks, R puts it back. The load hangs on a JointConstructor joint at the middle of its weight. Limit 10 t modern, 6.5 t old style. Unhooks only when the load stands on something.
- Drawing: lift4() and crane4() in plans40.py; moving(name, parent, origin, draw, solids) in draw40.py makes a moving part; build40.py writes it with its kinematic bodies.
- The equipment stays up while a save loads (PlaceableYardUpgrades.lua), so that a machine on the lift does not fall.
- Build: as in the README files of yard-0.3.9.0-test, 0.3.9.1-test and 0.3.9.3-test. Tests: test40.py <building> yard furn, test_lua40/41/42/43.py. For the release: YVER=0.4.0.0 and rebuild all six.
- Nothing of this has been tried in the game.
