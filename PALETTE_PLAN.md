# Dark Palette Plan

The project goal is to preserve OpenStreetMap Standard content and behavior
while adapting the existing cartography to dark mode. This plan keeps the work
ordered so each pass can be compared against the upstream standard render.

## Rules

- Change colors before changing structure.
- Do not remove layers, labels, SQL, POIs, roads, buildings, boundaries,
  landuse, or zoom behavior for convenience.
- Render the same tile manifest for upstream standard and dark after each pass.
- Prefer CartoCSS variables where they exist. Keep literal color changes narrow
  and easy to audit.

## Adaptation Order

1. Base map:
   - Darken land and water.
   - Set the default label halo to a dark translucent halo.
   - Check z12-z16 for overall contrast.
2. Labels:
   - Tune place, water, road, amenity, address, and boundary text fills.
   - Reduce bright white halos and literal `white` halo fills.
   - Keep label density and zoom thresholds unchanged.
3. Landuse and landcover:
   - Convert greens, civic areas, retail, commercial, industrial, farmland,
     beach, sand, cemetery, military, construction, and sports colors.
   - Keep each class distinguishable on dark land.
4. Roads:
   - Rebalance motorway, trunk, primary, secondary, tertiary, residential,
     service, path, cycleway, footway, bridleway, track, tunnel, bridge, and
     access marking colors.
   - Keep casing/fill hierarchy readable at all current zooms.
5. Buildings and structures:
   - Make buildings visible without overpowering roads or labels.
   - Keep major buildings and entrances distinguishable.
6. Boundaries, transit, water features, power, aerialways, golf, tourism:
   - Recolor supporting linework and text against the dark base.
   - Preserve dashed/dotted semantics.
7. Symbols and patterns:
   - Recolor SVG/PNG symbols and polygon patterns only after the base palette is
     stable.
   - Avoid deleting symbols just because they are hard to recolor.

## First-Pass Checks

For the DC sample comparison, visually inspect:

- National Mall parks and civic landuse.
- Potomac River and water labels.
- Downtown road hierarchy and shields.
- Museums, schools, hospitals, stations, and other POIs.
- Building visibility at z15-z16.
- Administrative and protected-area boundaries.
- Label halos over both land and water.

Known limitation of the first pass: some upstream icons and patterns may still
look tuned for a light map. They should be adapted in a later symbol/pattern
pass, not removed.
