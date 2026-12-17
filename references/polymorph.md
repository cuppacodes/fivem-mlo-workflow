# Polymorph

Polymorph 2.x (Molo Modding, github.com/molossen/polymorph) is a Windows D3D11 editor: Blender-like modelling plus
GTA V import/export, a MAP mode that streams the real game world from the GTA install, an MLO room builder, and a
scripting API. Free, closed licence: use it as a tool; never copy its code, decompile it or redistribute it.

Use it alongside the build's own checker, not instead of it (When to use it, at the end). `../scripts/pm.py` is the
shell client used below, `pm_embed.py` and `pm_walk.py` the textured room walk; the API reference is at the end of
this file.

## Install and connect

- Release `Polymorph-Setup-<ver>.exe` from the repo's GitHub releases; check its SHA-256 against the release notes
  before running it. It installs per user to `%LOCALAPPDATA%\Programs\Polymorph` (python/ holds the client and MCP).
- The API runs while the app is open: 127.0.0.1, port and token in `%APPDATA%\Polymorph\api.json` (`X-Polymorph-Token`
  header). Never print the token. Settings: `%APPDATA%\Polymorph\settings.json`; edit it only while the app is closed
  (the app writes it on exit).
- `GtaFolder` in settings must point at a GTA install before MAP mode shows anything. A legacy install (GTA5.exe) works
  with gen8 files; GTA5_Enhanced.exe is detected as gen9, but loading loose gen9 (stream_enhanced) files is untested.
  For a GTA V Enhanced server, point it at the build's gen8 output (before Alchemist) instead.
- MCP (optional): `claude mcp add polymorph -- python "<install>/python/polymorph_mcp.py"`; tools appear only while
  the app runs (`view_screenshot` returns the image). The shell client below does the same without a restart.

```
python -I <skill>/scripts/pm.py methods                         # what the running version offers
python -I <skill>/scripts/pm.py call app.info
python -I <skill>/scripts/pm.py call scene.list '{"type":"Collision"}' --out list.json
python -I <skill>/scripts/pm.py run myscript.py                 # Python inside the app (import poly is preset)
python -I <skill>/scripts/pm.py shot out.png 1400 2             # wait 2 s, screenshot, scale to 1400 px wide
```

## Safety

- **Work on a copy.** Point Polymorph at a scratch copy of the stream folder, never at the live resource: MAP-mode
  Ctrl+S / `SaveMaps` writes ymaps and ytyps back in place, and its CodeWalker fork rewrites them in its own format.
- Never call `gta.export`, `gta.fix_all` (converts DDS files in place) or `scene.save` into a resource folder.
- Quit with `call app.quit '{"discard": true}'`. Without `discard` it tried to save a dirty "Untitled" scene and hung;
  then `Stop-Process -Name Polymorph`.
- It takes over nothing outside its window, but avoid giving it keyboard focus while scripting (shortcuts act on the
  live editor). Modal dialogs block the API (calls return 504 "busy" after 120 s).

## In-app Python gotchas

- `script.run` code runs with `poly`'s helpers as globals: **`set`, `get` and `invoke` shadow the builtins**
  (`set()` raised "missing 'member' and 'value'"). Use dicts, or `builtins.set`.
- `poly.context.app` is the EditorApp: public members work directly (`app.SetMapMode(True)`, `app.Viewports`). Private
  ones go through `poly.invoke("Name", args...)` / `poly.get("field")`. Discover names with `print(poly.members("Map"))`.
- `poly.get` throws when the value is null; `poly.set` needs the exact CLR type (`System.Single(22)` for a float).
- Write in-app scripts with the Write tool, not shell heredocs or Python string literals (backslash escapes break).
- Each `script.run` is one undo step and snapshots the scene first: slow when MAP mode has thousands of objects.

## Camera and screenshots

```python
import poly, math
from System.Numerics import Vector3
app = poly.context.app
cam = app.Viewports[app.ActiveViewport].Camera   # orbit camera: Target, Distance, Yaw, Pitch (radians), Ortho
cam.Ortho = False
cam.Target = Vector3(x, y, z)       # world metres, Z up (MODEL mode: the MLO's local space)
cam.Distance = 8.0                  # the eye sits at Target + (cos p cos y, cos p sin y, sin p) * Distance
cam.Yaw = math.radians(heading) + math.pi    # to LOOK along heading (atan2(dy, dx))
cam.Pitch = 0.3                     # > 0 = eye above, looking down
```

Then `pm.py shot`. `view.screenshot` captures the whole window (panels too) and is written a frame later; give
textures a few seconds to stream (`shot out.png 1400 3`). `app.GoTo(Vector3)` jumps to a point at distance 70.

## View a map resource in its world (MAP mode)

```python
import poly
app = poly.context.app
app.OpenStreamFolder(r"C:\scratch\copy_of_stream")   # enters MAP mode, loads every .ymap/.ytyp/.ydr/.ytd in it
print(poly.get("status"))                           # "<n> .ymap, <n> .ytyp (<n> interior(s)), <n> model file(s)"
```

- If the folder has a `stream` subfolder it silently opens that instead: pass the exact folder.
- Interiors of the folder's ytyps open at once; game interiors only within 90 m of the camera; HD only at
  `Distance <= 600`. Keep Distance 8-25 inside a building.
- **Not loaded in MAP mode:** `.ybn` (no collision at all), `.ymf`, entity-set entities, room/portal outlines.
- Observed: a vanilla interior stayed drawn even with its `_milo_` ymap overridden by an emptied copy in the folder.
  MAP mode's world comes from the game archives; do not use it to judge whether an override works in game.
- Observed: a re-streamed vanilla exterior (same-name `.ydr` with a window and door cut, in the folder) was still
  drawn from the archives, uncut; `scene.list` with its name returned nothing. Judge facade cuts in a Blender render
  of the edited XML (backface culling on), and use MAP mode for the street around them. The building's separate
  `_dtl` detail models (shutters, railings, trims) also sit in the opening: cut or re-stream those too.
- Time and weather: `app.Hour = System.Single(22)`; `app.Settings.MapWeather = "Rain"` (live only; `Settings.Save()`
  persists, so don't).
- Close without saving: `poly.invoke("CloseStreamFolder")`, then `app.SetMapMode(False)`.
- Play mode (`app.StartPlay()` / `StopPlay()`) walks on the **render meshes**, not the ybn: it cannot find a
  collision-only bug.

## See an MLO's real collision (MODEL mode)

```python
import poly
app = poly.context.app
poly.invoke("CloseStreamFolder"); app.SetMapMode(False); poly.call("scene.new")
app.ImportMlo(r"C:\scratch\mlo_copy\my_int.ytyp")   # drawables, ytd and ybn next to it
```

- Rooms become `MloRoom` boxes, portals `Portal` quads, entities `Model`/`Drawable` (game props come from the GTA
  install, so their own collision appears too), and the `.ybn` becomes `Collision` objects named
  `<ybn>_<material>_room<N>`: one per material and room ID. That makes a wrong or missing room ID easy to list:
  `pm.py call scene.list '{"type":"Collision"}' --out c.json`, then group by the `roomN` suffix; `mesh.get` returns
  the triangles.
- **Only the first `CMloArchetypeDef` of a ytyp is imported.** For a ytyp with several MLOs, write a copy of the ytyp
  XML without the others (parse it with an XML parser; regexes trip on the nested `<Item type=...>`), xml2bin it into
  the scratch folder, and import that.
- The ybn was imported three times (three identical `CollisionGroup`s); hide the duplicates by name.
- A small "Imported MLO" popup stays on screen until clicked; it does not block the API.
- To show only what you want: set `o.Hidden` per object in `app.Scene.Objects` (`str(o.GtaType)` is `Collision`,
  `CollisionGroup`, `Drawable`, `Model`, `MloRoom`, `Portal`). Translucent collision layered over itself is hard to
  read in a picture: filter to one room, and measure with your own ray-cast audit for numbers.

## Walk every room, textured (MODEL mode)

ImportMlo reads only the textures embedded in each `.ydr`. Drawables that name a shared dictionary (the archetype's
`textureDictionary`, Sollumz `embedded = False`: the usual MLO setup) come in white although the game textures them;
a texture shows only where another imported model happens to embed one of the same name, which makes a half-white
room look like a texture bug. Vanilla props come textured from the GTA install. For a review:

1. Copy the build's gen8 binaries (before Alchemist) to a scratch folder (for a ytyp with several MLOs, the one-MLO
   ytyp copy above).
2. `python -I <skill>/scripts/pm_embed.py <ydr xml dir> <shared .ytd.xml> <scratch>/embed_xml`, then
   `mapscan xml2bin <scratch>/embed_xml <scratch>`: review-only drawables with their textures embedded, written over
   the copies. Never ship them.
3. `ImportMlo`, then `python -I <skill>/scripts/pm_walk.py <shots dir>`: two opposite-corner shots of every room at
   eye height plus contact sheets of six. `--only <part>` for one room; adjust `--eye` (metres above the room box's
   bottom) if the shots sit in the floor or the ceiling.

Read every sheet: wrong door or furniture models (a door's name says little: look at its textures), props floating
or buried, the same room furnished twice, cameras blocked by furniture (a cramped spot in game too), windows and
mirrors that read wrong.

## GTA checker

`gta.check` checks a scene authored in Polymorph (shell in limbo, closed inward rooms, overlaps, names, vertex colours,
DDS size and mips). It does not read ybn room IDs, portal flags, entity sets, `_manifest.ymf` or archetype
dependencies, so it cannot certify an MLO built elsewhere: keep the build's own offline checker
([SKILL.md](../SKILL.md), Offline checker).

## When to use it, when not

| Need | Use |
|---|---|
| A look at a resource in its real street, without starting FiveM | MAP mode + camera + `shot` |
| Which room ID each collision piece carries, as a picture | ImportMlo + `scene.list` |
| Every room's furniture, doors and look, before a game test | the textured walk (`pm_embed.py` + `pm_walk.py`) |
| Whether peds/cars collide, floors under every room, doors clear | your own ray audit on the ybn XML ([SKILL.md](../SKILL.md), Offline checker) |
| The truth in game (overrides, gen9, door physics, lighting) | the game (`fivem-local-harness`) |
| Photo-real render of a Polymorph scene | `render.photo` (needs Blender installed; output in `Pictures\Polymorph`) |

## API reference (2.2.2)

From the repo source (`MoloMax/Editor/EditorApp.Api.cs`, `ApiServer.cs`, `python/inapp/poly.py`). `GET /api` lists
methods; `POST /rpc` `{"method": ..., "params": {...}}` returns `{"result": ...}` or HTTP 4xx/5xx `{"error": ...}`.
Calls run on the UI thread between frames. A minimised window still answers but draws no frame, so screenshots wait
for a visible window. Objects are referred to by `id` or `name`; neither = the active object. Everything acts on the
current mode's scene (in MAP mode, the streamed world).

| Method | Params | Notes |
|---|---|---|
| app.info | | version, file, dirty, object count, selection; `mode` is the edit sub-level, not MODEL/MAP (read `poly.get("MapMode")`) |
| app.quit | discard | without `discard` a scene with a file is saved first |
| scene.list | filter, type | type: Drawable, Model, Collision, CollisionGroup, MloRoom, Portal, Light. Always filter in MAP mode |
| scene.new / open / save / undo / redo | path | `save` writes .mmx only (MAP: the "map work" file), never the stream folder |
| script.run | code | Python 3.12 inside the app; returns output, result (last expression), error, ms |
| script.run_cs | code | C# (Roslyn) with `app`, `scene`, `Find`, `Call`, `Invoke/Get/Set/Members`, `print`: easier for loops and private nested types |
| object.get | id/name | info + world `bounds`, `gta` settings (Role, ModelName, CollisionMaterial, RoomIdOverride, EntitySet, RoomFlags, PortalFlags), materials |
| object.create / create_mesh / set / delete / duplicate / make_unique / instances | | `set` takes rename, position, rotation (deg), scale, hidden, frozen, folder, parent, type, gta{} |
| selection.get / set | ids | |
| modifier.*, uv.unwrap | | modelling only |
| mesh.get | id/name, evaluated, uv | flat verts + faces + materials; refuses > 300k verts |
| gta.check / gta.fix_all | | checker (above); fix_all rewrites DDS files on disk |
| gta.settings / gta.export | set{} / folder | export writes a resource: never at a live one |
| render.photo / render.status | quality 0-2, light 0-4, size 0-3, brightness | Cycles render through a headless Blender of the visible scene meshes |
| view.frame / view.screenshot | path | screenshot is asynchronous: poll for the PNG |
| splat.* | | Gaussian-splat block-out tools |

In-app `poly` module: `context` (`.app`, `.scene`, `.selected`, `.active`), `find`, `find_all`, `objects`, `create`,
`delete`, `select`, `import_file(path)`, `frame`, `photo_render`, `call(method, **args)` (any RPC method in-process),
and the reflection hatch `members(text)` (returns a string), `invoke(name, *args)`, `get(name)`, `set(name, value)`.

EditorApp members worth knowing (public unless marked):

| Member | Use |
|---|---|
| `SetMapMode(bool)`, `MapMode` | switch MODEL / MAP (each keeps its own scene) |
| `OpenStreamFolder(dir)`, `CloseStreamFolder()` (private) | load / drop a resource's stream folder |
| `ImportMlo(ytypPath)` | MODEL: rooms, portals, entities, entity sets and the ybn beside it |
| `GoTo(Vector3)`, `Viewports[ActiveViewport].Camera` | camera (Target, Distance, Yaw, Pitch, Fov, Ortho; Eye/Forward read-only) |
| `Hour` (float), `Settings.MapWeather`, `Settings.MapNightLights`, `InteriorLight` | look |
| `ShowNavMesh`, `ShowOccluders`, `ShowCarSpots`, `MapLevelOn[]` | layers (navmesh and occluders are the game's, not yours) |
| `StartPlay()`, `StopPlay()`, `PlayOn` | walk the map on render meshes (eye 1.62 m, radius 0.32 m, step 0.45 m) |
| `ShowPanel`, `ShowExplorer`, `ShowStats`, `Maximized` | hide panels for cleaner screenshots |

Settings (`settings.json`): `GtaFolder`, `GtaKey` (cached archive key, leave alone), `Map*` look and distance
options, `ApiEnabled` / `ApiPort`, `RenderEngine` (blender.exe; empty = newest in Program Files). The mapcache
(extracted models, the ymap index built on first MAP use, minutes) is in `%LOCALAPPDATA%\Polymorph\mapcache`.

Self-tests run as a separate windowed process, `Polymorph.exe --selftest <outdir> [gtaFolder] [ydr] [ytyp]`, with
`POLYMORPH_ST_ONLY` to pick tests (e.g. `STREAM TEX DIAG` with `POLYMORPH_STREAM_DIR` lists textures a stream folder
fails to find). They use their own settings folder and cannot be started from the API.
