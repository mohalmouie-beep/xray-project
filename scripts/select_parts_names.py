"""FMA id -> English name from the official BodyParts3D 4.0 tables."""
import csv, pathlib
def names():
    R = pathlib.Path(__file__).resolve().parent.parent; o = {}
    for t in ("partof", "isa"):
        for r in csv.reader(open(R / f"raw/bp3d/{t}_parts_list_e.txt"), delimiter="\t"):
            if r[0].startswith("FMA"): o[r[0]] = r[2]
    return o
