# Yard 0.3.32.0: the foam comes out as spray, not jets

2 January 2027. Made from 0.3.31.0 (`f240d95`) after the owner asked for "more as spray and less as jets". It includes the new office entrance and the frosted toilet windows of 0.3.29.0 to 0.3.31.0. `develop` stays the only active branch. Checked outside the game only; not accepted, not released.

- Package: `FS25_TheContractorsYard.zip`, 213 files, 101591633 bytes, SHA-256 `f5638a71464746aba0898c25c92d640278c409dcee9e4a0cda5514b481be1308`. `source/SHA256SUMS` lists every file. The ZIP is kept in the owner's project files, not here.
- Use with Furniture 0.1.31.0. Rollback: 0.3.31.0, commit `f240d95`.
- Compared with 0.3.31.0, five files changed: `modDesc.xml` (version only), the foam bay's model (two files), `foamSpray.dds` and `scripts/YardWashShow.lua`. Everything else is identical.

## Foam and rinse bay (Sluicewell Torrent 900)
- The straight streams are gone. Each of the 28 nozzles now puts out soft clouds of fine drops that spread to all sides, slow down, grow, thin out and sink.
- From the driver's seat the clouds are smaller and never nearer to the eyes than 1.5 m, so that none shows inside the cab.
- The coating, the floor film, the water arch and the clean cab of 0.3.28.0 are the same.

## What to try
1. Does the foam look like spray, from outside and from the driver's seat? Is it thick enough?
2. Does any of it show inside the cab?
3. Does the game still run smoothly under the foam arch?

To tune: `YardFoam.CLOUDS`, `BIG`, `SPREAD`, `FLIGHT` and `SINK` in `YardWashShow.lua`, and the four numbers after "much" in wash32.py for how thick it is.

## Sources
`source/foam-soft-spray-0.3.32.0/`: wash21.py, then wash32.py, then GIANTS' converter (the foam bay only). wash32.py also draws the label, sign and floor film pictures again; the package keeps those of 0.3.31.0. Tests: test_foam32.py and test_water.py. The text models and pictures are not in this repository, so this is not a complete rebuild.
