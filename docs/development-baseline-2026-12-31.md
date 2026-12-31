# Contractors Collection — development baseline register (2026-12-31)

This is a reconciliation of the latest known development packages and repository baselines, not a release declaration. Package CRC and manifest inspection do not establish in-game acceptance.

## Yard

Previous test package **0.3.11.0** (30 December 2026); archive checked, 20 store entries (18 retained, wash bay and MWC-250 added). v0.3.10.0 was the earlier integrated development build. v0.3.11.0 adds improved geometry/textures, eight spray phases and pump/water audio. Default branch remains 0.3.6.0; draft PR #1 is the historical 0.3.7.0 branch, not the latest package. Source reconciliation and live FS25 qualification remain open. Do not merge or release based on the ZIP alone.

## Furniture

Latest recorded test build **0.1.26.0** (per Linear project; actual test ZIP was not available in the accessible saved files). Default branch/released version **0.1.22.0**. Preserve rename migration and hidden legacy assets; obtain the authoritative 0.1.26.0 source/build from the developer, reconcile and qualify before release.

## Wardrobe

Latest recorded build **0.1.4.3**, released 27 December 2026; subsequent repository commits are documentation links. No newer build located; preserve save-compatible clothing IDs and confirm package name before any rename.

## Fleet

Latest GitHub source build **0.0.3.0**, spray-booth fleet painting. No newer test ZIP located. Confirm package and in-game acceptance before any new release.

## Workshop

Latest saved test package **0.6.0.0** (17 December 2026; modDesc and CRC verified), whereas main modDesc is **0.2.0.0**. Reconcile source and the five packaged files on a review branch; verify ADS dependency/name changes and in-game shortcut behavior before promoting.

## Additional workstreams

- Equipment: AM60 test package 0.0.7.0 and separate Bell preview 0.0.5.2 (both verified manifests). Both share the same mod identifier; do not install together or assume the AM60 includes the later Bell improvements. Integrate changes on a review branch after obtaining authoritative source; keep third-party rights review open.
- Control Centre: prototype 0.1.1.0 (playable and development source packages verified); overlay only, single-player acceptance pending. No separate repository was located; no publication before acceptance.
- Heavy machinery test packages: 8530 HC500 0.1.0.0, 8RX HC600 0.1.0.0, 8530 HH500 0.6.0.0, 8RX HH600 0.1.0.0. Rights and any newer changes require confirmation before source publication.
- Mod Switcher: 1.1 test utility; no dedicated repository located.

## Governance

Keep the agreed package identifiers; develop in isolated test saves, retain rollback builds, archive source separately from generated ZIPs, and record exact version, commit, test evidence and release status in both trackers for every handoff. Do not present unsynced packages as source-synced or released.


## Yard — visual iteration

**31 December visual iteration: v0.3.12.0 test package** supersedes v0.3.11.0 for owner visual assessment. Original v0.3.11.0 remains rollback. Replaced disconnected spray sprites with continuous crossed translucent nozzle ribbons on all 57 tips, smooth steel normals, 2048px fine steel textures, and mipmapped water masks; 20 store entries, hierarchy, collision, water logic/audio and unrelated buildings preserved. Offline checks passed; actual engine appearance remains unverified. Patch generator is on a separate [review branch](https://github.com/DonLumioni/FS25_TheContractorsYard/tree/feature/wash-visuals-v0.3.12); full 0.3.11.0 source reconciliation remains open.


## Yard — aluminium truss and turbulent spray

**Latest test baseline — v0.3.13.0 (31 December 2026):** owner feedback on v0.3.12.0: spray was too linear/uniform, finish looked plastic; requested fabricated aluminium truss structure. Rebuilt two four-chord cross-braced portals and linked longitudinal framing, separate 3-row pressure manifolds, original aluminium diffuse/gloss material, short dense water cores, irregular broken jets and atomised mist. Updated corresponding collision shapes; kept node/shape IDs, 20 store entries, MWC-250, all other buildings and water scripts/audio unchanged. CRC, exact file diff, geometry indices/normals and DDS mipmaps/alpha checked offline. Live material compatibility, visual results, spray occlusion and placement/collision still require owner acceptance. Patch generator: [review branch](https://github.com/DonLumioni/FS25_TheContractorsYard/tree/feature/wash-truss-v0.3.13); baseline v0.3.12.0 retained as rollback; full source reconciliation remains open.
