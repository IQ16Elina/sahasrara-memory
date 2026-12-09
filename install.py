#!/usr/bin/env python3
"""Materialise cordis.patch.yml for the local machine.

Usage:
  python install.py [--plugin-dir DIR] [--python PATH] [--out FILE] [--check]

Finds Python automatically (sys.executable by default), derives the workspace as the plugin's parent,
and writes cordis.patch.yml next to the plugin unless --out is given.
--check verifies the referenced files exist and prints the resolved config without writing.
"""
import argparse, os, sys, re, json

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin-dir", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--workspace", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    plugin = os.path.abspath(a.plugin_dir)
    workspace = os.path.abspath(a.workspace) if a.workspace else os.path.dirname(plugin)
    tpl_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cordis.patch.portable.yml")
    if not os.path.exists(tpl_path):
        print("missing template:", tpl_path); return 1
    tpl = open(tpl_path, encoding="utf-8").read()
    out = (tpl.replace("{{PYTHON}}", a.python.replace("\\", "/"))
              .replace("{{PLUGIN_DIR}}", plugin.replace("\\", "/"))
              .replace("{{WORKSPACE}}", workspace.replace("\\", "/")))
    problems = []
    if not os.path.exists(a.python): problems.append(f"python not found: {a.python}")
    srv = os.path.join(plugin, "server", "sahasrara_mcp_server.py")
    if not os.path.exists(srv): problems.append(f"server not found: {srv}")
    if not os.path.isdir(workspace): problems.append(f"workspace not found: {workspace}")
    print(json.dumps({"python": a.python, "plugin": plugin, "workspace": workspace,
                      "server": srv, "problems": problems}, indent=1))
    if problems: return 1
    if a.check: print("CHECK OK (nothing written)"); return 0
    dest = a.out or os.path.join(plugin, "cordis.patch.yml")
    open(dest, "w", encoding="utf-8").write(out)
    print("wrote", dest); return 0

if __name__ == "__main__":
    sys.exit(main())
