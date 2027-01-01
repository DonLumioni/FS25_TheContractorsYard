# Contractors Collection — authoritative development register

**1 January 2027** · Owner test packages have been checked directly. This is a development register, not a release announcement. Public releases, accepted versions and default-branch source are separate from the review snapshots.

| Mod | Current development version | Normal play version | GitHub review | Review commit | Release status |
|---|---|---|---|---|---|
| Yard | 0.3.19.0 (test) | 0.3.15.0 | [develop](https://github.com/DonLumioni/FS25_TheContractorsYard/tree/develop) | `f6898e487305` | 0.3.5.0 (recorded release; not newly published) |
| Furniture | 0.1.30.0 (test) | 0.1.28.2 | [review/furniture-0.1.30.0](https://github.com/DonLumioni/FS25_TheContractorsFurniture/tree/review/furniture-0.1.30.0) | `dc1122a222ff` | 0.1.22.0 (recorded release; not newly published) |
| Equipment (private) | 0.0.23.0 (test) | 0.0.12.0 | [review/equipment-0.0.23.0](https://github.com/DonLumioni/FS25_TheContractorsEquipment/tree/review/equipment-0.0.23.0) | See private repository | Not released; private |
| ControlCentre (private) | 0.1.10.1 (test) | 0.1.10.0 | [review/control-centre-0.1.10.1](https://github.com/DonLumioni/FS25_TheContractorsControlCentre/tree/review/control-centre-0.1.10.1) | See private repository | Not released; private |
| Fleet | 0.0.3.1 (test) | 0.0.3.0 | [review/fleet-0.0.3.1](https://github.com/DonLumioni/FS25_TheContractorsFleet/tree/review/fleet-0.0.3.1) | `0e80a5757f2f` | Not released |
| Wardrobe | 0.1.5.0 (test) | not installed | [develop](https://github.com/DonLumioni/FS25_TheContractorsWardrobe/tree/develop) | `18e6092842ea` | 0.1.4.3 (recorded release; not newly published) |
| Workshop Shortcut (private) | 0.5.0.0 (last recorded) | Not verified | review/workshop-shortcut-0.5.0.0 | See private repository | On hold by owner |
| Mod Switcher | 1.1 (last recorded) | Not a game mod | No repository identified | — | Utility; unchanged |

Each installed package was fully read and SHA-256 hashed; Wardrobe 0.1.5.0 is now the sixth verified development package and has only three changed/added runtime entries from its released base; exact selected runtime Git blobs were reconciled against the package. Yard, Furniture and Equipment preserve original build history and omit large/generated/binary assets from GitHub as previously agreed. Control Centre and Fleet have complete runtime source snapshots. See each review branch for its per-file SHA-256 manifest; private repositories remain private. No public package, release tag or acceptance is created by registering a test build.

## Yard development control

**Sole active development branch: [`develop`](https://github.com/DonLumioni/FS25_TheContractorsYard/tree/develop).** The owner test ZIP has been replaced by 0.3.19.0, based on 0.3.18.0. SHA-256 `3f086f3ddf1ecbc525ee447f4870a4dcd2f699bae8ef2110324fe2aee387673e`. This combines the native pressure washer with an integrated metered pump and restored explicit physical and pick collision flags. 0.3.18.0 is backed up with its original hash, and the 0.3.15.0/0.3.17.1 review/feature branches remain historical. No further independent Yard line: coordinate Lucy/Ludwig changes sequentially from `develop`. See [reconciliation and game acceptance gates](https://github.com/DonLumioni/FS25_TheContractorsYard/blob/develop/docs/review-0.3.19.0.md).

## Next gates

- Final in-game acceptance, save/reload and clean logs; keep existing package names and stable identifiers.
- Keep Equipment and Control Centre private; no public release without the owner.
- Reconcile missing builder/generator and compiled assets against exact package manifests before claiming fully reproducible builds.
- Record each new test version, hash, GitHub commit, Linear issue and rollback. Only one writer may change a shared mod baseline at a time.

Previous register: [31 December 2026](development-baseline-2026-12-31.md).
