# Yard 0.3.21.0: water valve, sliding doors, satellite windows

1 January 2027. Made from 0.3.20.0 after the owner's game test. `develop` stays the only active branch.

- Package: `FS25_TheContractorsYard.zip`, 196 files, SHA-256 `3f4d9933af0e59af8bd50b9f8d64f8a7952fd1aefdda7c3266770fec19794cbc`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Use with Furniture 0.1.31.0. Rollback: 0.3.20.0, commit `fb55fc4`.

## Changed since 0.3.20.0
- Wash bay name: Sluicewell Torrent 600, with the Sluicewell P-250 booster pump (made up). The names are in the plate pictures, so `yardAward` is gone from this item.
- `PlaceableYardWater.lua`: nozzles look for vehicles (`raycastClosest`, `CollisionFlag.VEHICLE`) and their jets end there. In an inside camera the jets also end at a box round the driver (`W.CAB`) and the mist stops. Washing adds wetness.
- Pump cabinet and valve are two animated objects, `washPumpDoor` and `washWaterValve`. `yardWater#valve` names the valve; no water while it is shut. It starts shut, also in older saves.
- Modern head office: the seven doors in stud walls slide into the wall (boot room, canteen, canteen to boot room, passage, operations back door, both toilets). Same names and save ids.
- Modern satellite: the front window beside the door is two windows, so that the partition meets wall.

## Locked by the owner, unchanged
Stone satellite office (`satelliteStoneLarge`) and the chill-out building.

## Checked outside the game
- Wash bay script with stand-ins for the engine: jets end at a vehicle and outside the cab, valve on and off, older saves.
- Both offices: walking routes, door paths, furniture, prompts. Notes left over are the same kind as in 0.3.20.0 (furniture prompts near two doors, one dining chair in the satellite).
- Furnishing and automatic lights. Every changed XML file can be read and the ZIP opens without faults.

## Still to test in the game
- The valve: shut, open, cabinet closed, save and reload, multiplayer.
- Water from the driver's seat in different cabs, and from outside.
- Sliding doors, the satellite's windows, and a clean log.

## Sources
`source/sluicewell-and-sliding-doors-0.3.21.0/`: wash21.py works on the text model that wash19.py makes. The text models, pictures and drawing kit are not in this repository, so this is not a complete rebuild.
