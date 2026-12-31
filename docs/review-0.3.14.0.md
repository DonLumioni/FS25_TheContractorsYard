# Review branch: Yard 0.3.14.0 (newest test build)

On top of `review/yard-0.3.13.0` (0.3.13.1). Linear: CH-137, CH-81, CH-115. Not accepted, not released, not merged. It has not been tried in the game.

- Test package: `FS25_TheContractorsYard.zip` 0.3.14.0, SHA-256 `7373b4d27a246c91ab4e30281ad626a4b39986ab7cf0d6f21c681ef43b18cecb`, 72,351,078 bytes
- Rollback: 0.3.13.1, SHA-256 `78ad4fd8f09d5991d492dbc0c61ec78d70385c63259acd3440b483bfe4c0341b`
- Needs Furniture 0.1.24.0 or later.

## What changed
Adds the satellite office in two styles, `satelliteModern` (12 x 7 m) and `satelliteStone` (10 x 6 m), furnished or empty. Compared file by file, everything else is as in 0.3.13.1 except `modDesc.xml`. Prices and upkeep are suggestions, not confirmed.

## What is here
- `source/modDesc.xml`, `source/scripts/`, `source/xml/`: the package's own files. `source/SHA256SUMS` lists every file of the package.
- `source/satellite-offices/`: the scripts that drew and checked the two buildings. Models and pictures stay out of the repository.

## To test in the game
Buy, place, sell, place on a slope; doors and lights; logo; furnished and empty; staff seats and desk screens; save and reload; an older save; multiplayer; a clean log.txt. Then the lists in review-0.3.13.0.md and review-0.3.9.5.md.
