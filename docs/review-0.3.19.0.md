# Yard 0.3.19.0 — authoritative development baseline

1 January 2027. **The sole active development branch is `develop`.** Review and feature branches for 0.3.15.0, 0.3.17.1 and 0.3.18.0 are historical references only. Lucy and Ludwig must coordinate sequential changes from this branch; no parallel package baselines. Main remains the historical release line until owner acceptance.

- Input: Yard 0.3.18.0, SHA-256 `2f96cdeea2dce4f0624c880798ef7282da10e3632429711f5db861c2dac62d40`, review commit `09923f2e4f308171c662227e02487c9dc0c24136`.
- Candidate: Yard 0.3.19.0, SHA-256 `3f086f3ddf1ecbc525ee447f4870a4dcd2f699bae8ef2110324fe2aee387673e`, 193 package files. The precise test ZIP is retained locally; `source/SHA256SUMS` records every entry. No public ZIP or release created.
- A single wash bay with integrated pump; no separate water connection or tank. Combined store price 27,500 and daily upkeep 15 (sum of former components). Existing 2.5/1000 L water charge retained during active washing when supported by the game's money API. Existing standalone MWC-250 hidden from new purchases, retained for existing saves.
- Latest native pressure washer, 57 nozzles and model geometry retained; restored explicit physical/pick collider flags from the earlier line. No changes to model mesh/shape binary assets.
- Build patch: `tools/reconcile-yard-0.3.19.0.ps1 -InputZip <verified 0.3.18.0 ZIP> -OutputZip <new candidate path>`. Entry contents are reproducible against the exact input; ZIP metadata may differ. GitHub snapshot does not include large/generated assets or missing latest builders.
- Changed package entries: `i3d/agriculturalWashBay.i3d`, `i3d/mwc250.i3d`, `modDesc.xml`, `scripts/PlaceableYardWater.lua`, `xml/agriculturalWashBay.xml`, `xml/mwc250.xml`.

## Static checks
- PASS — All archive files decompressed and SHA-256 computed
- PASS — Exactly six intended changed files, all other bytes preserved
- PASS — 23 manifest store entries retained
- PASS — All XML and I3D documents parsed
- PASS — 57 native washer nozzle records unchanged
- PASS — Integrated one-price pump and hidden but sellable legacy MWC-250 verified
- PASS — Restored 21 physical and 21 pick collision flags
- PASS — Native particle render/lifecycle section byte-for-byte unchanged
- PASS — Direct water path and legacy fallback present; meter synchronization retained

## Owner acceptance still required
- New placement, automatic washing, water usage/cost and clean log.
- Walk/drive collision and select/sell both wash bay and existing mains connection; check new build menu has one wash bay purchase.
- Legacy saved placeables, save/reload, other Yard features and furniture integration.
- Visual review of pipework, walls, pump connection and jets.
- Lua runtime and game APIs have not been executed; static checks are not in-game qualification.
