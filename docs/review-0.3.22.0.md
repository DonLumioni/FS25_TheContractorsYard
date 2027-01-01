# Yard 0.3.22.0 — outdoor water facility warning cleanup

1 January 2027. Ludwig, owner-authorised CH-145; built from Lucy's 0.3.21.0 at `f2da127`. No public release.

## Package
- `FS25_TheContractorsYard.zip` — 196 files; 85813556 bytes.
- Parent ZIP SHA-256 `3f4d9933af0e59af8bd50b9f8d64f8a7952fd1aefdda7c3266770fec19794cbc`.
- Candidate ZIP SHA-256 `e0804d8b1a276a8ccee424adbce8b5915d9eaa6025f8f1d99141158d0b935dff`.
- `source/SHA256SUMS` records every packaged file. The ZIP remains in the owner's project files.
- Use Furniture 0.1.31.0; rollback to the verified parent ZIP (keep its original mod filename when installing).

## Changes
- `xml/agriculturalWashBay.xml` and `xml/mwc250.xml`: declare an empty indoorAreas element, intentionally defining no indoor mask because these facilities stand outdoors. No geometry, scripts, collision, water behaviour or i3d mapping changes.
- `modDesc.xml`: version 0.3.22.0 only.
- Existing store items and save identifiers unchanged. The MWC-250 remains hidden from the shop but usable by existing saves. The chill-out building and old-style satellite office remain locked and byte-identical.

Rationale: GIANTS FS25 LuaDoc PlaceableIndoorAreas:onLoad iterates child areas and warns when the parent property is missing. An empty parent is the minimal candidate; actual engine warning suppression still requires a game log. See https://gdn.giants-software.com/documentation_scripting_fs25.php?category=78&class=742&version=script .

## Static verification
- All 196 parent package entries exactly matched the previous GitHub SHA256SUMS.
- All 196 output entries preserved in order; 193 byte-identical. Only the three expected XML entries changed.
- All 24 XML files parse; ZIP CRC, store item/specialisation references and both water facility model/image references pass.
- No runtime tests performed in FS25.

## Owner acceptance
Use a backup or test save and Furniture 0.1.31.0. Confirm place/load/save/reload/sell, collision, pump cabinet and valve initially shut plus the water jets with a vehicle present. Verify the hidden MWC-250 remains loadable/sellable in an existing save. Check the log for absence of the two indoor-area warnings and no new warnings or errors. Offices and other existing buildings should behave as in 0.3.21.0. Public release remains owner-only.
