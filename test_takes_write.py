#!/usr/bin/env python3
"""Take-folder WRITE path: packing TAKES3's three takes (alternative 000, three tracks) with
Comp A = take1 bar 1, take2 bar 2, take3 bars 3-4 must decode exactly like Logic's own save
of the same edit (alternative 003, b02_swipe): same lanes, take numbers, active comp, and the
same regions playing, sample for sample."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from logicx.projectdata import ProjectData  # noqa: E402
from logicx import takes as T  # noqa: E402
from logicx.takes_write import pack_take_folder  # noqa: E402

ALT = Path(__file__).resolve().parent / "fixtures" / "TAKES3.logicx" / "Alternatives"
ok = fail = 0


def check(cond, msg):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print("FAIL", msg)


def summary(pd):
    f = T.take_folders(pd)[0]
    return ({k: f[k] for k in ("track", "position_tick", "has_comp", "active")},
            [(t["lane"], t["take_number"], t["active"], [(r["file"], r["position_tick"], r["length_samples"])
                                                          for r in t["regions"]]) for t in f["takes"]],
            [(c["lane"], c["letter"], c["active"], c["name"]) for c in f["comps"]],
            [(r["file"], r["position_tick"], r["trim_in_samples"], r["length_samples"])
             for r in T.playing_regions(f)])


pd = ProjectData.parse((ALT / "000" / "ProjectData").read_bytes())
pack_take_folder(pd, [{"file": 0, "number": 3}, {"file": 1, "number": 2}, {"file": 2, "number": 1}],
                 [{"file": 0, "start": 0, "end": 88200}, {"file": 1, "start": 88200, "end": 176400},
                  {"file": 2, "start": 176400, "end": 352800}],
                 name="Audio 1", ticks_per_sample=lambda s, f: s / 44100 * 2 * 960)
data = pd.serialize()
check(ProjectData.parse(data).serialize() == data, "round trip")
ref = ProjectData.parse((ALT / "003" / "ProjectData").read_bytes())
ours, theirs = summary(ProjectData.parse(data)), summary(ref)
for i, what in enumerate(("folder", "takes", "comps", "playing regions")):
    check(ours[i] == theirs[i], f"{what}: {ours[i]} != {theirs[i]}")

# no comp: the first lane plays
pd = ProjectData.parse((ALT / "000" / "ProjectData").read_bytes())
pack_take_folder(pd, [{"file": 2, "number": 1}, {"file": 0, "number": 2}], name="Audio 1")
f = T.take_folders(ProjectData.parse(pd.serialize()))[0]
check(f["active"] == {"kind": "take", "lane": 1, "letter": None}, f"active {f['active']}")
check([r["file"] for r in T.playing_regions(f)] == ["take3.wav"], "first lane plays")

print(f"test_takes_write: {ok} ok, {fail} failed")
sys.exit(1 if fail else 0)
