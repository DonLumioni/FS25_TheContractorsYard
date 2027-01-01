# Yard 0.3.20.0: the joined development version

1 January 2027. The owner chose this version today as the one that Lucy and Ludwig both build on. `develop` stays the only active branch.

- Package: `FS25_TheContractorsYard.zip`, 193 files, SHA-256 `8eba76840ccfd39f72f0143ea3cda1d780d38b1e58364585a09aef6d5e0ab74d`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Two different 0.3.19.0 versions were made from 0.3.18.0 the same afternoon. This is Lucy's (SHA-256 `4129591a1d176f0d723148d0644ce4dc7fa2366c164b223e7c763a6abe791bce`) with only the version number raised. It replaces Ludwig's (`3f086f3ddf1ecbc525ee447f4870a4dcd2f699bae8ef2110324fe2aee387673e`, commit `f6898e4`).
- Use with Furniture 0.1.31.0.

## Changed since 0.3.18.0
- Wash bay: one shop item with its own pump (`ownPump="true"`), 27,500 and 15 a day (suggestion). Water is included and not charged (owner's choice).
- Wash bay model: concrete walls 0.92 m high, flanged pipes joining pump, cabinet and wash frame, 108 floating bolts removed.
- MWC-250 out of the shop, kept in the mod for saves.
- Glass inner doors in both main offices and both satellite offices, not on toilets or outside doors. The hidden 10 x 6 m stone satellite is unchanged.

## Changed compared with Ludwig's 0.3.19.0
- `ownPump` replaces `selfSupply`; there is no charge per litre.
- The models come from GIANTS' i3dConverter. The owner confirmed in the game that the converted wash bay and MWC-250 of 0.3.18.0 are solid and can be sold.
- `tools/reconcile-yard-0.3.19.0.ps1` belongs to the earlier version and doesn't make this one.

## Sources
`source/wash-bay-and-glass-doors-0.3.20.0/`: wash.py then wash19.py for the wash bay, main-offices/ for the two main offices, build40.py and sat.sh for the satellites, build20.py for the version number. They need text models, pictures and a drawing kit that are not in this repository, so this is not a complete rebuild.

## Checked outside the game
- The ZIP opens without faults, every XML file can be read, and only modDesc.xml differs from Lucy's 0.3.19.0.
- On that 0.3.19.0: the wash bay script with its own pump and with older saves, selling with all furniture, automatic lights, and walking routes through the offices.
- test_colour.py doesn't start, the same as with 0.3.18.0. The colour script is unchanged.

## Still to test in the game
- New wash bay: placing, walls solid, washing, selling, and one already in a save.
- Glass doors open and close, in all four offices.
- Save and reload, and a clean log.
