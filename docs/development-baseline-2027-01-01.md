# Contractors Collection — authoritative development register

**1 January 2027, updated 2 January 2027** · Owner test packages have been checked directly. This is a development register, not a release announcement. Public releases, accepted versions and default-branch source are separate from the review snapshots.

| Mod | Current development version | Normal play version | GitHub review | Review commit | Release status |
|---|---|---|---|---|---|
| Yard | 0.3.30.0 (test) | 0.3.15.0 | [develop](https://github.com/DonLumioni/FS25_TheContractorsYard/tree/develop) | `222995ff74b9` | 0.3.5.0 (recorded release; not newly published) |
| Furniture | 0.1.31.0 (test) | 0.1.28.2 | [review/furniture-0.1.31.0](https://github.com/DonLumioni/FS25_TheContractorsFurniture/tree/review/furniture-0.1.31.0) | `ed78b063d709` | 0.1.22.0 (recorded release; not newly published) |
| Equipment (private) | 0.0.35.0 (2 January 2027, not tried in the game; 0.0.34.0 is the locked base) | 0.0.12.0 | [review/equipment-0.0.35.0](https://github.com/DonLumioni/FS25_TheContractorsEquipment/tree/review/equipment-0.0.35.0) | See private repository | Not released; private |
| ControlCentre (private) | 0.1.10.1 (test) | 0.1.10.0 | [review/control-centre-0.1.10.1](https://github.com/DonLumioni/FS25_TheContractorsControlCentre/tree/review/control-centre-0.1.10.1) | See private repository | Not released; private |
| Fleet | 0.0.3.1 (test) | 0.0.3.0 | [review/fleet-0.0.3.1](https://github.com/DonLumioni/FS25_TheContractorsFleet/tree/review/fleet-0.0.3.1) | `0e80a5757f2f` | Not released |
| Wardrobe | 0.1.6.1 (test installed) | not installed | [develop](https://github.com/DonLumioni/FS25_TheContractorsWardrobe/tree/develop) | `c12137c19a38` | 0.1.4.3 (recorded release; not newly published) |
| Workshop Shortcut (private) | 0.5.0.0 (last recorded) | Not verified | review/workshop-shortcut-0.5.0.0 | See private repository | On hold by owner |
| Mod Switcher | 1.1 (last recorded) | Not a game mod | No repository identified | — | Utility; unchanged |

Each installed package was fully read and SHA-256 hashed; Wardrobe 0.1.5.0 is now the sixth verified development package and has only three changed/added runtime entries from its released base; exact selected runtime Git blobs were reconciled against the package. Yard, Furniture and Equipment preserve original build history and omit large/generated/binary assets from GitHub as previously agreed. Control Centre and Fleet have complete runtime source snapshots. See each review branch for its per-file SHA-256 manifest; private repositories remain private. No public package, release tag or acceptance is created by registering a test build.

## Yard development control

**Sole active development branch: [`develop`](https://github.com/DonLumioni/FS25_TheContractorsYard/tree/develop).** The newest test ZIP is 0.3.28.0, SHA-256 `f9d73205097d5cfacb2751a5b7bcbc654df15f57a495495225e68bb0fc09b200`. Built by Lucy on 2 January 2027 on 0.3.27.0: the foam no longer covers parts inside a cab. Not tried in the game yet. 0.3.27.0 (SHA-256 `8be2a669508b6c1d8fe3c343401ab55dd9907efff3e3372094d696eef13ecc21`, commit `cea00f2c81c0`) is the rollback. It was built by Lucy on 2 January 2027 on 0.3.26.0: the foam is a fine mist, and it coats the paint of the vehicle. The owner has seen it in the game. 0.3.26.0 (SHA-256 `5a7b81c132dd7075175b71f6341c584923bc00d20b76fc9381943e33abf92e10`, commit `3d1bb45b2ff4`) was built by Lucy on 2 January 2027 on 0.3.25.0: the foam sprays in jets like the water, and the signs are flat on the wall ends. The owner has seen it in the game. 0.3.25.0 (SHA-256 `499f7ce80c4556ac7ec25d2e7b2646b827a6696e8a9166384864bcdbecb15c98`, commit `2848d7a59a28`) was built by Lucy on 2 January 2027 on 0.3.24.0: smaller, worn entry and no entry signs on the foam and rinse bay. 0.3.24.0 (SHA-256 `af64fdd398c013a11990a72605d295115b5b0eb6c36887df12be4bbe9f564586`, commit `366f8bbcca04`) was built by Lucy on 2 January 2027 on 0.3.23.0: entry and no entry signs on the foam and rinse bay, and more space between its two arches. 0.3.23.0 (SHA-256 `493989c0f09d8345805bdecb83bd8379f10a74f22236f2d1e57e67f1b536fa38`, commit `db8609c34112`) was built by Lucy on 2 January 2027 on 0.3.22.0: a second, longer wash bay with foam and rinse arches, and signs and a gauge on the pump cabinets of both. The owner has tried its foam bay in the game. 0.3.22.0 (SHA-256 `e0804d8b1a276a8ccee424adbce8b5915d9eaa6025f8f1d99141158d0b935dff`, commit `2e02603248c3`) was built by Ludwig for CH-145 on verified 0.3.21.0 (parent hash `3f4d9933af0e59af8bd50b9f8d64f8a7952fd1aefdda7c3266770fec19794cbc`), which in turn is built on 0.3.20.0, the version the owner chose on 1 January 2027. In 0.3.22.0 only the version and two outdoor facility XMLs changed; in-game log acceptance is pending. That version replaced both 0.3.19.0 builds. The wash bay has its own pump, with a water valve since 0.3.21.0, and free water. The 0.3.15.0 and 0.3.17.1 review and feature branches remain historical. No further independent Yard line: coordinate changes one after another from `develop`. See [the review record](https://github.com/DonLumioni/FS25_TheContractorsYard/blob/develop/docs/review-0.3.28.0.md).

## Next gates

- Final in-game acceptance, save/reload and clean logs; keep existing package names and stable identifiers.
- Keep Equipment and Control Centre private; no public release without the owner.
- Reconcile missing builder/generator and compiled assets against exact package manifests before claiming fully reproducible builds.
- Record each new test version, hash, GitHub commit, Linear issue and rollback. Only one writer may change a shared mod baseline at a time.

Previous register: [31 December 2026](development-baseline-2026-12-31.md).
