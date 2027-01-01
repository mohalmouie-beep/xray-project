# HANDOFF

**Phase:** 0 (data, cloud). **Branch:** `claude/confident-dijkstra-qscipt`

## Done
- Project files, access test, network access for the data sites.
- **3D models for head and both hands** (skeleton, muscles, vessels, brain, eyes, skin): `public/models/*.glb` (13 MB),
  `data/parts.json` (copy in `public/`). Coverage and gaps: `data/COVERAGE.md`. Pictures: `previews/models_*.png`.
- Plain viewer, no camera: `npm install`, then `npm run dev`. Keys 1-6 systems, H hides the panel.
- **Head MRI and head CT (Visible Human Male), approved by the user, aligned to the 3D model**: `public/volumes/` (head 28 MB), 0.75 mm, format in `volumes.json`.
  Tissue map for the Anatomy cut: `labels.bin.gz`. Pictures: `previews/cuts.png`, `previews/align_*.png` (model outlines on the scans).
- **See-through look with live controls** (`src/look.js` values and presets, `src/xray.js`, `xrayMaterial` in `src/anatomy.js`), next to the solid look.
  Sliders: strength, transparency, brightness, contrast, edge light, edge sharpness, glow, glow size, X-ray blue. Presets: Natural, Soft, Hologram, Classic X-ray.
  Remembered in the browser; **Copy settings** gives text to paste into a chat. Background: Dark, Light, Camera (plain picture, no tracking).
  URL: `look=xray&preset=hologram&tune=glow:0.5,edge:2&back=light`. The user likes the look and will choose final values on the laptop.
- **Hand MRI, fitted to the right-hand model**: `mri_hand` and `labels_hand` (Anatomy cut) in `public/volumes/`, 0.6 mm, 2.7 MB, entry `hand` in `volumes.json`.
  Picture: `previews/align_hand_mri.png`. Checks: `python3 scripts/test_hand_volumes.py`. Waiting for the user's approval.
- Checks on the exported files: `python3 scripts/test_volumes.py` (all pass).
- Rebuild scripts: `scripts/build_all_models.sh`, `scripts/build_all_scans.sh` (the scan one is assembled from steps run one by one, not yet run end to end).

## Model facts
- Units mm. +X = the body's own left, +Y up, +Z front. Nothing is mirrored. Region origins are in `parts.json`.
- One mesh per region and system. Vertex attribute `_PART` = (index into `parts`, tendon weight 0-255).
- Face, scalp and chewing muscles are missing from BodyParts3D 4.0, so they come from 3.0, moved by an affine fit on
  identical bones and teeth (0.08 mm mean error). Hand bones use finer 3.0 meshes (0.08 mm mean box error).

## See-through look facts
- Each surface adds -distance (front) or +distance (back), so the sum is tissue thickness in mm along the view ray, like an X-ray, plus a little edge light.
  Per-layer densities are `DENSITY` / `SKULL`. **Phase 1 must carry these controls into the webcam app**: the user wants to judge the look there, then remove what isn't needed.
  Output is premultiplied and gamma-encoded with its cover, so it sits on any background. Tried over a fake camera picture, not a real one.
- Distances are measured from the neck/wrist cut plane (`CUT_Y`, world space). When models follow a head or hand, move that plane with them.
- Needs half-float render targets. Speed on a real graphics card is not measured yet.
- Single dark pixels from tiny mesh cracks are filled from their neighbours in `xray.js`.

## Scan facts
| | MRI (T2) | CT (chosen) | CT B (removed, only carries the MRI alignment) |
|---|---|---|---|
| Person | 72-year-old male donor | Visible Human Male (donor) | same head as the MRI |
| Original detail | 0.47 x 1 mm | 0.53 x 1 mm | 0.49 x 0.5 mm |
| Braincase surface, median / 95% | carried by CT B | 1.0 / 2.4 mm | 1.0 / 2.0 mm |
| Eyes | 0.7-0.9 mm | matched by landmark | from the MRI |
| Chin | - | 0.9 mm | 11.9 mm reading: a metal pin in the chin throws off the automatic point |
| Cheek arches | - | 3-5 mm | 2-4 mm |
| Looks | great brain and eyes | full teeth, closed mouth, clean brain | few teeth, open mouth, air pockets in the brain, metal pins |

- The chosen CT's midface is much longer than the model's, so the warp there is strong (95% of it under 14 mm, local volume 0.5-2x).
- The MRI has faint horizontal steps in coronal and sagittal views (it was scanned in slabs). The mouth is open.
- MRI and CT are different people. All are donors, so captions must say "Reference scan".
- Below the jaw nothing is matched: the neck is not built yet.

## Hand scan facts
- Subject 1, pose 7, living adult, **right hand** (from the dataset's photos). The source's left-hand model is a mirror of its right one (0.4 mm), so for
  the left hand mirror the volume in x and translate labels with `left_index`. Document this in captions/credits ("mirrored for the left hand").
- Each bone was fitted on its own, then a smooth skin correction. Bone surface to scan: palm 0.25 mm; 13 of 14 finger bones within 0.75 mm; wrist and forearm
  within 1 mm but less certain, the scan is dark there. Skin: median 0.6 mm, 95% within 2.2 mm. The scan fills 97% of the model's hand.
- Known issue: the little fingertip bone measures 2 mm off. It looks right by eye after a second fit; not resolved.
- The moulding gel was cut away; about 2% stray scan is left outside the skin, mostly between fingers and at the wrist, so clip it with `labels_hand` (65535 = outside).

## Failed / blocked
- **Dryad (Lüsebrink head MRI):** its server answers 403 to this machine. Not worked around.
- **ICBM average head** (nist.mni.mcgill.ca): not on the environment's allowed list. Backup only, not needed so far.

## Decisions by the user
- Only those already in BRIEF.md section 2. Allowed the five data sites on 2027-01-01. 
- 2027-01-01: MRI and its alignment approved. CT option A chosen, B's exported file deleted.
- 2027-01-01: wants live controls for the look instead of test pictures, to choose in the real product. Allowed Google Drive's two addresses for the hand scan.
- 2027-01-01: keep the solid look and add a see-through, subtly holographic look with adjustable strength, for every layer.

## Files and licences
| Data | Source | Licence / credit |
|---|---|---|
| 3D models | BodyParts3D 4.0 and 3.0, dbarchive.biosciencedbc.jp | CC BY 4.0. "BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International" |
| Head CT, head MRI | Visible Human Project, data.lhncbc.nlm.nih.gov | NLM terms: free, say "Courtesy of the U.S. National Library of Medicine", don't imply endorsement |
| Hand MRI | USC Hand MRI dataset, subject 1 pose 7 | CC BY 4.0. "Bohan Wang, George Matcuk, Jernej Barbic: Hand MRI dataset, University of Southern California, 2020". Say it was changed (bent to the model's pose, gel removed) |

## Missing
- Hand CT (no source confirmed), so CT stays off for hands.
- See `data/COVERAGE.md`. Main gaps: face arteries, all head veins, parotid, facial and trigeminal nerves, hand nerves.

## Exact next step
1. User approves the hand scan (`previews/align_hand_mri.png`).
2. Laptop: Phase 1, steps in BRIEF.md 9.5. Bring the look controls into the webcam app.
