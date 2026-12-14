"""Review copies of an MLO's drawables with their shared textures embedded, so Polymorph shows them textured.

usage: python -I pm_embed.py <ydr xml dir> <shared .ytd.xml> <out dir>
then:  mapscan xml2bin <out dir> <Polymorph import folder>      (overwrites the drawables there; nothing else changes)

Polymorph's ImportMlo (MODEL mode) reads only the textures embedded in each .ydr. An MLO whose drawables name one
shared dictionary (the archetypes' textureDictionary, Sollumz `embedded = False`) imports white, although the game
textures it. This copies every CodeWalker `<name>.ydr.xml` that uses a texture of the shared dictionary, adds a
`<TextureDictionary>` with the textures its shaders name, and puts their .dds in `<out dir>/<name>/` (the CodeWalker
layout xml2bin reads). Drawables that already embed textures are skipped. Never ship these copies.
"""
import os, re, shutil, sys


def main(xml_dir, ytd_xml, out):
    txd = open(ytd_xml, encoding="utf-8").read()
    items = {re.search(r"<Name>(.*?)</Name>", it).group(1): it for it in re.findall(r"<Item>.*?</Item>", txd, re.S)}
    dds = os.path.join(os.path.dirname(ytd_xml), os.path.basename(ytd_xml).split(".")[0])
    os.makedirs(out, exist_ok=True)
    n = 0
    for f in sorted(os.listdir(xml_dir)):
        if not f.endswith(".ydr.xml"): continue
        x = open(os.path.join(xml_dir, f), encoding="utf-8").read()
        if "<TextureDictionary" in x: continue
        used = sorted(set(re.findall(r"<Name>(.*?)</Name>", x)) & set(items))
        if not used: continue
        block = "<TextureDictionary>\n" + "\n".join(items[t] for t in used) + "\n</TextureDictionary>\n"
        x = re.sub(r"(<ShaderGroup>\s*)", lambda m: m.group(1) + block, x, count=1)
        open(os.path.join(out, f), "w", encoding="utf-8", newline="").write(x)
        tdir = os.path.join(out, f[:-len(".ydr.xml")])
        os.makedirs(tdir, exist_ok=True)
        for t in used: shutil.copy(os.path.join(dds, t + ".dds"), tdir)
        n += 1
    print(f"{n} drawables with embedded textures in {out}")
    return n


if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit(__doc__)
    assert main(*sys.argv[1:]), "no drawable uses the shared dictionary"
