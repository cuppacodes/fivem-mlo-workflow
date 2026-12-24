---
name: fivem-mlo-workflow
description: Build or fix a FiveM MLO (custom interior) for GTA V Enhanced from code - Blender + Sollumz to CodeWalker XML, mapscan xml2bin (from fivem-prop-workflow), Alchemist gen8 to gen9, the ytyp / ybn / placement ymap / _manifest.ymf an MLO needs with every flag explained, entity sets, timecycles, occlusion, an offline checker diffed against vanilla, Polymorph (molossen/polymorph) driven from scripts to view a resource in its street and an MLO's collision per room, and a symptom table. Use when making or fixing an MLO, interior collision ("peds fall through the floor", invisible walls), portals, rooms, scenery that disappears as the camera turns, players flickering inside, cutting doors or windows into a vanilla facade, an exterior replaced by a same-name ydr, a shared interior texture dictionary, or packaging an MLO change.
---

# FiveM MLO workflow (GTA V Enhanced)

An MLO is an interior archetype (ytyp `CMloArchetypeDef`: rooms, portals, entities) placed in the world by a ymap
(`CMloInstanceDef`), with its own collision (ybn) and a manifest that ties them together. Build it from scripts so
every change is a rebuild, and check offline before any game test.

Shared GTA facts (Sollumz export, texture dictionaries, previews, gen9, Alchemist): `blender` skill,
`references/gta5-sollumz.md`. Props (vanilla first, mapscan, custom archetypes, placement, removal, shaders):
`fivem-prop-workflow`. Test in game with the `fivem-local-harness` skill.

**Texture cap (user rule, every asset): no texture you ship is larger than 1024x1024.** Get sharpness from a densely packed atlas (pack by part shape, share mirrored halves, leave no empty space), never from a bigger file.

## Order of work (never ship a grey box)

**GTA V's own assets first** (`fivem-prop-workflow`): vanilla archetypes as MLO entities, vanilla textures (exterior
changes reuse the facade's own atlas). New models or textures only when nothing vanilla fits, and those go in a parts
library repo the build pulls in (`fivem-prop-workflow`, A custom prop).

1. **Layout in plain code:** a spec of rooms, doors and stairs, and a resolver for rooms, portals and stair plans that
   asserts itself. Render plans and an exploded view, and agree them BEFORE building anything in game.
   Plan for the third-person camera, not real life: a three-floor house planned at real-world sizes (1.5 m halls,
   closets, a 3.5 m stair core, 11-13 rooms a floor) was rejected after one walk: rooms felt too small to use and doors
   could not swing open. Vanilla door leaves are 1.25-1.30 m wide, so the resolver must assert each leaf's swing arc is
   clear of walls, other leaves, stairs and built-ins, and the plan should draw those arcs. Fewer, bigger rooms.
2. **Real rooms:** floor, walls with door holes, ceiling, jambs, stairs, lights, vanilla textures. Render every room
   and look at the renders, and at the build in its street (Polymorph, Toolchain), before any game test.
   Turn on backface culling for every material in those renders: Blender draws both sides, the game does not, so an
   inside-out pipe or wall looks fine in the preview and cut open in game.
   Light interior renders with lamps, not only the sun and world. If every face has the same grey material, one
   flat-lit tone hides the walls' corners and joins (the frame looks blank), and a sunlit reveal or sill looks like a
   stray wedge of geometry. Before you call a patch a defect, ray-cast its pixel to find the face it really is.
3. **Offline checker** must pass (below), then ONE game test covering everything. Streamed maps need a server restart
   and a rejoin. Game tests are expensive; building is cheap.

## File set (one MLO per building)

| file | must have |
|---|---|
| `X.ytyp` CMloArchetypeDef | `physicsDictionary` = the MLO's own ybn name, as vanilla v_epsilonism does; empty means no collision at all. bb zero, as vanilla. `rooms[0]` = `limbo` (the outside). `attachedObjects` index each entity once. `portalCount` = portals touching that room. Room flags: see Flags. |
| `X.ybn` | In **MLO-local** space. Every composite child needs the map collision flags (Collision below). Every walkable floor's collision material needs `room_id` = its room's index (limbo 0, first room 1); walls and props can stay 0, as vanilla does (v_epsilonism sets it on 1 of ~16 materials). Stairs: material flag `stairs` on a ramp. |
| placement `.ymap` | `CMloInstanceDef`, LODTYPES_DEPTH_HD, `numExitPortals` = portals to limbo, `physicsDictionaries` lists the ybn name. Plain world-entity rotation is stored inverted, but CMloInstanceDef rotation is not. |
| `_manifest.ymf` (write `.pso.xml`, then `mapscan xml2bin`) | `imapDependencies_2`: each placement ymap with `INTERIOR_DATA` and the ytyp as its itypDep. `itypDependencies_2`: the ytyp with `INTERIOR_DATA`. `Interiors`: Name = ybn name, Bounds = [ybn name]. This structure is copied from a working custom MLO (dons_lc_deli1); CodeWalker's Tools → generate manifest writes the same. |
| `X_txd.ytd` | One shared dictionary. Archetypes name it in `textureDictionary`; Sollumz materials set `embedded = False`. Build it from exported vanilla ytd XML (copy the `<Item>` blocks and dds). |
| `fxmanifest.lua` | `this_is_a_map 'yes'`, the stream folders, and `data_file 'DLC_ITYP_REQUEST' 'stream/X.ytyp'` when the ytyp must load before the ymap. |

Shell drawables (walls, floors) attached to **limbo** are what Rockstar does: v_24_shell in v_franklinshouse's limbo
(flags 1572864, lodDist 100), v_44_shell in v_michael's (18350080: shadows + Dont Render In Reflections). One shell drawable per room, attached to that room, made walls vanish as the player walked around in one build;
rooms keep their portals, timecycle and collision room IDs either way.

## Flags (Sollumz names)

| Where | Value | Meaning |
|---|---|---|
| Room | 96 | Reduce Cars + Reduce Peds (32 + 64): no ambient traffic or peds spawned inside. Every v_franklinshouse room uses it |
| Room | 104 | 96 + No Exterior Lights (8), as v_epsilonism's interior room |
| Entity (shell, door, prop) | 1572864 | Bits 19 + 20: casts static and dynamic shadows |
| Entity, vanilla prop | 1572866 | the above + Stream Low Priority (bit 1); lodDist -1, ORPHANHD |
| Entity, v_epsilonism props | 18350082 | shadows + Stream Low Priority + Dont Render In Reflections (bit 24); 24 of its 38 entities; copy it for furniture |
| Placement CMloInstanceDef | 1572872 | shadows + LOD In Parented YMAP (bit 3): 961 of 1745 vanilla placements; most of the rest (DLC-era) use 1572864 |
| Portal | 8 | Disable Timecycle Modifier (bit 3): v_franklinshouse's window portals to limbo |
| Portal | 64 | Hide When Door Closed (bit 6): v_epsilonism's door portal |
| Portal | 8256 | Hide When Door Closed + Use Light Bleed (bit 13): v_franklinshouse's front-door portal |

Names are Sollumz's (its `flagN` is bit N−1). When a value is unclear, read it in Sollumz's flag panel on a vanilla or known-good asset rather than decoding it by
hand.

## Rooms, portals, entity sets, timecycle

- **Portals** are quads joining two rooms (or a room and limbo). Create them from inside to outside (Sollumz shows an
  arrow; **Flip Direction** fixes a wrong one). In the ytyp that means corner order: the normal
  `(c1 - c0) × (c2 - c1)` points from `roomFrom` toward `roomTo` / limbo (v_epsilonism, dons_lc_deli1 16 of 17, most of
  v_michael's). A script that always orders corners the same way gets half the walls wrong: in one build the back
  and west windows, wound inward, drew neither side (the street saw through the building, the inside saw sky). Wrong
  room-to-room winding hides when every shell and prop is in limbo. Every room needs a chain of portals out to limbo, or it is never drawn
  from outside. `numExitPortals` and limbo's `portalCount` = the portals to limbo (v_franklinshouse: 11 of 21).
- A portal's `attachedObjects` holds what lives in the opening (a door). Mirrors and opaque portals are portal flags.
- **Entity sets** group optional entities (furniture variants, upgrades). Scripts toggle them with
  `ActivateInteriorEntitySet(interior, name)` then `RefreshInterior(interior)`. Get the interior with
  `GetInteriorAtCoords`.
- **Timecycle:** each room names a timecycle modifier (lighting and colour grade inside). Use a vanilla interior one
  that fits (copy it from a similar vanilla interior with `mapscan arch`).
- **Rain under a glass roof:** rain fell through the glass roof of an open-sided MLO although the game had the player in
  the right, ready room. What stopped it: an ordinary world entity with one opaque, up-facing, single-sided sheet inside
  the thickness of the glass (no collision, no shadows). It is invisible from below; from above the roof reads as tinted.
- **Occluders:** world occluders (box or model) in the area's ymaps can hide your interior or the street behind it.
  Edit them locally, only where measured blockers are.
  A box occluder is rotated and packed: centre and size are in quarter metres, `cos_z` / `sin_z` are the yaw scaled by
  16384. Test its turned outline for overlap with your rooms, not its centre. The same occluder ymap exists in several
  copies (base, `hei_`, `lr_`, `bkr_`, patchday): edit every copy the game may load. When a neighbour's box only dips
  into an underground room, raise its bottom instead of deleting it.
  **A box standing in your building also hides the world seen from inside**, through your windows: the street drops out
  as the player turns. Two resources that stream the same occluder ymap: the later resource name wins, so ship one
  merged copy in both. Proof in game: same camera with and without `DisableOcclusionThisFrame()` each frame; anything
  that only shows without occlusion was wrongly hidden. Take such pairs with the game in front and no other load on
  the PC, or the camera drifts between the pictures and every edge reads as a fault.
- **Every pane you can see light or shapes through needs a portal**, frosted ones too, or what is behind it pops.
- **Light cut-off (culling) planes:** never level with a floor. The floor then flickers in jagged patches as the camera
  moves, at night most of all. End the plane a few cm inside the slab and assert it against every floor height.

## Collision

Sollumz leaves composite flags empty. Set them on every child, or peds and cars fall through. These are Sollumz's
**General (Default)** flag preset, as vanilla v_epsilonism's collision carries; stairs use the Stair presets, and
vanilla also has ped-only children:

- `composite_flags1`: `MAP_WEAPON, MAP_DYNAMIC, MAP_ANIMAL, MAP_COVER, MAP_VEHICLE`
- `composite_flags2`: `VEHICLE_NOT_BVH, VEHICLE_BVH, PED, RAGDOLL, ANIMAL, ANIMAL_RAGDOLL, OBJECT, PLANT, PROJECTILE,
  EXPLOSION, FORKLIFT_FORKS, TEST_WEAPON, TEST_CAMERA, TEST_AI, TEST_SCRIPT, TEST_VEHICLE_WHEEL, GLASS`

The game decides which room a ped is in from the collision under its feet (Sollumz's interior tutorial gives each
room's floor its own material for this). With room ID 0 under your feet it thinks you are outside and draws none of
the interior: you see the exterior's back faces, or the street through the walls.

Exterior dressing (a deck, roof props) is ordinary world props: `fivem-prop-workflow`.

## Inside a vanilla building

Most MLOs go into an existing exterior. Three things of the old building stay in the game unless you take them out:

- **The exterior model.** Re-stream its ydr under the vanilla name to replace it (this is how doors and windows are
  cut into a facade: next two sections), and cut the same faces from the exterior's own collision and from occluders.
- **The stock collision** round it: the area's collision ybn, its `hi@<name>.ybn` twin, and neighbours' ybns that
  reach the site. Who collides with a child is in its `composite_flags2`; read it rather than assume: `PED` = peds,
  `VEHICLE_BVH` / `VEHICLE_NOT_BVH` = cars, `MAP_WEAPON` alone = bullets and the camera. At one Vinewood site the
  stock `hw1_01_0.ybn` carried peds and cars, and `hi@hw1_01_0.ybn` only weapons and camera.
  **Strip it by clipping, not by centroid:** deleting every triangle whose centre fell in the footprint plus a margin
  took the pavement and kerb with it (no collision in front of the shop). Clip ground triangles (normal z > ~0.45,
  near street level) against each ground-floor room outline, chamfers included, and keep the pieces outside; delete
  walls and roofs by centroid. The outside-ground check (Offline checker) proves it.
  Find what is in the way by overlap too: one building's floor was a single slab box over its whole footprint, whose
  centre was nowhere near the new stairwell, so a centre probe missed it. Replace such a box with smaller boxes round
  the hole.
  **Every primitive type, not just triangles.** A vanilla ybn holds `<Box>`, `<Sphere>`, `<Capsule>` and `<Cylinder>`
  items next to its `<Triangle>`s: `ch2_05e_0` has 1,098 Boxes. A cut and its gates that only parse `<Triangle>` pass
  while a Box still blocks the doorway, or a METAL_GRILLE Box (the railing bars) blocks a gate cut through a wall.
  The cut, the walk-path rays, the poke check and the stock-collision check must all handle every type. Prove each
  gate fails on the uncut vanilla file. Also check that the **shipped gen9** ybn still has the glass material on a
  shoot-through pane, not just the source XML: one build lost it in conversion.
- **A vanilla interior at the same spot** (reused shells often had one, e.g. v_epsilonism in hw1_01). Several ymaps
  can place it: the base `<area>_interior_<mlo>_milo_.ymap` and DLC copies (`hei_…`, patchday). Emptying only the
  `hei_` copy left its door and box-pile collision inside the new rooms in one build ("the old door shows when mine
  opens"). `mapscan find` the `_milo_` name and override every copy with `<entities />`.
  **That removes its entities, not its interior:** the game still knows the old interior from its proxy and loads its
  collision. In one build its floor slab and a box blocked an office door both ways and made the floor count as outside,
  with every ymap copy empty. Switch it off from a client script: `DisableInterior(id, true)` (id from `GetInteriorAtCoords`
  at its own origin), restored on resource stop. Check by casting rays down in game, with it on and off.

**Don't round-trip a vanilla exterior through Blender when you only need a hole in it.** Importing and re-exporting one
building with Sollumz rebuilt all 26 of its shaders (file +15 %), and Enhanced crashed on spawn near it. The same opening
made by editing the files in place, without Blender (szio, the library Sollumz ships with: `try_load_asset`, drop the
two triangles of the painted door and the one collision box behind it, save), loaded fine. Afterwards compare the edited
file with the original: everything but the cut must be equal.

**Seeing through the cut.** Vanilla walls are hollow single-sided shells and the game culls back faces, so every raw cut
edge is a slot to the sky:

- Line the opening from the facade back to your inside wall, and put a back plate behind the facade plane, wider and
  taller than the hole, with only the doorway open in it.
- The game clips the interior to the portal. A door portal exactly the size of the hole showed a sliver of sky along its
  top: make it ~0.2 m larger on each side and at the top, a few cm in front of the facade.
- From inside the MLO the street is only drawn beyond the door portal. Anything seen from inside (door stops, the lining
  of the doorway) must belong to the interior, even if the frame round it is an exterior model.
- A painted door in a recess: replace the whole back panel of the recess with your frame. A standard door cut into the
  middle of it looks pasted on.

## Real windows in a vanilla facade

- Vanilla windows are painted, but the pane is usually its own material and shader. Shop windows have layers (decal,
  fake display boxes, shutters, backing). Probe the faces in the window box, then delete ONLY those materials. Frames
  and reveals stay, so from the street it looks the same.
- Inside: a hole in the room wall, a reveal from the wall to the old pane plane, a sill, a 1 cm glass pane,
  shoot-through glass collision with the room's ID, and a portal room → limbo at the wall. Cut the same boxes from the
  lit-window emissive model too, or panes glow at night.
- Pane shader: `glass_env.sps` as vanilla house windows (v_24_lna_mesh_win1, v_16_lng_mesh_windows): Diffuse
  `v_glass_d_darkgreen`, Bump `v_glass_s_n`, Spec `rsn_os_v_dirtyglass3_s` (all in `v_24_txd`), bumpiness 0.05,
  specMapIntMask 1, specularIntensityMult 0.25, specularFalloffMult 300, specularFresnel 0.965. A prop's `glass.sps`
  (reflectivePower 0.45) looked murky grey from inside. **The see-through comes from vertex colour alpha**, not the
  texture (v_glass_d_darkgreen is an opaque 4×4 dark green): Rockstar's pane has alpha 25/255 on its inside face and
  101/255 on its outside face. Panes left at alpha 255 render as solid dark green walls.
- Half-painted windows (a painted blind): the blind is a shallow layer up to ~4 cm in front of the pane in the facade's
  ordinary material. Cut every face wholly inside a slab from pane −3 cm to pane +6 cm, with no material filter, and
  build your own frame. Barred windows: the bars are painted on the pane; cut it and build real bars.
- A new window in a plain wall: cut through a slab from the pane to the outer face (+3 cm), then build the outer
  reveal and a sill in a vanilla concrete texture.
- **A facade's own jambs often stop short of the pane** (1–22 cm out, in one build on 25 of 42 windows), so a reveal
  that ends at the pane leaves slots beside the frame where the sky shows through the wall. Measure each edge with
  rays and line it from the pane out to the facade in the frame's material, 1 cm past the corners. Cast in the site
  frame: Blender's BVH is float32 and loses millimetres at world coordinates.
- Slice by overlap, delete by centre: slice every face whose depth range overlaps the slab. A face-centre test misses
  big, slightly slanted wall triangles and leaves a wedge in the hole. Facades skew a few cm, so probe the pane depth
  at both ends of a wide window.
- After cutting, list painted-pane faces still inside any window box (a build gate: 0), and diff before/after
  elevation renders whenever the cutter changes.
- Facade renovation without new textures: re-tile bare cells by copying an intact cell's UVs. Turn a derelict region
  into plain wall by re-materialing it to another vanilla texture with planar UVs, one repeat over the full height.

## Doors

- A door is a vanilla door archetype placed as an MLO entity (flags 1572864, lodDist -1), listed ONLY in its portal's
  `attachedObjects`, as v_franklinshouse does.
- Vanilla swing doors: specialAttribute usually 7 (some are 0), archetype flags 604110848 (Dynamic + Enable Door Physics + Use Ambient Scale) or 67239936 (the same without Ambient Scale: v_franklinshouse's front door), origin at the hinge, leaf along ±x, about
  1.30 × 2.30 m. Scale them (scaleXY / scaleZ) to fit an opening. Note each model's hinge side and bbMin.z.
- Look at a door's diffuse textures (`mapscan export`) before using it: names say little. v_ilev_ph_door01, picked as
  a "plain thin door", is Mission Row's metal-and-glass door (see-through into a bathroom). Home interiors:
  v_ilev_fh_door02 (Franklin's white panelled, sa 7, leaf −x), v_ilev_mm_door (Michael's dark wood, sa 0); staff and
  service doors: v_ilev_ss_door04 (grey steel, sa 7, leaf −x).
- Roller or garage door with no vanilla model that fits: cut the panel out of the facade's own faces (keep the box,
  drop unused materials or every exterior texture gets embedded). Move the origin to the panel centre, add an embedded
  bounds box (as prop_com_gar_door_01), and ship it as its own archetype (specialAttribute 5, flags 604110848, the
  exterior's txd). With embedded bounds the archetype's `physicsDictionary` must be the drawable's own name: an empty
  one leaves them unloaded and the door never moves (make the checker fail on it). Confirm in game which way the leaf
  travels. Sollumz's specialAttribute enum: 5 garage door, 7 normal door, 8 sliding door, 9 barrier, 10 vertical
  sliding door, 12 rail-crossing door, 14 single-axis rotation.
- A garage-type leaf opens only through the DoorSystem: register it at the leaf entity's world origin (WHIP:
  `EnsureDoors`, which gives a garage-sized model the "Open Garage" prompt). Without that it stays shut, with no prompt.
- **A roller leaf swings OUT over the pavement** (top hinge; the free edge rises as it goes out), so whatever stands in
  front of it and under ~1.5 m blocks it: the leaf creeps (open ratio 0.05, then 0.1) or stops partway. One game test
  found a vanilla dumpster 0.6 m out, a bollard standing inside the leaf's width, and rubbish piles. Find the blocker
  by locking the door and reading its open ratio as it closes: it stops where the leaf lands on the obstacle (a free
  edge H·sin θ out and H·(1 − cos θ) high). Clear the arc in the facade's own ymaps (remove props in the swing, move a
  bollard to the leaf's edge; `fivem-prop-workflow`, Removing vanilla props).

## Stairs

- Each flight: solid steps (a tread and a riser per step) over a sloped soffit, and one `stairs` ramp in collision
  from the first nosing to the landing.
- Vanilla sizes (measured on stairs from 388 vanilla ybns): riser 0.20 m, tread 0.30 m, width 1.8 to 3.1 m. Vanilla
  collision is one box per step, each with the `stairs` material flag. A ramp without
  that flag makes the ped walk it as a slope.
- Stacked dogleg stairs: a closed spine wall between the two flights, from the floor to the next landing. Where one
  storey's half landing is deeper than the one below, raise the spine below to the underside of that landing.
  Otherwise it leaves a ledge and an open slot that read as a broken corner.
- Treads and landings in the floors' own wood or stone. A busy striped tread texture turns a landing into a dark mass.
- A handrail on the outer wall of every flight, 0.9 m above the nosings, on brackets about every 1.2 m. Put a
  balustrade round the drop at the top landing.
- Review each stair from every landing, looking up and down the flight, and from under each half landing. Builds go
  wrong at the corners where flights, spine and landings meet.

## Furniture

Place vanilla props as MLO entities in their room's `attachedObjects` (each entity in exactly one room or portal),
using the placement helpers in `fivem-prop-workflow`. Room entities store rotation inverted, like world CEntityDefs;
only the `CMloInstanceDef` placement is not inverted.

- **Ceiling fittings:** a vanilla lamp can carry its own lights (`<Lights>` in its exported ydr XML). The apartment
  downlight `apa_mp_h_ceiling_light_02` has 7, so a house full of them adds over a thousand light entities to the
  MLO's own lights. Light the rooms with the MLO's lights and dress the ceilings with light-free fittings, each
  topped 3 mm under the ceiling (z = ceiling − bbMax.z − 0.003). Examples: `v_med_cor_downlight` (0.33 m, flush),
  `ch_prop_ch_lamp_ceiling_03a` (0.73 × 1.47 m panel), `v_ind_v_recycle_lamp1` (1.65 m strip). A light with no ceiling
  over it (a stair's half landing) gets a wall lamp beside it: `ch_prop_ch_lamp_wall_01a` (0.42 × 0.20 m, light-free,
  back at local x 0, so heading 90 on a north wall).
- **Wall art:** `apa_mp_h_acc_artwalll_0N` (2.25 × 2.32 m), `apa_mp_h_acc_artwallm_0N` (1.37 × 1.36 m) and
  `apa_p_h_acc_artwalls_0N` (framed shirts) have their origin at the back centre and face −y. Hang each piece on a
  room's widest clear wall: 0.3 m from corners, 0.25 m from openings, and nothing within 0.5 m of the wall at the
  canvas's height (a sofa or headboard below it is fine). Use the large size only in big, high rooms.
- **Built-in pieces** (a bar, fitted units): a freestanding vanilla prop rarely fits a room (the biker clubhouse
  bar looked shabby mid-room). Build them as room geometry instead: a part that gives axis-aligned boxes with face
  letters, collision boxes and footprints (plain data, no bpy), turned onto the wall it stands against and fed into
  the room's mesh, UVs and collision. Keep doorways off its ends: a door that opens onto a bar's end feels wrong.
- **Signs and other artwork:** vanilla signage carries real store names. Build sign boards as built-in pieces, with
  the artwork as your own texture in the MLO's shared dictionary: a DXT1 dds with its mip chain, and a ytd `<Item>`
  written by hand (Name, Usage DIFFUSE, Width, Height, MipLevels, Format D3DFMT_DXT1, FileName); `mapscan xml2bin` and
  Alchemist take it. UVs span the whole image on each artwork face, with u along up x normal, so both faces of a hung
  board read the right way round. Hang boards about 2.6 m up on thin rods to the ceiling, and check that none covers an
  opening or runs into a prop.
- **Skirting:** a 10 cm × 1.5 cm white strip (`mh_v_solidwhite_d`, v_2_txd) round the walls, broken at every
  opening that reaches the floor. Furniture kept 2 cm off the walls clears it.
- **Flow:** a doorway check isn't enough. Render the view from 30 cm inside every doorway (eye height, looking in)
  and look at what you walk into: a table, armchair or counter end in the walking line, a wardrobe, jukebox or tall
  plant right beside the jamb. Put tall things at the far side, keep a clear walk between each pair of doors, and
  group seats to face whoever comes in.

## Toolchain

- **mapscan** (`fivem-prop-workflow`, `scripts/mapscan`): `find` / `export` / `tex` for vanilla props and textures,
  `near` for what a site already has, `xml2bin` / `bin2xml` (no game needed).
- Blender + Sollumz → CodeWalker XML → `mapscan xml2bin` → gen8 → Alchemist → gen9 in `stream_enhanced/`. Sollumz 2.8+
  can also write binaries directly (`gta5-sollumz.md`).
- Alchemist's bulk run has hung on a single file with no error: run it under a timeout, then convert any file
  missing from the output folder on its own.
- A collision GeometryBVH child holds at most 32767 primitives: Alchemist refuses more (error 1289,
  BOUND_GEOM_TOO_MANY_PRIMITIVES_FOR_BVH) and still writes the file, 0 bytes. Split big collision into children
  (one per level), and fail the build on any 0-byte output or "with errors" in Alchemist's log, not only on a count.
- Shells, floors and glass can be written straight to ydr XML from code (no Blender): copy the shader blocks
  (`default.sps`, `glass_env.sps`) and vertex layouts from an exported vanilla interior, UVs by face axis, and read
  the XML back for the preview renders so the writer itself is what you look at.
- A resource under `[maps]` has glob brackets in its path: `glob.glob` on it silently matches nothing. Wrap the
  folder in `glob.escape`.
- Keep `stream_enhanced`, the ytyp registration and `_manifest.ymf` consistent, and recheck dependencies whenever a
  name changes. Reopen the converted binaries to check room attachments, portal counts and sightlines: a Blender
  render or a ray test can't prove FiveM visibility.
- **Polymorph** (a free editor with a local API; [references/polymorph.md](references/polymorph.md), client
  `scripts/pm.py`): open a copy of the gen8 build output over the real street and screenshot it from any camera,
  import the MLO's ytyp to list its .ybn collision per material and room ID, or walk every room textured
  (`scripts/pm_embed.py` + `scripts/pm_walk.py`: import alone shows shared-dictionary textures white). It skips .ybn in MAP mode, draws vanilla
  interiors from the game archives whatever your overrides say, and its `gta.check` only covers scenes built in it:
  it shows you things, the offline checker stays the gate.
- Removing vanilla props round the site, interior-ytyp archetypes as dependencies, and shaders for custom pieces:
  `fivem-prop-workflow`.

## Offline checker

Diff the structure against vanilla v_epsilonism and a working custom MLO, then **cast rays at the collision**. Check:

- a floor under 5 points of every room, with the right room ID;
- the foot, landing, top and mid-flight of every stair;
- nothing solid across any portal;
- street doors open through the exterior and stock collision, in world space: rays along each from 0.5 m outside to
  1.2 m inside, no step up over 0.3 m for peds or 0.15 m for cars (garage doors);
- when stock collision was stripped, the outside ground against vanilla's: rays down on a grid round the site through
  every source together (stock, `hi@`, neighbours, exterior, MLO), peds and cars apart, flagged where the ground is
  gone or drops more than 15 cm.

A door leaf's own bound shows up as a lone sliver on one threshold ray: compare with both neighbours before calling
it a step. Also worth checking (each one has caught a real mistake):

- **Rooms inside the shell:** a ray from each room's centre to each corner must not cross the exterior's collision.
  Footprints measured off renders were up to 1 m too big, which puts the exterior wall inside the room as an invisible
  wall. Measure walls with collision rays.
- **Furniture:** every prop a known vanilla archetype (bbox from `mapscan find`), its rotated bbox inside its room, none
  in a 0.8 m zone in front of a door, nothing reaching 0.3 m above a window's sill within 0.5 m in front of it, no two
  floor-standing props overlapping (rugs exempt).
- **Windows:** glass collision in every window portal; window portals are exempt from the open-doorway checks.
- **Door gaps between two buildings:** a doorway through a party wall leaves a gap between the two rooms' walls, and
  the stock exterior's party wall runs through it (a black band across the opening in game). The room-volume test
  misses it: test each gap box too, and cut those faces out of the exterior.
- **Exterior faces poking into rooms:** vanilla frames reach 2–4 cm behind a facade and show through room walls as
  slivers. Test exterior face vertices against each room volume, and also faces crossing a room with no vertex inside.
- **Sky slivers round windows:** from points inside each room, rays at points along each opening's sides and head on
  the pane plane, skipping glass and back faces; a ray that reaches the sky after crossing the facade's street face
  from behind, more than 2 cm outside the opening, is a slot the player sees.

Blind DeepSeek reviews of four facade-cut builds (Vinewood walk-ins, 2026-12-17) each found something the builder's
own passing gates missed. Gate these too:

- **The `hi@` twin** (weapons and camera only) cut at every opening and across the room volume. When it's left whole,
  bullets stop at the "shoot-through" glass and the camera bumps into invisible walls inside the room. Three of four
  builds missed it.
- **Occluders** (the area's `*_occl*` ymaps: box occluders and occlude models) over the room or the openings get
  removed or split. If they're left, the room or the street seen through a window drops out.
- **World entities** (vanilla doors, plants, planters, props from the area's ymaps) inside the room or in the walk
  path. Cutting only their collision leaves a solid-looking hedge players walk through. A vanilla door at the porch
  you reuse has to go.
- **Glass and geometry gates read the index buffer**, not the vertex list. One window had vertices but no triangles,
  so no glass, and another was drawn twice (z-fighting).
- **The shipped files**, not only the source XML: the manifest's `itypDepArray` has every ytyp an entity needs (for
  example the door's `v_lev_doors` or `int_lev_des`), and the converted ybn keeps its material flags. `GLASS` is not a
  CodeWalker flag: use `FLAG_SEE_THROUGH, FLAG_SHOOT_THROUGH`.
- **Entity attachments:** the door goes in its portal's `attachedObjects`, the light fittings in their room's, never
  in limbo's.
- **A visible step or threshold has collision under it.**
- **DESIGN notes match the build that ships.**

## Symptoms → causes

| In game | Usual cause |
|---|---|
| Peds or cars fall through the floor | Composite flags empty, or a ybn not named in `physicsDictionary` / `physicsDictionaries` / the manifest `Interiors`. |
| Inside looks like outside (street through walls, exterior back faces) | Collision `room_id` 0 under your feet. |
| You walk or shoot straight through your own added wall, column or tower | Collision triangles are one-sided in game: yours face inward. Polygon outlines from shapely's `buffer(0)` are clockwise, so an extrusion made from them is inside out. `orient()` the outline first, assert each closed part's signed volume is positive, and make the offline rays ignore back faces. |
| A roof feature (tower, sign, deck) vanishes in test shots | A scripted fixed camera on an MLO's roof can count as inside the interior. Judge the roof with the normal player camera. |
| Built-ins or plants on an open roof vanish with the normal camera too | Limbo entities draw only while one of the MLO's portals is on screen. Put everything on an open roof in a plain world ymap, not in the MLO. |
| Invisible wall | Exterior or stock collision still covers the opening (check every child's flags, `hi@` included); a room footprint bigger than the shell (the exterior's wall is inside the room); embedded prop collision; a door with no swing room. |
| Walls or a whole group of props vanish as the camera turns | Wrong room attachment (they share one), portal winding or count, a missing portal chain to limbo, or an occluder. Test sightlines through two windows, and views facing away from every portal. |
| The street, buildings or garden behind your windows vanish as the camera turns | A world occluder box inside your building, another resource's copy of that occluder ymap winning, or a see-through pane without a portal (Rooms, portals, entity sets, timecycle). |
| A closed glass door shows plain sky | Portal flag 64 (Hide When Door Closed) on a glazed doorway. Keep it for solid doors and rollers only. |
| A bright line of sky under a closed outer door or roller, seen from inside | The outside model's sill isn't drawn through the portal: give the interior its own threshold up to the portal. |
| A floor flickers in jagged patches when the camera moves | A light's culling plane exactly level with the floor (Rooms, portals, entity sets, timecycle), or coplanar faces. |
| Players or objects flicker inside the MLO | Interior proxy order. An `INTERIOR_PROXY_ORDER_FILE` data file is the known fix (community docs: verify on your build). |
| Enhanced client crash near the MLO | > 127 geometries in a model, gen8 files in `stream_enhanced/`, or citizenfx/rfc#457: a custom MLO instance streamed from a resource ymap crashes Enhanced, and dropping its `DLC_ITYP_REQUEST` line stops the crash (open and triaged as of Oct 2026: check the current status). |
| Enhanced client crash the moment the MLO is created (on join or approach) | No `_manifest.ymf`, or one without the MLO's `Interiors` entry and both dependencies (File set). In one build five crashes in a row were a null write at the same address while creating the interior instance; adding the manifest ended them. Dumps: `%APPDATA%\FiveM for GTAV Enhanced\gta5enhanced\crashes`. |
| Enhanced client crash on spawn near an edited vanilla building | The building was re-exported through Blender: edit the file in place (Inside a vanilla building). |
| A thin line of sky or street at a door or along a cut | Portal as small as the hole, a raw cut edge, or a door stop that belongs to the exterior (Seeing through the cut). |
| Props missing | Archetype from an unloaded interior ytyp (add the itypDep), or a typo in the archetype name. |
| Some plants never show | `grass_batch` shader (many `h4_prop_grass_*`, `h4_prop_bush_ear/fern/mang/seagrape_*`): Enhanced doesn't draw it on a single prop. Alchemist drops those from a ymap ("Removing prop … uses batch shader") but says nothing for a ytyp: fail the build on both. They are not harmless: seven of them in a ymap crashed the client (`nvwgf2umx.dll`) when the map came into range a second time. |
| A player standing in a fire burns to death | `prop_beach_fire` and `ent_amb_beach_campfire` set players alight. `ent_amb_int_fireplace_sml` over plain logs (`prop_log_01` scaled) does no harm. |
| A step or short flight reads as a broken floor | A patterned floor texture carried over the treads hides their edges. Give treads a plain material. |
| After a short teleport between rooms the wrong room, or none, is drawn | The room changes when a portal is crossed. Test artefact: teleport to the street first, wait 2 s, then into the room. |
| Rain inside, under a glass roof | Glass does not stop rain: add an opaque up-facing sheet as a world entity (Rooms, portals, entity sets, timecycle). |
| Walking a staircase looks like walking a slope | Stair collision without the `stairs` flag (Stairs). |
| Magenta or black props in previews only | The texture lives in a shared ytd: `mapscan tex` it and load it for the preview (`gta5-sollumz.md`). |
| No collision on the pavement or road next to the building | Stock collision stripped by centroid with a margin: clip ground triangles instead (Inside a vanilla building). |
| An old door, boxes or a wall that isn't yours inside your rooms | A vanilla interior at the same spot, still placed by one of its `_milo_` ymap copies (Inside a vanilla building). |
| A garage or roller door has no prompt and never opens | Not registered with the DoorSystem at the leaf's world origin (Doors). |
| Ambient peds or cars spawn inside | Room flags lack Reduce Peds / Reduce Cars (96). |
| Windows are solid dark green, no view out | glass_env pane with vertex alpha 255: give it Rockstar's 25 inside / 101 outside (Real windows). |

## Fixing an existing MLO

1. Find the resource (PowerShell `-LiteralPath` for bracketed folders). Diff it against its latest build or staging
   copy: an old patch zip may hold only part of the map. Save a baseline outside the repo, including any blend you
   will change.
2. Reuse measured CodeWalker exports, layout data and existing builders. Record world origin, yaw, footprint, floor,
   openings, room IDs and portal winding. The HUD shows the player's position, not the camera's.
3. Keep working entrances and surrounding geometry, and diagnose before changing anything (Symptoms above). For moving
   panels and windows: separate player containment from interaction rays, check the dynamic object and the static
   collision in both states, throttle distant work, and clean up on resource stop.
4. Say "untested in-game" until someone has checked it in game.

## Packaging

Build into a fresh staging folder. Before packaging, re-diff the live resource against your baseline and keep anyone's
concurrent edits. Ship only the changed resource files (verify the contents byte for byte; no build scripts, backups
or agent files) plus a short in-game checklist. Map resources restart cleanly only on an empty server.

Ship full floor plans with the resource, in a `floorplans/` folder left out of `fxmanifest.lua` (never streamed to
players), redrawn by the build from the same layout data so they can't go stale. Draw one sheet per level: every
room with its size, area and ceiling height, doors, windows, outside doors, built-ins, signs, named furniture and
light symbols, beside a schedule of each room's contents, a key and a scale bar. Add an overview and a README table of
every room. The plans also catch layout mistakes the checker doesn't know about yet (shelving against a window).

## In-game test

`fivem-local-harness` skill: restart the server, rejoin, set a fixed time of day, teleport about 1 m above the floor,
aim, screenshot. Check at night too (emissives, timecycle), cross every threshold both ways, and rotate fully in each
room.

Before you hand back or call it done, run the `stop-check` skill (if installed): fix every checker finding, log error
and defect you saw, or list it as open with a reason and who decides.

## Publishing an MLO that edits vanilla buildings

A cut exterior, stripped collision, edited ymaps and copied textures are Rockstar's data: publish source only.

- Git-ignore the streamed folder and every export. List the needed game files **by name** in a json, and ship a
  `fetch.py` that pulls them with `mapscan` (`export`, `tex`, `find`, `prefix`) from the builder's own game.
- `prefix` matches the start of a file name: the heist copies of a block's ymaps are `hei_<name>`, so ask for both.
- Remove machine paths (tool defaults come from env vars) and private resource names; custom parts as a submodule.
- Before pushing: clone to an empty folder, follow your own README there and run the full build. This finds the
  game files your working copy has and the fetch list misses.
