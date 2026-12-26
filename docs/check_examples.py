#!/usr/bin/env python3
"""Compare the tables, blocks and numbers of the pages with the source.

Reads the source as an AST and as TOML. It does not import the package.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

errors = []


def compare(what, documented, source):
    print(f"compared: {what}: {documented!r}")
    if documented != source:
        errors.append(f"{what}: the page has {documented!r}, the source gives {source!r}")


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def rows(text, header):
    """Cells of the rows of the table that starts with the `header` line."""
    lines = text.split(header, 1)[1].lstrip("\n").splitlines()[1:]
    out = []
    for line in lines:
        if not line.startswith("|"):
            break
        out.append([cell.strip().strip("`") for cell in line.strip("|").split("|")])
    return out


tree = ast.parse(read("ovos_vad_plugin_webrtcvad/__init__.py"))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "WebRTCVAD")
methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
init = methods["__init__"]

defaults = {}
for node in ast.walk(init):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        key, value = (ast.literal_eval(a) for a in node.args)
        defaults[key] = value

entry_points = tomllib.loads(read("pyproject.toml"))["project"]["entry-points"]["opm.VAD"]
(entry_name, target), = entry_points.items()
compare("entry point class", target.split(":")[1], cls.name)

readme = read("README.md")
block = json.loads(re.search(r"```json\n(.*?)```", readme, re.S).group(1))["listener"]["VAD"]
compare("module in the README block", block["module"], entry_name)
compare("keys in the README block", block.get(entry_name), defaults)
table = {r[0]: json.loads(r[1]) for r in rows(readme, "| Key | Default | Effect |")}
compare("README key table", table, defaults)

# the two comparisons that the pages describe as "exceed thresh x window size"
tests = {ast.unparse(n) for n in ast.walk(methods["is_silence"]) if isinstance(n, ast.Compare)}
for name in ("num_voiced", "num_unvoiced"):
    expr = f"{name} > self.thresh * self.ring_buffer.maxlen"
    compare(f"state test {name}", expr, expr if expr in tests else None)

rate = 16000  # default of listener.sample_rate, set in ovos-plugin-manager
frame_ms = defaults["frame_duration_ms"]
window = int(defaults["padding_duration_ms"] / frame_ms)


def frames_needed(thresh):
    return next(n for n in range(window + 2) if n > thresh * window)


needed = frames_needed(defaults["thresh"])
how = read("docs/how-it-works.md")
same = re.search(r"a `thresh` of ([\d.]+) gives the same delay as (\d+\.\d+)", how)
compare("default thresh in the step example", float(same.group(2)), defaults["thresh"])
compare(f"frames for thresh {same.group(1)}", frames_needed(float(same.group(1))), needed)
full = re.search(r"A `thresh` of ([\d.]+) needs all (\d+) frames", how)
compare(f"frames for thresh {full.group(1)}",
        (int(full.group(2)), frames_needed(float(full.group(1)))), (window, window))
values = {r[0]: r[1] for r in rows(how, "| Quantity | Value |")}
compare("how-it-works value table", values, {
    "Frame size": f"{int(rate * (frame_ms / 1000.0) * 2)} bytes",
    "Window size": f"{window} frames",
    "Frames of one class that change the state": f"{needed} frames",
    "Shortest time to change the state": f"{needed * frame_ms} ms",
})
found = re.search(r"needs (\d+) speech frames in a window of (\d+) frames: (\d+) ms",
                  read("docs/index.md"))
compare("index headline", tuple(int(g) for g in found.groups()),
        (needed, window, needed * frame_ms))

# extract_speech: the base class applies the same window a second time
lost = 2 * (needed - 1) - (window - 1)
tail = 2 * needed - 1
compare("speech lost at the start (ms)",
        int(re.search(r"result starts (\d+) ms after", how).group(1)), lost * frame_ms)
compare("non-speech that extract_speech needs (ms)",
        int(re.search(r"needs (\d+) ms of non-speech", how).group(1)), tail * frame_ms)

args = init.args.args[1:]
signature = ", ".join(f"{a.arg}={ast.literal_eval(d)}" for a, d in zip(args, init.args.defaults))
python_page = read("docs/python.md")
compare("class signature", re.search(r"`WebRTCVAD\((.*?)\)`", python_page).group(1), signature)

own = set(methods) | {t.attr for n in ast.walk(init) if isinstance(n, ast.Assign)
                      for t in n.targets if isinstance(t, ast.Attribute)}
inherited = {"extract_speech"}  # defined in VADEngine of ovos-plugin-manager
for row in rows(python_page, "| Member | What it is |"):
    member = row[0].split("(")[0]
    if member in inherited:
        print(f"not compared: {member} is a member of the base class")
    else:
        compare("member", member, member if member in own else None)

compare("module value in docs/python.md",
        re.search(r'"module": "([^"]+)"', python_page).group(1), entry_name)
compare("entry point name in AGENTS.md",
        re.search(r"The entry point name `([^`]+)`", read("AGENTS.md")).group(1), entry_name)

for error in errors:
    print(f"DIFFERENCE: {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
