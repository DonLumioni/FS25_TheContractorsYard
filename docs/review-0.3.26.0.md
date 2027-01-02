# Yard 0.3.26.0: foam that sprays in jets, and signs flat on the walls

2 January 2027. Made from 0.3.25.0 (`2848d7a`) after the owner's comments on the foam and the signs. `develop` stays the only active branch. Checked outside the game only; not accepted, not released.

- Package: `FS25_TheContractorsYard.zip`, 209 files, 100964844 bytes, SHA-256 `5a7b81c132dd7075175b71f6341c584923bc00d20b76fc9381943e33abf92e10`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Use with Furniture 0.1.31.0. Rollback: 0.3.25.0, commit `2848d7a`.
- Compared with 0.3.25.0: `foamPuff.dds` is replaced by `foamSpray.dds`, and 9 files changed: `modDesc.xml` (version only), the foam bay's XML, model (two files) and shop picture, the two sign pictures, and the scripts `PlaceableYardWater.lua` and `YardWashShow.lua`. Everything else is identical.
- The water bay uses `PlaceableYardWater.lua` too, so its jets need a quick look as well. Its own model and XML did not change.

## Foam and rinse bay (Sluicewell Torrent 900)
- Foam: the star-shaped puffs are gone. The foam arch has the same 57 nozzles as the water arch, with the game's own pressure washer jets and mist, and white foam running down every jet. The jets end at the vehicle and outside the cab. Foam on the vehicle lies flatter.
- Signs: no posts. ENTRY and NO ENTRY are flat on the ends of the concrete walls, 30 cm across instead of 50 cm, with much less rust. The wall ends are thicker (45 cm) so that the signs fit. The NO ENTRY board over the water arch is 1.0 m wide instead of 1.12 m.
- New shop picture. Bays already in a save change by themselves.

## What to try
1. Is the foam white enough, in sun and at night? (emissiveColor of the material foamSpray, in wash26.py)
2. Does the game still run smoothly with both arches on?
3. Are the signs the right size and wear, and easy to read from the road?
4. Does the water-only bay still spray as before?

## Sources
`source/foam-spray-and-wall-signs-0.3.26.0/`: wash21.py, then wash26.py, then GIANTS' converter (the foam bay only). wash26.py also draws the foam, foam label and pump sign pictures again; the package keeps those of 0.3.24.0. Tests: test_foam26.py and test_water.py. The text models and pictures are not in this repository, so this is not a complete rebuild.
