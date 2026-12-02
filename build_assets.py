"""Build web assets for the /haircut learning space from ~/gitHub/RoboticHaircutting.

Run: python3 ~/gitHub/RoboticHaircutting/HaircutLab/build_assets.py
Writes assets/{head.stl, support.stl, tagcube.stl, hull.json} for the TeleHairing scene and
assets/sim/{hairs.json, toolpaths_<region>.json, task_<mounting>_<region>.json} for the RoboHairSim scene.
Pure standard library (no numpy).
"""
import collections
import csv
import json
import math
import os
import re
import shutil
import struct

SRC = os.path.expanduser("~/gitHub/RoboticHaircutting")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")




def ascii_to_binary(src, dst):
    text = open(src).read()
    v = [tuple(map(float, m)) for m in re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", text)]
    tris = [v[i:i + 3] for i in range(0, len(v), 3)]
    with open(dst, "wb") as f:
        f.write(b"\0" * 80 + struct.pack("<I", len(tris)))
        for a, b, c in tris:
            f.write(struct.pack("<3f", 0, 0, 0) + struct.pack("<9f", *a, *b, *c) + b"\0\0")
    return len(tris)












def main():
    os.makedirs(OUT, exist_ok=True)
    head_src = os.path.join(SRC, "RoboHairSim/data/HeadScan.stl")
    shutil.copyfile(head_src, os.path.join(OUT, "head.stl"))
    print("support tris", ascii_to_binary(os.path.join(SRC, "Modeling/models/head_support_reinforced_b.stl"), os.path.join(OUT, "support.stl")))
    print("tagcube tris", ascii_to_binary(os.path.join(SRC, "Modeling/models/apriltag_cube_120mm_tag100p4mm_recessed.stl"), os.path.join(OUT, "tagcube.stl")))

    hull = json.load(open(os.path.join(SRC, "Modeling/head_model/HeadScan_convex_hull.json")))["convex_hull"]
    json.dump({"v": [round(x, 2) for p in hull["vertices_mm"] for x in p], "f": [i for t in hull["faces"] for i in t]},
              open(os.path.join(OUT, "hull.json"), "w"), separators=(",", ":"))

    build_sim()
    build_holders()


DATASET = os.path.join(SRC, "RoboHairSim/data/dataset")
SIM_TASKS = [(m, r) for m in ("fixed_rear", "ceiling", "rail") for r in ("back", "left")]


def build_sim():
    """RoboHairSim scene from the baseline dataset (world frame, metres).

    Hairs: 12 reference nodes each, plus the node count kept at 5 mm.
    Tasks: segmented execution, 5 mm, one per mounting x region. For every hair the chain
    covers, cutAt is the first cutting sample whose TCP passes within 15 mm of its root
    (the dataset only says whether a hair is cut, not when).
    """
    out = os.path.join(OUT, "sim")
    os.makedirs(out, exist_ok=True)
    hairs = list(csv.DictReader(open(os.path.join(DATASET, "scene/hairs.csv"))))
    nodes = {}
    for r in csv.DictReader(open(os.path.join(DATASET, "scene/hair_nodes.csv"))):
        nodes.setdefault(int(r["hair_id"]), []).extend(round(float(r[k]), 5) for k in ("x", "y", "z"))
    regions = ["back", "left", "right", "top_left", "top_right"]
    ids = [int(h["hair_id"]) for h in hairs]
    json.dump({"regions": regions, "id": ids, "region": [regions.index(h["region"]) for h in hairs],
               "keep5": [int(h["keep_nodes_L5mm"]) for h in hairs],
               "flow": [round(float(h[k]), 3) for h in hairs for k in ("flow_x", "flow_y", "flow_z")],
               "nodes": [v for i in ids for v in nodes[i]]},
              open(os.path.join(out, "hairs.json"), "w"), separators=(",", ":"))
    root = {int(h["hair_id"]): (float(h["root_x"]), float(h["root_y"]), float(h["root_z"])) for h in hairs}
    for region in ("back", "left"):
        tp = list(csv.DictReader(open(os.path.join(DATASET, f"results/toolpaths/segmented__{region}__L5mm.csv"))))
        json.dump({"rows": [[int(r["segment"]), r["kind"][0], r["phase"][0]] + [round(float(r[k]), 5) for k in ("x", "y", "z", "qw", "qx", "qy", "qz")] for r in tp]},
                  open(os.path.join(out, f"toolpaths_{region}.json"), "w"), separators=(",", ":"))
    cov = collections.defaultdict(set)
    for r in csv.DictReader(open(os.path.join(DATASET, "results/hair_coverage.csv"))):
        if r["chain"] == "1":
            cov[r["task_id"]].add(int(r["hair_id"]))
    robot = json.load(open(os.path.join(DATASET, "scene/robot.json")))
    for mounting, region in SIM_TASKS:
        task = f"{mounting}__segmented__{region}__L5mm"
        rows = list(csv.DictReader(open(os.path.join(DATASET, f"results/trajectories/{task}.csv"))))
        traj = []
        for r in rows:
            th = r["base_theta_deg"]
            th = None if th in ("", "NaN") else round(float(th), 2)
            traj.append([th] + [round(float(r[f"q{i}"]), 5) for i in range(1, 7)] + [int(r["cut"]), 0 if r["item"] == "segment" else 1, int(r["chain_index"])])
        cut_at = {}
        for hid in cov[task]:
            rx = root[hid]
            best, best_i = 1e9, None
            for i, r in enumerate(rows):
                if r["cut"] != "1":
                    continue
                d = math.dist(rx, (float(r["tcp_x"]), float(r["tcp_y"]), float(r["tcp_z"])))
                if d < 0.015:
                    best_i = i
                    break
                if d < best:
                    best, best_i = d, i
            cut_at[hid] = best_i
        json.dump({"task": task, "mounting": mounting, "region": region, "traj": traj, "cutAt": cut_at,
                   "T_world_base": robot["mountings"]["ceiling"]["T_world_base"] if mounting == "ceiling" else None,
                   "q_park": robot["mountings"][mounting if mounting != "rail" else "rail"]["q_park_rad"]},
                  open(os.path.join(out, f"task_{mounting}_{region}.json"), "w"), separators=(",", ":"))
        print(task, len(traj), "rows,", len(cut_at), "hairs cut")


SESSION = os.path.expanduser("~/gitHub/Simulation/HairSim/real_robot_archive/sessions/20261104_lab_ur10e")


def to_binary(src, dst):
    """Copy an STL as binary (ASCII STLs are converted)."""
    head = open(src, "rb").read(400)
    if head[:5] == b"solid" and b"facet" in head:
        return ascii_to_binary(src, dst)
    shutil.copyfile(src, dst)
    return None


def build_holders():
    """Clipper holders: SH_V5 (in use on the UR10e; STL exported from the STEP in Clipper/Design)
    plus the lab photos (resized, EXIF/GPS stripped)."""
    out = os.path.join(OUT, "holder")
    os.makedirs(out, exist_ok=True)
    for name in ("SH_V5", "SH_V5_lid"):
        to_binary(os.path.join(SESSION, f"lab_planning/clamp_cad/{name}.stl"), os.path.join(out, f"{name}.stl"))
    photos = os.path.join(OUT, "photos")
    os.makedirs(photos, exist_ok=True)
    from PIL import Image, ImageOps  # 去掉 EXIF（手机照片里有 GPS），页面要公开
    for f in os.listdir(os.path.join(SESSION, "photos")):
        if f.lower().endswith(".jpg"):
            img = ImageOps.exif_transpose(Image.open(os.path.join(SESSION, "photos", f))).convert("RGB")
            img.thumbnail((1400, 1400))
            img.save(os.path.join(photos, f), "JPEG", quality=88)  # 不传 exif=，保存时不带元数据
    print("holders + photos done")


if __name__ == "__main__":
    main()
