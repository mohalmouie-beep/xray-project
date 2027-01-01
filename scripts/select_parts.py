"""Choose head and hand parts, give each a system/group/colour/side -> work/selection.json. Prints anything unclassified."""
import collections, csv, json, re, numpy as np
from bp3d import INV, R, load
V34 = np.array(json.load(open(R / "work/v3_to_v4.json"))["head"]["matrix"])
name, par = {}, collections.defaultdict(set)
for t in ("partof", "isa"):
    for r in csv.reader(open(R / f"raw/bp3d/{t}_inclusion_relation_list.txt"), delimiter="\t"):
        if r[0].startswith("FMA"): name[r[0]] = r[1]; name[r[2]] = r[3]; par[r[2]].add((t, r[0]))
def parent(f):
    c = sorted(par.get(f, ()), key=lambda x: x[0] != "partof"); return (c[0][1], name[c[0][1]]) if c else (None, None)
C = dict(bone="#e9dcc3", tooth="#f6f1e4", cart="#bcd3d6", musc="#93362f", tendon="#e6ddcb", art="#c8262c", vein="#3f63b5", nerve="#e8c64a", cortex="#d9a79c", white="#ece1d2", deep="#b9857f", vent="#6fb4c9", sclera="#f3f1ec", iris="#5b7f95", clear="#cfe6ee", gland="#d9a873", skin="#8fb7e8", muc="#c96d6d")
# (regex, system, group, tissue, colour) first match wins
HEAD = [
 (r"^external ear$", "skin", "Skin", "skin", C["skin"]),
 (r"^skin$|hair|eyebrow|^lip$|^ear$", None, 0, 0, 0),
 (r"artery|arteries|arterial", "vessels", "Arteries", "artery", C["art"]),
 (r"\bvein|venous", "vessels", "Veins", "vein", C["vein"]),
 (r"tooth", "skeleton", "Teeth", "tooth", C["tooth"]),
 (r"gingiva", "skeleton", "Gums", "mucosa", C["muc"]),
 (r"nasal cartilage|alar cartilage|thyroid cartilage|epiglottis|intervertebral disk", "skeleton", "Cartilage", "cartilage", C["cart"]),
 (r"cornea|lens$|vitreous|anterior chamber|suspensory ligament of .*lens", "eyes", "Eyeball", "transparent", C["clear"]),
 (r"sclera", "eyes", "Eyeball", "sclera", C["sclera"]), (r"iris", "eyes", "Eyeball", "iris", C["iris"]),
 (r"retina|choroid$|corona ciliaris", "eyes", "Eyeball", "retina", "#b5543f"),
 (r"lacrimal (gland|sac|lake|canaliculus)|nasolacrimal|tarsal plate|trochlea of|tendinous ring|check ligament", "eyes", "Eyelid and tear system", "connective", C["gland"]),
 (r"(superior|inferior|medial|lateral) rectus$|(left|right) (superior|inferior) oblique$|levator palpebrae", "eyes", "Eye muscles", "muscle", C["musc"]),
 (r"optic nerve", "eyes", "Optic nerve", "nerve", C["nerve"]),
 (r"optic (chiasm|tract)", "brain", "Deep brain", "nerve", C["nerve"]),
 (r"nerve|ganglion", "eyes", "Orbital nerves", "nerve", C["nerve"]),
 (r"bone$|maxilla$|mandible|ethmoid|vomer|nasal concha", "skeleton", "Skull", "bone", C["bone"]),
 (r"atlas|axis$|cervical vertebra", "skeleton", "Upper spine", "bone", C["bone"]),
 (r"gyrus|occipital lobe|parietal lobule|insula", "brain", "Cerebral cortex", "cortex", C["cortex"]),
 (r"white matter|corpus callosum|internal capsule|fornix|commissure|stria|septum of telen", "brain", "White matter", "white matter", C["white"]),
 (r"ventric|aqueduct|choroid plexus|interpeduncular|central canal", "brain", "Ventricles", "fluid space", C["vent"]),
 (r"cerebellum|pons|medulla|midbrain|colliculus", "brain", "Cerebellum and brainstem", "brain", "#cf9f8f"),
 (r"thalam|amygdala|caudate|putamen|globus|hippocampus|geniculate|habenula|pineal|pituitary|mammillary|lamina terminalis|tuber cinereum", "brain", "Deep brain", "deep nucleus", C["deep"]),
 (r"tentorium", "brain", "Coverings", "dura", "#cfc4b4"),
 (r"sublingual gland|submandibular gland", "muscles", "Salivary glands", "gland", C["gland"]),
 (r"tongue|genioglossus|hyoglossus", "muscles", "Tongue", "muscle", "#b5524c"),
 (r"masseter|temporalis|pterygoid$", "muscles", "Chewing muscles", "muscle", C["musc"]),
 (r"aponeurosis of epicranius", "muscles", "Facial muscles", "tendon", C["tendon"]),
 (r"frontalis|occipitalis|temporoparietalis|orbicularis|zygomaticus|buccinator|corrugator|procerus|nasalis|levator labii|levator anguli|depressor|mentalis|risorius|platysma", "muscles", "Facial muscles", "muscle", "#a03d35"),
 (r"raphe|ligament|membrane|intermediate tendon", "muscles", "Neck and throat", "tendon", C["tendon"]),
 (r"digastric|mylohyoid|geniohyoid|stylohyoid|omohyoid|sternohyoid|thyrohyoid|constrictor|palatini|uvular|pharyngeus|sternocleid|trapezius|splenius|semispinalis|longissimus|longus (capitis|colli)|rectus capitis|obliquus|scalen|levator scap|arytenoid|aryepiglott|rotator|intertransvers|interspinal|spinalis", "muscles", "Neck and throat", "muscle", "#86312b"),
]
HAND = [
 (r"arter", "vessels", "Arteries", "artery", C["art"]), (r"palmar arch$", "vessels", "Arteries", "artery", C["art"]),
 (r"\bvein|venous", "vessels", "Veins", "vein", C["vein"]),
 (r"phalanx", "skeleton", "Fingers", "bone", C["bone"]), (r"metacarpal bone", "skeleton", "Palm", "bone", C["bone"]),
 (r"capitate|hamate|lunate|pisiform|scaphoid|trapezium|trapezoid|triquetral", "skeleton", "Wrist", "bone", C["bone"]),
 (r"radius|ulna$", "skeleton", "Forearm", "bone", C["bone"]),
 (r"retinaculum", "muscles", "Wrist band", "tendon", C["tendon"]),
 (r"interosseous membrane", "muscles", "Forearm muscles and tendons", "tendon", C["tendon"]),
 (r"lumbrical|interossei|digiti minimi (brevis )?of|abductor pollicis brevis|flexor pollicis brevis|opponens|adductor pollicis", "muscles", "Hand muscles", "muscle", C["musc"]),
 (r"flexor|extensor|pronator|abductor pollicis longus|brachioradialis|palmaris|supinator", "muscles", "Forearm muscles and tendons", "muscle+tendon", C["musc"]),
]
ONLY3 = r"frontalis|occipitalis|temporoparietalis|epicranius|masseter|temporalis|pterygoid|buccinator|corrugator|procerus|nasalis|orbicularis|zygomaticus|risorius|mentalis|levator labii|levator anguli|depressor"
sel, un, seen = [], [], {}
def add(k, region, rules, b, side, M=None, src=None):
    e = INV[k]; n = re.sub(r"\s+", " ", e["name"]).strip()
    for rx, sysm, grp, tis, col in rules:
        if re.search(rx, n.lower()):
            if sysm:
                d = (region, n.lower(), tuple(np.round(b, 0)))
                if d in seen: return
                seen[d] = 1; p = parent(e["fma"])
                sel.append(dict(key=k, fma=e["fma"], name=n[0].upper() + n[1:], region=region, system=sysm, group=grp, side=side, tissue=tis, colour=col, parent_fma=p[0], parent=p[1], release=e["rel"], matrix=M))
            return
    un.append((region, n, [round(x) for x in b]))
def side_of(n, b):
    n = n.lower(); cx = (b[0] + b[3]) / 2
    if b[0] < -2 and b[3] > 2 and not re.search(r"\b(left|right)\b", n): return "midline"
    s = "left" if cx > 0 else "right"; m = re.search(r"\b(left|right)\b", n)
    if m and m[1] != s and abs(cx) > 4: print("  side mismatch, position wins:", INV and n, [round(x) for x in b])
    return m[1] if m and abs(cx) <= 4 else (s if abs(cx) > 1.5 or m else "midline")
fine = {p.stem for p in (R / "raw/bp3d_fine").glob("*.obj")}
for k, e in INV.items():
    b = e["bounds"]
    if e["rel"] == "4.0":
        if b[5] > 1432 and b[2] > 1180 and -110 < b[0] and b[3] < 110: add(k, "head", HEAD, b, side_of(e["name"], b))
        if b[5] < 1250 and b[2] < 850 and b[5] > 650 and (b[0] > 150 or b[3] < -150):
            add(k, "hand_left" if b[0] > 0 else "hand_right", HAND, b, "left" if b[0] > 0 else "right")
        elif b[2] < 850 and b[5] < 900 and b[2] > 600 and b[0] < -150 and b[3] > 150: un.append(("both hands", e["name"], [round(x) for x in b]))
    elif b[5] > 1420 and re.search(ONLY3, e["name"].lower()):
        c = np.array([[b[i], b[j], b[l]] for i in (0, 3) for j in (1, 4) for l in (2, 5)]) @ V34[:, :3].T + V34[:, 3]
        bb = [*c.min(0), *c.max(0)]; add(k, "head", HEAD, bb, side_of(e["name"], bb), M="v3_to_v4.head")
sk = next(k for k, e in INV.items() if e["rel"] == "4.0" and e["name"].lower() == "skin")
for rg, sd in (("head", "midline"), ("hand_left", "left"), ("hand_right", "right")):
    sel.append(dict(key=sk, fma=INV[sk]["fma"], name="Skin", region=rg, system="skin", group="Skin", side=sd, tissue="skin", colour=C["skin"], parent_fma=None, parent=None, release="4.0", matrix=None))
print("unclassified:", un)
c = collections.Counter((s["region"], s["system"], s["group"]) for s in sel); [print(*a, n) for a, n in sorted(c.items())]
json.dump(sel, open(R / "work/selection.json", "w"), indent=0); print(len(sel))
