# Yard 0.3.28.0: no foam inside a cab

2 January 2027. Made from 0.3.27.0 (`cea00f2`). The owner saw that build in the game and liked the foam, but it was also on the pedals, door handles and steering stick of the 8530. `develop` stays the only active branch. Checked outside the game only; not accepted, not released.

- Package: `FS25_TheContractorsYard.zip`, 209 files, 99942284 bytes, SHA-256 `f9d73205097d5cfacb2751a5b7bcbc654df15f57a495495225e68bb0fc09b200`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Use with Furniture 0.1.31.0. Rollback: 0.3.27.0, commit `cea00f2`.
- Compared with 0.3.27.0, two files changed: `modDesc.xml` (version only) and `scripts/YardWashShow.lua`. Everything else is identical.

## Foam now skips a part when
- the vehicle marks it as never wet (`wetnessIgnoreNode`; the 8RX has this, the 8530 does not), or
- its name, or the name of a group round it, says pedal, steering wheel or column, joystick, armrest or dashboard, or its own name says interior, indoor or seat, or
- it is small and sits close round the driver's eyes (`YardFoam.INSIDE`).

Bigger parts round the cab, such as a door with its handle, are clean while the player looks out from the driver's seat, and foamed from outside (`YardFoam.NEAR`).

## What to try
1. From the driver's seat of the 8530 under the foam: are the pedals, door handles and steering stick clean?
2. From outside: does the bodywork still get its coating, the doors included?
3. The same with one or two other vehicles.

## Sources
`source/foam-out-of-cabs-0.3.28.0/`. The models are those of 0.3.27.0 (wash21.py, then wash27.py, then GIANTS' converter). Tests: test_foam28.py and test_water.py. The text models and pictures are not in this repository, so this is not a complete rebuild.
