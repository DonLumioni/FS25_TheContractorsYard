# Yard 0.3.27.0: a fine foam mist, and a coating of foam on the paint

2 January 2027. Made from 0.3.26.0 (`3d1bb45`) after the owner saw that build in the game. `develop` stays the only active branch. Checked outside the game only; not accepted, not released.

- Package: `FS25_TheContractorsYard.zip`, 209 files, 99941206 bytes, SHA-256 `8be2a669508b6c1d8fe3c343401ab55dd9907efff3e3372094d696eef13ecc21`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Use with Furniture 0.1.31.0. Rollback: 0.3.26.0, commit `3d1bb45`.
- Compared with 0.3.26.0: `foam.dds` is replaced by `foamFilm.dds`, and 7 files changed: `modDesc.xml` (version only), the foam bay's XML and model (two files), `foamSpray.dds`, and the scripts `PlaceableYardWater.lua` and `YardWashShow.lua`. Everything else is identical.
- The water bay uses `PlaceableYardWater.lua` too, so its jets need a quick look as well. Its own model and XML did not change.

## Foam and rinse bay (Sluicewell Torrent 900)
- Spray: a fine mist. 28 nozzles instead of 57, no hard water jets in the foam, 7 clouds of the game's mist instead of 19, and fine drops instead of thick streams.
- Coating: the white clouds on the vehicle are gone. The script raises the snow part of the game's own paint shader on the parts that the game lists for dirt. Full after about 7 seconds under the foam, off after about 4.5 seconds under the water, and gone by itself after about 4 minutes. Each player's own game does this; nothing is saved or sent.
- Floor: a thin, broken film of foam instead of clouds.
- Not covered: tyres, and probably windows, which use other shaders.

## What to try
1. How white does the paint get? (`YardFoam.FULL` in `YardWashShow.lua`)
2. Does the inside of the cab stay its own colour?
3. Is the paint clean again after the rinse?
4. Does the water-only bay still spray as before?

## Sources
`source/foam-mist-and-coating-0.3.27.0/`: wash21.py, then wash27.py, then GIANTS' converter (the foam bay only). Tests: test_foam27.py and test_water.py. The text models and pictures are not in this repository, so this is not a complete rebuild.
