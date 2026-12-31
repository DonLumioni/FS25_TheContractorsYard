# Review branch: Yard 0.3.16.2 (newest test build)

On top of `review/yard-0.3.16.1`. Linear: CH-137. Not accepted, not released, not merged. Not tried in the game.

- Test package: `FS25_TheContractorsYard.zip`, SHA-256 `88e5030da22883f923a9b7d9df173df458384ad847cb247c616671c441a53084`
- Rollback: 0.3.16.1, SHA-256 `b15526a64969f6fa5353e0cc72f03fb13104201eb1a8623458a6bafb0de6f8a5`
- Fixes a fault for players coming from the public 0.3.5.0. Selling a main office bought with that version would have left furniture behind: 9 pieces of the modern head office, 1 of the stone farmhouse.
- Changed files: `modDesc.xml` (version only), `PlaceableYardFurnished.lua`, `headOffice.xml` and `stoneFarmhouse.xml`. 22 items, none lost.
- Checked outside the game: `source/bug-fixes-0.3.16.2/test_sell.py` with the published 0.3.5.0 zip shows the fault in 0.3.16.1 and nothing left behind in 0.3.16.2.
- For that test use the published zip, not the `v0.3.5.0` tag: the tag's source is already 0.3.6.0.

Use with Furniture 0.1.28.2 and Control Centre 0.1.10.0. To test in the game: on a copy of a save with an office bought in 0.3.5.0, sell the office and see that everything goes. Then the list in review-0.3.16.1.md.
