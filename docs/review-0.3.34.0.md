# Yard 0.3.34.0: more spray, less mist in the foam

2 January 2027. Made from 0.3.33.0 (`403515f`, spiral staircase and lookout). The owner saw the soft clouds of 0.3.32.0 in the game and found that they went "too far the other way". `develop` stays the only active branch. Checked outside the game only; not accepted, not released.

- Package: `FS25_TheContractorsYard.zip`, 213 files, 104610189 bytes, SHA-256 `16a28276a71552015a08e717640da932525b39af2ea7aace6c926f06d76c6675`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Use with Furniture 0.1.31.0. Rollback: 0.3.33.0, commit `403515f`.
- Compared with 0.3.33.0, seven files changed: `modDesc.xml` (version only), the foam bay's XML and model (two files), `foamSpray.dds`, and the scripts `PlaceableYardWater.lua` and `YardWashShow.lua`. Everything else is identical.
- The water bay uses `PlaceableYardWater.lua` too, so its jets need a quick look as well. Its own model and XML did not change.

## Foam and rinse bay (Sluicewell Torrent 900)
- The soft clouds are gone. Each of the 28 nozzles now throws a widening cone of separate drops that starts at the nozzle and ends on the vehicle.
- The game's own mist is off in the foam. The water arch keeps its jets and mist.
- From the driver's seat the cones are narrower, so that none reaches into the cab.
- The coating, the floor film and the clean cab are the same.

## What to try
1. Does the foam look like spray, neither jets nor fog, from outside and from the driver's seat?
2. Does any of it show inside the cab?
3. Do the water arch and the water-only bay still spray as before?
4. Does the game still run smoothly under the foam arch?

To tune: `YardFoam.LENGTHS`, `FLIGHT`, `WIDE` and `WIDE_FROM_SEAT` in `YardWashShow.lua`, and `drops()` in wash34.py for the drops.

## Sources
`source/foam-drop-spray-0.3.34.0/`: wash21.py, then wash34.py, then GIANTS' converter (the foam bay only). wash34.py also draws the label, sign and floor film pictures again; the package keeps those of the build before. Tests: test_foam34.py and test_water.py. The text models and pictures are not in this repository, so this is not a complete rebuild.
