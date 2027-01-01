# The Contractors Yard (FS25)

> **Development status — 1 January 2027:** installed test package **0.3.19.0** (193 files; SHA-256 `3f086f3ddf1ecbc525ee447f4870a4dcd2f699bae8ef2110324fe2aee387673e`). [Authoritative branch `develop`](https://github.com/DonLumioni/FS25_TheContractorsYard/tree/develop), commit `f6898e487305`. All new Yard work must start here; earlier review/feature branches are historical rollback references. Static checks passed; game acceptance pending. Default-branch sources and release history below are historical, not the current development build.

> [Collection development register](docs/development-baseline-2027-01-01.md) — current review versions and source status.

Buildings for a contracting business in Farming Simulator 25 (PC), with your own company name at the entrance. Publisher: DonLumioni.

**Version 0.3.6.0, in development.** Two main offices and a chill-out building.

![Modern head office](docs/21_modern_head_office.jpg)

## Install

Download `FS25_TheContractorsYard.zip` from the [releases page](https://github.com/DonLumioni/FS25_TheContractorsYard/releases) and copy it into your FS25 `mods` folder. Don't unzip it, and don't rename it: saves find the buildings by that name. The buildings are in the build menu under Buildings, on the tab **The Contractors Yard**.

**You also need [The Contractors Furniture](https://github.com/DonLumioni/FS25_TheContractorsFurniture/releases), 0.1.22.0 or later.** Put it in the same folder and switch on both mods. The Furniture mod works without the Yard.

## The buildings

### Modern head office, 24 x 12 m
Reception, operations office with a supplies desk, a finance desk and a seating area, boardroom, manager's office, staff canteen, boot room and two toilets, all on one floor behind a covered entrance.
- €196,500 furnished, €175,000 empty
- Cladding: green, anthracite or galvanised grey
- Base of the walls: red brick, buff brick or natural stone
- Timber at the entrance: larch or black

### Stone farmhouse office, 18.6 x 8 m
An old two-storey farmhouse with an arched extension: main office with a fireplace and a finance desk, manager's office, kitchen, boot room and toilet, and a games room up the stairs.
- €125,000 furnished, €110,000 empty

### Chill-out building, 11 x 8 m
One room for the breaks, with space for a pool table and sofas, and a pipe through the roof for a log burner.
- €75,500 furnished, €70,000 empty
- Seven outside walls: red or buff brick, larch, black timber, white or cream render, natural stone

## What they do
- **Furnished or empty.** Buildings come furnished unless you choose Empty under customise. The pieces are yours to move or sell.
- **Doors that open**, and light switches in the rooms. The prompt says which light it is. The outside lamps come on in the evening.
- **Your logo and company name** at the entrance, from The Contractor by Ozz. Without that mod you get a generic badge and your farm's name.
- **A place to change clothes** at the lockers in the boot rooms of both offices, and seats for your staff with The Contractor.
- **On the map**, each building has its own green icon.

## Works with
- [The Contractors Furniture](https://github.com/DonLumioni/FS25_TheContractorsFurniture), 0.1.22.0 or later: **required**.
- [The Contractor Wardrobe](https://github.com/DonLumioni/FS25_TheContractorsWardrobe): optional workwear.
- The Contractor by Ozz: optional.

## If you used the offices in The Contractor Office
Offices, chill-out areas and boot rooms you already placed belong to that mod, now The Contractors Furniture. They stay as long as you keep it switched on, and they don't turn into Yard buildings. The chill-out building is back here as a new building to buy. The other nine aren't on sale for now, so don't sell one you want to keep. Back up your save before you update.

## Good to know
- The buildings level the ground under them, so choose the spot first.
- Selling a furnished building also takes the furniture you haven't moved.
- More buildings will follow, one set at a time.
- Multiplayer hasn't been tested yet.

![Stone farmhouse office](docs/23_stone_farmhouse.jpg)

![Chill-out building](docs/14_chill_out_building.jpg)

![Operations office in the modern head office](docs/22_modern_head_office_inside.jpg)

![Seating area in the operations office](docs/26_modern_head_office_seating.jpg)

![Main office in the farmhouse](docs/25_farmhouse_main_office.jpg)

![Games room in the farmhouse](docs/24_farmhouse_games_room.jpg)

The pictures are computer renders of the mod's models, not in-game screenshots. The furniture in them comes from The Contractors Furniture.

## Source

`source/` has the mod's scripts and XML files. `source/head-offices/` has the scripts that build the two main offices, and the checks. `designs.py`, `yard.py` and `test_split.py` made and checked 0.1.0.0, the version with the ten earlier buildings. Those are still in the mod for saves that have one, but only the chill-out building is in the shop. The converted models are only in the release zip.

## Assets and licensing

The models are generated by our own scripts. No third-party mod assets are included. The Contractor is a mod by Ozz; this mod does not modify or include it.

## Version history

The first release was 0.3.5.0, on 29 December 2026. Versions before that were for testing only.

- 0.3.6.0: a building remembers in the save which furniture it came with, so selling it after an update leaves none behind.
- 0.3.5.0: modern head office: the operations office has a supplies desk, a finance desk and a seating area in place of four desks.
- 0.3.4.0: farmhouse: two desks in the main office, one of them the finance desk, with more room to walk; the TV in the games room is on the right-hand wall and farm photos hang opposite; staff prompts from The Contractor stay on their own floor. New mod icon.
- 0.3.3.0: farmhouse: the TV in the games room is on the back wall, prompts from one floor no longer reach the other, and only the lockers in the boot room open the wardrobe.
- 0.3.2.0: green map icon for the buildings, light prompts name the room, doors can be opened from a little further away, one wardrobe per boot room. Of the ten earlier buildings, only the chill-out building stays in the shop.
- 0.3.1.0: modern head office: two larger toilets in place of three small rooms. The prompt for each door is at that door. More space around the coffee tables.
- 0.3.0.0: added the modern head office, with a choice of colours.
- 0.2.0.0: added the stone farmhouse office.
- 0.1.0.0: the ten buildings that were in The Contractor Office. Needs The Contractors Furniture.
