# Review branch: Yard 0.3.17.1 (newest test build)

On top of `review/yard-0.3.16.4`. Linear: CH-137. Not accepted, not released, not merged. Not part of the public update.

- Test package: `FS25_TheContractorsYard.zip`, SHA-256 `cab8a75d8885bda041ca1111f669b0c341b26ab356ef7d3a96f577989a4fbe5d`
- 0.3.17.0, the same without the finance desk: SHA-256 `4bf7d14a6d1a81ad95291d2a78c60fbe42fd98f9c5ecd1d005141ddf4add260e`
- Rollback: 0.3.16.4, SHA-256 `b7dae3360177395bdad76587cda03c976476af93a253e12f4364ebfe6786cd0c`
- The wash bay sprays with the water of the game's own pressure washer, loaded from the game while playing. No game file is in the mod. If the washer is not as expected, log.txt says so and the old pictures are used.
- Compared with 0.3.16.4: only `modDesc.xml` (version), `PlaceableYardWater.lua` and `agriculturalWashBay.xml` changed.
- `source/wash-water/`: `water.py` made the change, `test_water.py` is the builder's check.

To test in the game: the look and direction of the water, starting and stopping, frame rate with the wash bay running, and the line about 57 jets and 19 mists in log.txt.
