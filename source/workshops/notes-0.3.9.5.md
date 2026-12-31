# Test version: Yard 0.3.9.5 (use with Furniture 0.1.24.0 from yard-0.3.9.0-test/)
As 0.3.9.4 (working lift and crane, see its README.md), plus what Stampy agreed to on 2026-12-29 20:02. Replaces 0.3.9.0 to 0.3.9.4.
- Floating icons (the game's wrench marker) at the lift's and the crane's prompt, only for the owner's farm and only once ADS has them installed.
- Until an ADS add-on is installed its room is marked: solid orange barriers for those by a wall, an orange outline on the floor for lift, spray booth and parts store (machines drive over it). They stay while ADS installs it, with the crate inside. Nothing marks the crane's room: it is overhead.
- plans40.py: barrier(), fenced(walls), painted(), given as the last argument of upgrade(). build40.py writes upXSpace, upXSpaceCollision, liftIcon, craneIcon. PlaceableYardUpgrades.lua shows and hides them.
- Tests: test40.py <building> yard furn, and again with SPACE=1 (nothing bought yet); test_lua40/41/42/43.py. For the release: YVER=0.4.0.0 and rebuild all six.
- Nothing of this has been tried in the game.
