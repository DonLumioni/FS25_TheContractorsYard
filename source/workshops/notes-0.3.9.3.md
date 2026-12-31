# Test version: Yard 0.3.9.3 (use with Furniture 0.1.24.0 from yard-0.3.9.0-test/)
All six buildings of 0.4.0.0, with the equipment of ADS's own workshop and an inspection pit. Replaces 0.3.9.0 to 0.3.9.2.
- PlaceableYardUpgrades.lua: once a second reads FS25_AdvancedDamageSystem.ADS_OwnWorkshop (getRecord, hasEquipment, plan) for the owner's farm and shows or hides each piece (crates while ADS installs it). Plans draw a piece with upgrade("upLift", draw, crates). Without ADS all of it shows.
- Inspection pit (modern workshop, modern 2-in-1): PIT = (middle x, back, front, half width). The floor is drawn round it, the ground is lowered 2 m under it by the building's own level areas and filled again on sale. pitCover carries machines only (collision mask 0x30000), people walk through.
- Build: as in yard-0.3.9.0-test/README.md and yard-0.3.9.1-test/README.md. Tests: test40.py <building> yard furn, test_lua40/41/42.py. For the release: YVER=0.4.0.0 and rebuild all six.
