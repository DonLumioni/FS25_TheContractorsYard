# Review branch: Yard 0.3.13.0 (newest test build)

Source for the 0.3.13.0 test package, on top of `review/yard-0.3.9.5`. Linear: CH-137, CH-90. Not accepted, not released, not merged. No in-game test is on record.

- Test package: `FS25_TheContractorsYard.zip` 0.3.13.0, SHA-256 `fa400d8837b6fd4105a82f18a8c6f2a7395ee2dc1ed6886d1e78c2c1fc789483`, 173 files, 20 items
- Older test build kept: 0.3.11.0, SHA-256 `36397b7abf92015c1936c926eff2943193d75402b740a29964fd2dad95f8bc56`. The 0.3.12.0 zip was not found; the script below makes it from 0.3.11.0.
- Needs Furniture 0.1.24.0 or later.

## What it is made of
0.3.13.0 is 0.3.9.5 plus the agricultural wash bay and the MWC-250 water connection. Compared file by file, every file of 0.3.9.5 is in it unchanged, except `modDesc.xml`, which gains the two items, their script and type, and a longer description. What [review-0.3.9.5.md](review-0.3.9.5.md) says about the other buildings still holds.

## What is here
- `source/modDesc.xml`, `source/scripts/`, `source/xml/`: the package's own files, byte for byte. `source/SHA256SUMS` lists every file of the package.
- `tools/revise_wash_v012.py` and `tools/revise_wash_v013.py`: run one after the other on the 0.3.11.0 zip, they give back 0.3.13.0 with every file identical (tried 2026-12-31).

## Still missing
- The script that drew the wash bay and water connection as they are in 0.3.11.0. The branch `feature/agricultural-wash-mwc250` has the one for the older 0.3.7.0 version only. Until it turns up, the 0.3.11.0 zip is the only source of those models.
- Models, pictures and sounds stay out of the repository, as before. Keep the zips.

## Checked outside the game
- The zip opens without errors; every settings file and script reads without errors; every model, picture and icon that is named exists.
- All 12 items of 0.3.6.0 and all 18 of 0.3.9.5 are still there, with the same file names and saved choices.

## Still to test in the game
Wash bay: placing, collision, cleaning, water use and charge, spray and sound, save and load, a clean log.txt. Then the list in review-0.3.9.5.md.
