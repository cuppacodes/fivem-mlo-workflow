"""Drive a running Polymorph (molossen/polymorph) through its local JSON-RPC API.

usage:
  python -I pm.py call <method> [json-params] [--out file.json]   one RPC method; prints the result (truncated), --out keeps all of it
  python -I pm.py run <script.py>                                 run a Python file INSIDE Polymorph (script.run): prints output / error
  python -I pm.py shot <out.png> [maxW=1400] [wait_s=0]           screenshot of the app window, scaled to maxW
  python -I pm.py methods                                         list the API methods

The token is read from %APPDATA%\\Polymorph\\api.json by Polymorph's own client; it is never printed.
"""
import json, os, sys, time

ROOT = os.environ.get("POLYMORPH_HOME") or os.path.join(os.environ["LOCALAPPDATA"], "Programs", "Polymorph")
sys.path.insert(0, os.path.join(ROOT, "python"))
import polymorph as pm  # noqa: E402  (Polymorph's stdlib-only client)


def main(a):
    p = pm.Polymorph()
    if a[0] == "methods":
        for m in p.methods():
            print(m.get("name"), "-", m.get("description", "")[:100])
    elif a[0] == "call":
        out = a[a.index("--out") + 1] if "--out" in a else None
        params = json.loads(a[2]) if len(a) > 2 and not a[2].startswith("--") else {}
        r = json.dumps(p.call(a[1], **params))
        if out: open(out, "w", encoding="utf-8").write(r)
        print(r[:4000] + (" ...(truncated, use --out)" if len(r) > 4000 else ""))
    elif a[0] == "run":
        r = p.run(open(a[1], encoding="utf-8").read())
        print(r.get("Output") or r.get("output") or "", r.get("Error") or r.get("error") or "")
    elif a[0] == "shot":
        out = os.path.abspath(a[1]); maxw = int(a[2]) if len(a) > 2 else 1400
        time.sleep(float(a[3]) if len(a) > 3 else 0)
        full = out + ".full.png"
        if os.path.exists(full): os.remove(full)
        p.call("view.screenshot", path=full)            # returns before the PNG exists: poll for it
        for _ in range(60):
            if os.path.exists(full) and os.path.getsize(full) > 0: break
            time.sleep(0.5)
        time.sleep(1.0)
        from PIL import Image
        im = Image.open(full).convert("RGB")
        im.resize((maxw, int(maxw * im.size[1] / im.size[0]))).save(out)
        os.remove(full)
        print("shot", out)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:] or ["?"])
