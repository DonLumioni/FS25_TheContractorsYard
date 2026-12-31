# Review branch: Yard 0.3.9.5 (test build)

Source for the 0.3.9.5 test package, laid over `main` (0.3.6.0). Linear: CH-137. Not accepted, not released, not tried in the game yet.

This is NOT the newest package. 0.3.13.0 is, and its full source is still missing here. 0.3.9.5 is the last build whose complete source was at hand: 18 items, where 0.3.13.0 is recorded with 20 (the wash bay and MWC-250 come on top). Whether 0.3.13.0 was built on 0.3.9.5 has to be checked against its zip.

- Test package: `FS25_TheContractorsYard.zip` 0.3.9.5, SHA-256 `db1638dfab89ece3b4817e2304a51eb89dcba52f74ebf58bd4dddcb174a925e3`
- Needs Furniture 0.1.24.0 or later; 0.1.26.0 is the newest.

## What is here
- `source/modDesc.xml`, `source/scripts/`, `source/xml/`: the package's own files, byte for byte. `source/SHA256SUMS` lists all 144 files of the package.
- `source/workshops/`: the scripts that draw, build and test the six new buildings, with a note for each test version. Copy `source/scripts/*.lua` and the Furniture mod's `PlaceableOfficeShelf.lua` next to them first; they use fixed folders under /tmp, as the notes say.

Models and pictures stay out of the repository, as before, so a package cannot be built from this branch alone.

## New since 0.3.6.0
Workshop, supplies warehouse and 2-in-1, each modern and old style; ADS upgrades that appear when bought; working lift and crane; inspection pit; delivery of new machines; selling at the workshop.

## Checked outside the game
- The zip opens without errors; every settings file and script reads without errors; every model, picture and icon that is named exists.
- All 12 items of 0.3.6.0 are still there, with the same file names and saved choices.
- Script tests 40 (shelf, delivery, selling), 42 (ADS equipment) and 43 (lift and crane) pass. Test 41 (standing spot) was not run again: it needs the source of The Contractor.

## Still to test in the game
Everything above, first the lift, crane and pit, then save and load.
