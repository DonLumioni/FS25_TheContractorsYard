# Contractors Collection — development baseline register (2026-12-31)

This is a reconciliation of the latest known development packages and repository baselines, not a release declaration. Package CRC and manifest inspection do not establish in-game acceptance.

## Yard

Latest owner-review test package **0.3.15.0** (31 December 2026); 20 store entries retained, wash bay and MWC-250 included. v0.3.11.0 and v0.3.12.0 are retained rollback/iteration baselines. v0.3.13.0 adds fabricated aluminium truss framing and irregular broken jets/atomised mist. Default branch remains 0.3.6.0; draft PR #1 is the historical 0.3.7.0 branch, not the latest package. Full source reconciliation and live FS25 qualification remain open. Do not merge or release based on the ZIP alone.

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
- Control Centre: latest owner-review build **0.1.2.0** (local source commit `9acf15a`); compact black overlay, single-player only. In-game acceptance remains pending; no dedicated repository located. No public publication before acceptance.
- Heavy machinery test packages: 8530 HC500 0.1.0.0, 8RX HC600 0.1.0.0, 8530 HH500 0.6.0.0, 8RX HH600 0.1.0.0. Rights and any newer changes require confirmation before source publication.
- Mod Switcher: 1.1 test utility; no dedicated repository located.

## Current handover position — 31 December 2026, 11:45 UK

The following is the authoritative handover snapshot. It distinguishes the newest package available for owner testing from the source currently represented by GitHub `main`; these are not necessarily the same thing.

| Workstream | Latest known package | GitHub/source position | Handover state |
|---|---:|---|---|
| Yard / wash bay | **0.3.15.0** | `main` modDesc 0.3.6.0; PR #1 is historical 0.3.7.0; visual patch generators on review branches | Owner visual test pending; full source reconciliation open |
| Furniture | **0.1.26.0** | `main` 0.1.22.0 | Lucy's authoritative 0.1.26.0 source/package still required; migration and hidden assets must be preserved |
| Wardrobe | **0.1.4.3** | Repository documentation; no newer package found | Current release; no change required |
| Fleet | **0.0.3.0** | `FS25_TheContractorsFleet` `main` | Source exists; in-game spray-booth qualification pending Yard workshop |
| Workshop Shortcut | **0.6.0.0** | Private repo `FS25_WorkshopShortcut` `main` 0.2.0.0 | Source/package reconcile required; test normal and dev mod-folder modes |
| Equipment (Bell + AM60) | AM60 **0.0.7.0**; Bell preview **0.0.5.2** | No dedicated Equipment repository located | Keep variants separate until authoritative source is integrated; rights review open |
| Heavy machinery | 8530 HC500 **0.1.0.0**; 8RX HC600 **0.1.0.0**; 8530 HH500 **0.6.0.0**; 8RX HH600 **0.1.0.0** | No dedicated repository located | Owner-requested fixed matte-black HH finish still needs package verification; in-game/rights checks open |
| Control Centre | **0.1.2.0** | Local source commit `9acf15a`; no dedicated repo | Owner in-game acceptance pending; single-player overlay only |
| Mod Switcher | **1.1** | No dedicated repository located | Test utility; verify standard and dev paths before handover |

**Collection repositories verified on GitHub:** `FS25_TheContractorsYard`, `FS25_TheContractorsFurniture`, `FS25_TheContractorsWardrobe`, `FS25_TheContractorsFleet`, and private `FS25_WorkshopShortcut`. The Yard, Furniture, Wardrobe, Fleet and Workshop READMEs/default branches are not all at the latest test-package level. No test package is to be described as source-synced, accepted or released until its exact source, commit, package hash and game-test evidence are linked.

## Governance

Keep the agreed package identifiers; develop in isolated test saves, retain rollback builds, archive source separately from generated ZIPs, and record exact version, commit, test evidence and release status in both trackers for every handoff. Do not present unsynced packages as source-synced or released.


## Yard — visual iteration

**31 December visual iteration: v0.3.12.0 test package** supersedes v0.3.11.0 for owner visual assessment. Original v0.3.11.0 remains rollback. Replaced disconnected spray sprites with continuous crossed translucent nozzle ribbons on all 57 tips, smooth steel normals, 2048px fine steel textures, and mipmapped water masks; 20 store entries, hierarchy, collision, water logic/audio and unrelated buildings preserved. Offline checks passed; actual engine appearance remains unverified. Patch generator is on a separate [review branch](https://github.com/DonLumioni/FS25_TheContractorsYard/tree/feature/wash-visuals-v0.3.12); full 0.3.11.0 source reconciliation remains open.


## Yard — aluminium truss and turbulent spray

**Latest test baseline — v0.3.13.0 (31 December 2026):** owner feedback on v0.3.12.0: spray was too linear/uniform, finish looked plastic; requested fabricated aluminium truss structure. Rebuilt two four-chord cross-braced portals and linked longitudinal framing, separate 3-row pressure manifolds, original aluminium diffuse/gloss material, short dense water cores, irregular broken jets and atomised mist. Updated corresponding collision shapes; kept node/shape IDs, 20 store entries, MWC-250, all other buildings and water scripts/audio unchanged. CRC, exact file diff, geometry indices/normals and DDS mipmaps/alpha checked offline. Live material compatibility, visual results, spray occlusion and placement/collision still require owner acceptance. Patch generator: [review branch](https://github.com/DonLumioni/FS25_TheContractorsYard/tree/feature/wash-truss-v0.3.13); baseline v0.3.12.0 retained as rollback; full source reconciliation remains open.


## Yard — native GIANTS water (v0.3.14.0, 31 December 2026)

Ludwig owns the AWB-120 water-effects workstream; Lucy must not edit these files or merge the shared Yard package without coordination until explicit handover. Exact v0.3.13.0 ZIP remains rollback. The new test package replaces eight animated visible mesh phases with 18 invisible emission banks (two profiles across 57 physical nozzle positions), cloning GIANTS `WASHER_WATER` via `ParticleUtil.copyParticleSystem` at runtime. Jet/mist parameters are initial test calibration, not live-qualified. Gantry, main structural meshes, collision, cleaning, water metering and sound preserved. ZIP CRC, exact four-file difference, all 20 store entries, mappings and mocked Lua lifecycle tests passed. GIANTS Editor and FS25 runtime not available here; native appearance, emitter visibility, performance, impact occlusion and multiplayer still need owner validation. No third-party particle asset embedded; runtime template only. Full source reconciliation remains open; do not merge or release.

- Test ZIP: https://chatgpt.com/library?file_id=libfile_69ccf499eb408191b56ed7affe8c64a3&account_id=personal
- SHA-256: `90e0e2180b220448d1b1b3962bc7ca7a9d952a7b2bd319db75f1298a9d8085f1`
- Review branch: https://github.com/DonLumioni/FS25_TheContractorsYard/tree/feature/wash-native-particles-v0.3.14 (patch generator and mock tests, not full source)
- Commit: `fadafa147842fc4669e87a4ccccda346569f7716`
- Linear: CH-90 remains In Progress, owner test pending.


## v0.3.15.0 — demolition and collision hotfix (31 December 2026)

Owner reported AWB-120 and MWC-250 cannot be selected/sold/deleted and that the player can walk through MWC-250. Both lacked Yard's dedicated `pickCollision` layer. Both had static colliders but no explicit collision=true and group 0x1024. Targeted correction: 21 existing solids now explicitly collision=true, group 0x1034, existing mask unchanged; 21 non-rendered static pick-only clones (group 0x2000, mask 0x0) use the facilities' existing physical meshes. All original geometry, mappings and placement nodes preserved, native particle and other Lua scripts/audio unchanged; exact 3-file diff, 20 store entries and ZIP CRC checked. This addresses likely configuration defects; actual player/vehicle collision, construction selection and sell/delete for existing and new instances require in-game confirmation. Back up save before testing. v0.3.14.0 retained as rollback. Ludwig reservation remains in force; Lucy must not interfere or merge shared source. No release or full source reconciliation yet.

- Test ZIP: https://chatgpt.com/library?file_id=libfile_63d87eb43f7c8191b171d06993c69b21&account_id=personal
- SHA-256: `b82c3da7dfe35783fbf1e0fd19b64ac6081f7821187ecf14210ecbbed0fe021c`
- Patch: https://github.com/DonLumioni/FS25_TheContractorsYard/commit/7b64bea733d6eaf395931cf7130481e79acf5f85
