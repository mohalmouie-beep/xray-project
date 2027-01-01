"""data/parts.json -> data/COVERAGE.md"""
import json, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent; P = json.load(open(R / "data/parts.json"))["parts"]
T = {"head": "Head", "hand_left": "Left hand", "hand_right": "Right hand"}; S = ["skin", "skeleton", "muscles", "vessels", "brain", "eyes"]
o = ["# Anatomy coverage", "", "Source: BodyParts3D 4.0, plus 46 face, scalp and chewing muscles and finer hand meshes from BodyParts3D 3.0. Same archive, same licence (CC BY 4.0).", "", "| Region | " + " | ".join(S) + " |", "|---|" + "---|" * len(S)]
n46 = sum("3.0 (99%" in p["source"] for p in P); o[2] = o[2].replace("46", str(n46))
for r in T: o.append(f"| {T[r]} | " + " | ".join(str(sum(p["region"] == r and p["system"] == s for p in P) or "-") for s in S) + " |")
has = lambda r, t: any(p["region"] == r and t in p["name"].lower() for p in P)
need = {"head": ["frontal bone", "occipital bone", "parietal bone", "temporal bone", "sphenoid", "ethmoid", "maxilla", "mandible", "zygomatic bone", "nasal bone", "lacrimal bone", "palatine bone", "inferior nasal concha", "vomer", "hyoid", "masseter", "temporalis", "medial pterygoid", "lateral pterygoid", "orbicularis oculi", "orbicularis oris", "frontalis", "buccinator", "zygomaticus major", "internal carotid artery", "middle cerebral artery", "ophthalmic artery", "superior rectus", "superior oblique", "optic nerve", "cerebellum", "corpus callosum", "hippocampus", "thalamus",
  "external carotid", "left facial artery", "superficial temporal artery", "maxillary artery", "internal jugular vein", "facial vein", "sagittal sinus", "falx", "parotid", "facial nerve", "trigeminal", "third secondary molar", "malleus", "cochlea"],
 "hand": ["scaphoid", "lunate", "triquetral", "pisiform", "trapezium", "trapezoid", "capitate", "hamate", "metacarpal bone", "distal phalanx", "flexor digitorum profundus", "flexor digitorum superficialis", "extensor digitorum", "lumbricals", "dorsal interossei", "palmar interossei", "flexor retinaculum", "superficial palmar arterial arch", "deep palmar arch", "dorsal venous network", "extensor retinaculum", "median nerve", "ulnar nerve", "nail"]}
for r, L in need.items():
    q = "hand_left" if r == "hand" else r; ok = [x for x in L if has(q, x)]; no = [x for x in L if not has(q, x)]
    o += ["", f"## {r.title()}", "", "**Found:** " + ", ".join(ok) + ".", "", "**Missing from both releases:** " + ", ".join(no) + "."]; print(r, "missing", no)
L, Q = ({p["name"].lower().replace(s, "").replace("  ", " ") for p in P if p["region"] == "hand_" + s} for s in ("left", "right"))
print("only left:", L - Q, "only right:", Q - L)
o += ["", "## Notes", "", "- The source model has one mesh per forearm muscle, tendon included. Tendon colour is blended in by height near the wrist, so the exact muscle-tendon junction is approximate.", "- Labels contradicting the position (left/right swapped) were corrected by position; the original label is kept as `source_name` in `parts.json`:", *[f"  - {p['region']}: \"{p['source_name']}\" is now \"{p['name']}\"" for p in P if "source_name" in p], "- Hand structures named only on one side: left " + (", ".join(sorted(L - Q)) or "none") + "; right " + (", ".join(sorted(Q - L)) or "none") + ".", "- Both hands are separate meshes in the source. Nothing was mirrored by this project."]
(R / "data/COVERAGE.md").write_text("\n".join(o) + "\n"); print("\n".join(o[2:9]))
