# Yard utilities – development candidate 0.3.7.0

**Draft, not an installable or FS25-qualified release.** Extends the existing Yard rather than creating another mod. Keep v0.3.6.0 and your savegame untouched while testing. All geometry, texture code and utility Lua are original for this project.

## Agreed purchase items

| Item | Price (game currency) | Upkeep/day | Specification |
| --- | ---: | ---: | --- |
| Agricultural drive-through wash bay | 22,500 | 10 | 7 × 12 m concrete pad; three closely grouped spray arches over 3 m, 6 m clear width / 5.5 m clear height; pump enclosure protrudes on the side |
| MWC-250 mains connection | 5,000 | 5 | 250 L/min total capacity; 25 m same-farm supply range; 2.50/1,000 L metered tariff |

The wash reservoir has capacity 2,000 L, starts empty and is replenished at the purchased mains connection's flow rate. The wash uses 120 L/min while eligible washable equipment is in the spray zone, regardless of travel direction. A stationary vehicle in the zone may be cleaned too. With neither delivered nor stored water, the pump stops and the dry indicator appears. Removing the mains preserves previously bought reservoir water until used. No water is represented as tradeable inventory, so a sale cannot grant a water windfall. Multiple underfilled same-source wash bays share flow; unrelated farms do not share water. This is a facility-specific water utility, not a replacement for vanilla animal and greenhouse watering. Prices are game currency, displayed in the player's selected units.

The dynamic company signs reuse Yard's already-existing yardAward specialization. The photos in docs are original Blender geometry previews, not in-game screenshots.

## Build

1. Run the two offline tests from the root:
   `texlua source/yard-utilities/test_water.lua source/scripts/PlaceableYardWater.lua`
   `python source/yard-utilities/test_geometry.py`
2. Obtain an unpacked, known-good **0.3.6.0** Yard package, with its existing models and textures. The repository deliberately does not contain the preconverted i3d binaries.
3. Run `python source/yard-utilities/stage.py /path/to/unpacked-yard /path/to/new-staging-yard` (Python with numpy and Pillow). This adds only the two new placeables, original generated meshes/textures, and the specialization. Existing runtime assets remain unchanged.
4. Use a licensed GIANTS Editor/i3d converter against each new text I3D, then inspect the meshes, collision, transforms and materials. Verify the conversion creates each .i3d.shapes file.
5. In a fresh backed-up test save, install the candidate under the canonical Yard mod name (not alongside a second Yard copy). Use the required Furniture dependency. Check log.txt after loading, placing, washing, saving, reloading, deleting and reconnecting. Do not distribute as release before those gates.
6. Optional preview: `blender -b --python source/yard-utilities/preview.py -- /path/to/preview-output`.

## Qualification gates

- Place both orientations and on sloping terrain; confirm clear ~6m width and 5.5m height, collision and no terrain obstruction. Drive a tractor, attached implement, long trailer, combine and truck both ways. Current detection is based on each washable vehicle's root point, so verify long/wide implements physically intersect the spray and adjust if necessary.
- No wash or charge without a water source on a fresh install; paid water replenishes tank, 120 L/min consumption, no flow beyond 25m; placed source cannot sell stored water because it has no sellable storage. Validate fractional money handling against game accounts.
- Check dry interlock, reservoir persistence, owning farm changes, competing consumers, disconnect/reconnect, cleaning and network dirty state on dedicated server + client. Ensure no Lua, shader, physics or mapping errors.
- Static jet geometry and a two-state indicator are development visuals. Replace with real GIANTS water particles and pump/drain sound; tune wash duration. Add underbody jets.
- **Manual tanker refilling remains a required next increment**, via an explicit native unload point/permissioned transfer; it is NOT enabled in this candidate. No tanker should be drained merely for entering a wash bay. Do not claim compatibility until validated.
- Validate signage at runtime and translation/localisation. Do not alter Ozz's mod or depend on Automatic Water for Animals and Greenhouses. No third-party water code/assets copied.

API references: GIANTS FS25 LuaDoc (Washable, Placeable, PlaceableHusbandryWater; v1.20 scripting reference), and the Yard existing company signage implementation. Runtime not available in this environment. Offline test mocks cover the pure mechanics, not real engine behavior.
