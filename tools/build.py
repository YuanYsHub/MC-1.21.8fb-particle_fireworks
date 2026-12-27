#!/usr/bin/env python3
"""生成数据包: python3 tools/build.py  (改版本号只改 VERSION)"""
import importlib, json, pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "styles")]
sys.dont_write_bytecode = True

VERSION = "1.12.4"
NS = "hanabi_demo_" + VERSION

ACB = "hanabi_acb_demo_" + VERSION

def write(path, lines, ns=NS):
    f = ROOT / "data" / ns / "function" / (path + ".mcfunction")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")

def main():
    shutil.rmtree(ROOT / "data", ignore_errors=True)
    (ROOT / "pack.mcmeta").write_text(json.dumps(
        {"pack": {"description": "Hanabi taikai " + NS, "pack_format": 81}}) + "\n")
    styles = {p.stem: importlib.import_module(p.stem) for p in sorted((ROOT / "tools/styles").glob("*.py"))}
    for key, m in styles.items():
        write("hanabi/" + key, ["# " + m.NAME] + m.shell("xh:one." + key, (0, 0, 0), 0))
        if hasattr(m, "acb"):
            write("hanabi/" + key, ["# " + m.NAME + " (AnotherColorBlock)"] + m.acb(), ACB)
    write("stop", ["particleex clearparticle"], ACB)
    write("stop", ["schedule clear %s:show/loop" % NS, "pdraw particle delete emitter xh:*", "kill @e[type=minecraft:marker,tag=xh_center]"])
    if (ROOT / "tools/show.py").exists():
        importlib.import_module("show").build(NS, styles, write)

if __name__ == "__main__":
    main()
