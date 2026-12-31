# Review branch: Yard 0.3.16.1 (newest test build)

On top of `review/yard-0.3.16.0`. Linear: CH-137. Not accepted, not released, not merged. Not tried in the game.

- Test package: `FS25_TheContractorsYard.zip`, SHA-256 `b15526a64969f6fa5353e0cc72f03fb13104201eb1a8623458a6bafb0de6f8a5`
- Rollback: 0.3.16.0, SHA-256 `68ea8cdffca79d95a2e54bced4a64f4867f42c1d0e00405bc6f8550e2bb87c66`
- Fixes a player's report of missing wall pictures (yardWalls_13 and yardWalls_34). With FS25_unlimitedColorConfigurations loaded, the game adds its own paint colours to our choices, and there are no pictures for those. They are no longer offered, and an unknown choice falls back to the building's normal one.
- Changed files: `modDesc.xml` (version only) and `PlaceableYardColour.lua`.
- `source/bug-fixes-0.3.16.1/tfix.py` is the builder's check, `fix.py` made the changes.

Use with Furniture 0.1.28.2 and Control Centre 0.1.9.0. To test in the game: with that colour mod on, the chill-out building's outside walls offer seven choices only; an existing save keeps its colours; no missing-picture lines in log.txt. Then the list in review-0.3.16.0.md.
