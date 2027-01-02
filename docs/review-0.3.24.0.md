# Yard 0.3.24.0: entry signs and more space in the foam and rinse bay

2 January 2027. Made from 0.3.23.0 (`db8609c`) after the owner tried its foam and rinse bay in the game. `develop` stays the only active branch. Checked outside the game only; not accepted, not released.

- Package: `FS25_TheContractorsYard.zip`, 209 files, 100760596 bytes, SHA-256 `af64fdd398c013a11990a72605d295115b5b0eb6c36887df12be4bbe9f564586`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Use with Furniture 0.1.31.0. Rollback: 0.3.23.0, commit `db8609c`.
- Compared with 0.3.23.0: 2 pictures new, 9 files changed (`modDesc.xml`, where only the version differs, and the foam bay's XML, model, shop picture and wash pictures), none removed. The scripts and all other buildings are identical. `pumpSigns.dds`, which both bays use, was written again.

## Foam and rinse bay (Sluicewell Torrent 900)
- The foam arch stands 2.8 m closer to the front, with its drum and pipe. The open floor between the arches is now 7.2 m (it was 4.4 m). The bay is still 20 m long, so bays already in a save change by themselves.
- Front: a blue round ENTRY sign with an arrow on the end of both walls.
- Rear: a red round NO ENTRY sign on the end of both walls, and a red NO ENTRY board over the water arch.
- The sign posts stand on the walls and are solid. The way through is as wide as before. The signs only show the way; nothing stops a vehicle from driving in at the rear.

## What to try
1. Look at both ends from the road.
2. Drive in from the front with a long tractor. Is its front out of the foam before the water starts?

## Sources
`source/foam-bay-entry-signs-0.3.24.0/`: wash21.py, then wash24.py, then GIANTS' converter. Only the foam bay's model was taken from this build; the water bay keeps the model of 0.3.23.0. Tests: test_water.py and test_foam24.py. The text models and pictures are not in this repository, so this is not a complete rebuild.
