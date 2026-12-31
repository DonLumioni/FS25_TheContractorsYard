# Review branch: Yard 0.3.16.4 (candidate for the public update)

On top of `review/yard-0.3.16.2`. Linear: CH-137. Not released, not merged.

- Test package: `FS25_TheContractorsYard.zip`, SHA-256 `b7dae3360177395bdad76587cda03c976476af93a253e12f4364ebfe6786cd0c`
- Rollback: 0.3.16.2, SHA-256 `88e5030da22883f923a9b7d9df173df458384ad847cb247c616671c441a53084`
- 0.3.16.3 (SHA-256 `5a2cc1fc17ddd446011210283d52b23b62b619dc6c36b84deb6a25cac68903d9`): the wash bay and the MWC-250 water connection get the part the build menu selects a building by. The owner could not remove them in the game. Changed: `agriculturalWashBay.i3d`, `mwc250.i3d` and the version. The models stay out of the repository; `tools/pick_wash_v0.3.16.3.py` makes the change.
- 0.3.16.4: the furnished modern satellite office has a finance desk in place of its second supplies desk, as the owner asked. Changed: `satelliteModern.xml` and the version. Made by `tools/satellite_finance_desk.py`.
- 22 items, none lost, no saved choice lost.

To test in the game before release: select and sell a wash bay and an MWC-250; buy a new furnished modern satellite office and look at its desks. Then the list in review-0.3.16.2.md.
