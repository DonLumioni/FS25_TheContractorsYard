# Yard 0.3.25.0: smaller, worn entry signs on the foam and rinse bay

2 January 2027. Made from 0.3.24.0 (`366f8bb`) at the owner's request. `develop` stays the only active branch. Checked outside the game only; not accepted, not released.

- Package: `FS25_TheContractorsYard.zip`, 209 files, 101069923 bytes, SHA-256 `499f7ce80c4556ac7ec25d2e7b2646b827a6696e8a9166384864bcdbecb15c98`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Use with Furniture 0.1.31.0. Rollback: 0.3.24.0, commit `366f8bb`.
- Compared with 0.3.24.0: 5 files changed (`modDesc.xml`, where only the version differs, the foam bay's model in its two files, and the two sign pictures), none new or removed. Scripts, XML and all other buildings are identical.

## Foam and rinse bay (Sluicewell Torrent 900)
- ENTRY and NO ENTRY signs on the walls: 50 cm across instead of 72 cm, on posts 46 cm shorter.
- NO ENTRY board over the water arch: 1.12 m wide instead of 1.50 m.
- All of them are worn: faded paint, runs of dirt, chips, rust and scratches, on dull steel posts.
- The FOAM and RINSE boards are as they were. Bays already in a save change by themselves.

## What to try
Look at both ends from the road. Can you still read the signs, and do they look right next to the bay?

## Sources
`source/worn-entry-signs-0.3.25.0/`: wash21.py, then wash25.py, then GIANTS' converter (the foam bay only). wash25.py also draws the foam and pump sign pictures again; the package keeps those of 0.3.24.0. Tests: test_water.py and test_foam24.py. The text models and pictures are not in this repository, so this is not a complete rebuild.
