# Yard 0.3.23.0: foam and rinse bay, cabinet signs, gauge

2 January 2027. Made from 0.3.22.0 (`2e02603`, CH-145) at the owner's request. `develop` stays the only active branch. Checked outside the game only; not accepted, not released.

- Package: `FS25_TheContractorsYard.zip`, 207 files, 100479618 bytes, SHA-256 `493989c0f09d8345805bdecb83bd8379f10a74f22236f2d1e57e67f1b536fa38`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Use with Furniture 0.1.31.0. Rollback: 0.3.22.0, commit `2e02603`. Sell a foam and rinse bay before going back, because 0.3.22.0 does not have it.
- Compared with 0.3.22.0: 11 files new, 5 changed (`modDesc.xml`, and the wash bay's XML, model and water script), none removed. All other files are identical, including the chill-out building and the old-style satellite office, which the owner has locked.

## Both wash bays
- Round signs in the style of the mod icon, turned to the player: OPEN on the pump cabinet from 14 m, then CLOSE and TURN ON or TURN OFF inside from 7 m. The sign the key works for now is full size, the other one small. They hide while something moves and when you sit in a vehicle.
- Gauge: 0 bar with the valve shut, climbs to 8 bar as the wheel turns (2.8 s), 7.2 bar with a small flutter while spraying, back to 0 when shut.

## Sluicewell Torrent 600 wash bay (water, as it was)
Same size, place and price. Bays already in a save get the signs and the gauge by themselves.

## Sluicewell Torrent 900 foam and rinse bay (new)
20 m long instead of 12 m. 46,500 to buy and 25 a day (suggestion). Enter under the FOAM sign, on the side the cabinet doors face.
- Foam arch: foam flies, sticks to the vehicle where it lands and gathers on the floor. It takes no dirt off. About 3 s gives a full coat.
- Water arch: rinses the foam off. After foam it cleans in about 6 s, without foam in about 17 s. The foam is free and never runs out.
- The foam on a vehicle is not saved, and goes by itself after 4 minutes.

## What to try
1. Cabinet signs near and far, and the gauge while you turn the water on and off.
2. Place the long bay. Drive in, stop under each arch, look from outside and from the cab.
3. Does the foam sit on the bodywork, or float? It lands on the game's collision shape, which is simpler than the paintwork on some machines.
4. Frame rate with several machines covered in foam.

## Sources
`source/foam-bay-and-cabinet-signs-0.3.23.0/`: wash21.py makes the water bay's text model, wash23.py makes both bays from that, and GIANTS' converter turns them into the finished models. Scripts: `YardWashShow.lua` (signs, gauge, foam) and `PlaceableYardWater.lua`. Tests: test_water.py and test_foam.py. The text models and pictures are not in this repository, so this is not a complete rebuild.
