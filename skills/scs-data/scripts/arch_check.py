#!/usr/bin/env python3
"""Static architecture check for step 0.5 (SCS + data separation).
Usage: python3 arch_check.py --dir <game-dir>
Reports warnings only, never blocks (exit 0). Exit 2 only if the dir is missing.
Checks:
  1. possible cross-module direct references: get_node / find / getComponent /
     getChildByName (Godot / Unity / Cocos). Static check cannot tell own-child
     access (allowed) from cross-module access (banned) — flagged as
     "check manually", not a proven violation.
  2. anonymous magic numbers in logic files (numbers assigned in code, outside
     const / @export / config files).
  3. a single giant config file (one config holding everything).
  4. a save with no version field.
  5. scene / prefab count over 6 (SCS scope). Scenes are .tscn (Godot),
     .unity (Unity), .fire (Cocos main scenes); prefabs are .prefab.
     Both count toward the 6 — a Cocos project with 10 .fire scenes
     must warn, a project with 7 prefabs must also warn.
"""
import argparse, json, os, re, sys

SKIP_DIRS = {".git", "node_modules", "dist", "__pycache__", ".godot", "Library", "Temp"}
LOGIC_EXTS = {".gd", ".cs", ".ts", ".js"}
CONFIG_NAMES = ("config", "balance", "settings")

CROSS_PATTERNS = [
    # Static check cannot tell own-child access (allowed) from cross-module
    # access (banned) — these are "check manually", not proven violations.
    (r"\bget_node\s*\(", "get_node — check manually: allowed for own children, use signals/events across modules"),
    (r"\bget_parent\s*\(\s*\)\s*\.\s*get_node\s*\(", "get_node via parent — check manually: use signals/events across modules"),
    (r"\b\.find\s*\(\s*['\"]", "find() — check manually: use signals/events across modules"),
    (r"\bgetComponent\s*\(", "getComponent — check manually: use signals/events across modules"),
    (r"\bGetComponent\s*<", "GetComponent — check manually: use signals/events across modules"),
    (r"\bGameObject\.Find\s*\(", "GameObject.Find — check manually: use signals/events across modules"),
    (r"\bgetChildByName\s*\(", "getChildByName — check manually: use signals/events across modules"),
    (r"\btransform\.Find\s*\(", "transform.Find — check manually: use signals/events across modules"),
]

# e.g. speed = 300, hp = 100, velocity.x = -500 — but not const / @export / == / >=
MAGIC_RE = re.compile(r"(?<![=!<>])=\s*(-?\d+\.?\d*)\b")


def is_config_path(path):
    low = path.lower()
    return ("config" in low or low.endswith((".json", ".tres", ".asset", ".csv")))


def walk_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            yield os.path.join(dirpath, name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    args = ap.parse_args()
    root = args.dir
    if not os.path.isdir(root):
        print(json.dumps({"dir": root, "error": "directory not found"}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)

    warnings = []
    config_files = []
    scene_files = []
    has_save_code = False
    has_version = False

    for path in walk_files(root):
        rel = os.path.relpath(path, root)
        try:
            with open(path, encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
        except OSError:
            continue
        low = rel.lower()
        if any(k in low for k in CONFIG_NAMES) and low.endswith((".gd", ".json", ".tres", ".asset", ".cs", ".ts", ".js")):
            config_files.append((rel, len(lines)))
        if low.endswith((".tscn", ".prefab", ".unity", ".fire")):
            scene_files.append(rel)
        text = "".join(lines)
        if re.search(r"\b(save|Save|localStorage|ConfigFile|PlayerPrefs|setStorageSync)\b", text):
            has_save_code = True
        if re.search(r"""['"]version['"]\s*[:=]""", text) or re.search(r"\bversion\s*[:=]\s*\d+", text):
            has_version = True

        _, ext = os.path.splitext(path)
        if ext not in LOGIC_EXTS or is_config_path(path):
            continue
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", "//")):
                continue
            for pat, msg in CROSS_PATTERNS:
                if re.search(pat, line):
                    warnings.append({"file": rel, "line": i, "kind": "cross_reference", "message": msg})
                    break
            if "const " in line or "static readonly" in line or "@export" in line or "[SerializeField]" in line or "@property" in line:
                continue
            m = MAGIC_RE.search(line)
            if m:
                try:
                    val = float(m.group(1))
                except ValueError:
                    continue
                if val in (0, 1, -1):
                    continue
                warnings.append({"file": rel, "line": i, "kind": "magic_number",
                                 "message": f"anonymous number {m.group(1)} in logic — move it to config or a named const"})

    if len(config_files) == 1 and config_files[0][1] > 80:
        warnings.append({"file": config_files[0][0], "line": 1, "kind": "giant_config",
                         "message": f"single config file with {config_files[0][1]} lines — split by player / enemy / level"})
    if len(scene_files) > 6:
        warnings.append({"file": "", "line": 0, "kind": "scene_count",
                         "message": f"{len(scene_files)} scenes/prefabs — SCS scope is 6 or fewer, split or merge"})
    if has_save_code and not has_version:
        warnings.append({"file": "", "line": 0, "kind": "save_no_version",
                         "message": "save code found but no version field — add a version to the save from day one, with migration on load"})

    # Deduplicate, cap output so a messy repo does not flood the agent.
    seen = set()
    uniq = []
    for w in warnings:
        key = (w["file"], w["line"], w["kind"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(w)
    print(json.dumps({"dir": root, "warnings": uniq[:50], "total_warnings": len(uniq),
                      "config_files": [c[0] for c in config_files]}, indent=2, ensure_ascii=False))
    sys.exit(0)


if __name__ == "__main__":
    main()
