"""Walk every room of an MLO imported into a running Polymorph (MODEL mode, after ImportMlo) and screenshot it.

usage: python -I pm_walk.py <outdir> [--only <room-name part>] [--eye 2.2] [--inset 0.8] [--fov 1.45]

Room boxes come from the scene's MloRoom objects (the ytyp's room bbMin/bbMax), so it works for any MLO. Each room is
shot from two opposite corners of its box, `inset` metres in, at `eye` metres above the box's bottom (a room box
usually starts below the floor: measure once and adjust), looking at the far corner. Only drawables and models are
shown (rooms, portals and collision hidden), with the side panels off.
Writes <outdir>/<room>_<k>.png (1000 px) and sheet_<n>.png contact sheets of 6 shots (needs Pillow).
"""
import json, math, os, sys
sys.dont_write_bytecode = True                              # no __pycache__ in the skill folder

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pm  # noqa: E402  (this folder's pm.py: Polymorph's client and the screenshot helper)

SETUP = r'''
import poly
from System import Single
app = poly.context.app
app.ShowPanel = False; app.ShowExplorer = False; app.ShowStats = False
for o in app.Scene.Objects:
    o.Hidden = str(o.GtaType) not in ("Drawable", "Model")
cam = app.Viewports[app.ActiveViewport].Camera
cam.Fov = Single(FOV); cam.Ortho = False
print("ok")
'''
CAM = r'''
import poly
from System import Single
from System.Numerics import Vector3
cam = poly.context.app.Viewports[poly.context.app.ActiveViewport].Camera
cam.Target = Vector3(TX, TY, TZ); cam.Distance = Single(DIST); cam.Yaw = Single(YAW); cam.Pitch = Single(PITCH)
print("ok")
'''


def opt(a, name, default):
    return type(default)(a[a.index(name) + 1]) if name in a else default


def run(p, code):
    r = p.run(code)
    if "ok" not in (r.get("Output") or ""): raise RuntimeError(r.get("Error") or r)


def main(a):
    out, only = a[0], opt(a, "--only", "")
    eye, inset, fov = opt(a, "--eye", 2.2), opt(a, "--inset", 0.8), opt(a, "--fov", 1.45)
    os.makedirs(out, exist_ok=True)
    p = pm.pm.Polymorph()
    run(p, SETUP.replace("FOV", str(fov)))
    shots = []
    for room in p.call("scene.list", type="MloRoom"):
        if only not in room["name"] or room["name"] == "limbo": continue
        (x0, y0, z0), (x1, y1, _) = p.call("object.get", id=room["id"])["bounds"]
        z = z0 + eye
        for k, (ex, ey, tx, ty) in enumerate([(x0 + inset, y0 + inset, x1 - inset, y1 - inset),
                                              (x1 - inset, y1 - inset, x0 + inset, y0 + inset)]):
            tz = z - 0.6
            dx, dy, dz = ex - tx, ey - ty, z - tz
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            code = CAM
            for key, v in dict(TX=tx, TY=ty, TZ=tz, DIST=dist, YAW=math.atan2(dy, dx), PITCH=math.asin(dz / dist)).items():
                code = code.replace(key, f"{v:.4f}")
            run(p, code)
            path = os.path.join(out, f"{room['name']}_{k}.png")
            pm.main(["shot", path, "1000", "2.5"])
            shots.append(path)
    json.dump(shots, open(os.path.join(out, "shots.json"), "w"))
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return
    for n in range(0, len(shots), 6):
        ims = [Image.open(s).convert("RGB") for s in shots[n:n + 6]]
        w, h = ims[0].size
        sheet = Image.new("RGB", (w * 2, h * 3), "white")
        for i, (im, s) in enumerate(zip(ims, shots[n:n + 6])):
            sheet.paste(im.resize((w, h)), ((i % 2) * w, (i // 2) * h))
            ImageDraw.Draw(sheet).text(((i % 2) * w + 6, (i // 2) * h + 6), os.path.basename(s)[:-4], fill="red")
        sheet.save(os.path.join(out, f"sheet_{n // 6}.png"))


if __name__ == "__main__":
    main(sys.argv[1:])
