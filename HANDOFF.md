# HANDOFF

**Phase:** 0 (data, cloud). **Branch:** `claude/confident-dijkstra-qscipt`

## Done
- Project files, access test, network access for the data sites.
- **3D models for head and both hands** (skeleton, muscles, vessels, brain, eyes, skin): `public/models/*.glb` (13 MB),
  `data/parts.json` (copy in `public/`). Coverage and gaps: `data/COVERAGE.md`. Pictures: `previews/models_*.png`.
- Plain viewer, no camera: `npm install`, then `npm run dev`. Keys 1-6 systems, H hides the panel.
- **Head MRI and two head CT options, aligned to the 3D model**: `public/volumes/` (37 MB), 0.75 mm, format in `volumes.json`.
  Tissue map for the Anatomy cut: `labels.bin.gz`. Pictures: `previews/cuts.png`, `previews/align_*.png` (model outlines on the scans).
- Checks on the exported files: `python3 scripts/test_volumes.py` (all pass).
- Rebuild scripts: `scripts/build_all_models.sh`, `scripts/build_all_scans.sh` (the scan one is assembled from steps run one by one, not yet run end to end).

## Model facts
- Units mm. +X = the body's own left, +Y up, +Z front. Nothing is mirrored. Region origins are in `parts.json`.
- One mesh per region and system. Vertex attribute `_PART` = (index into `parts`, tendon weight 0-255).
- Face, scalp and chewing muscles are missing from BodyParts3D 4.0, so they come from 3.0, moved by an affine fit on
  identical bones and teeth (0.08 mm mean error). Hand bones use finer 3.0 meshes (0.08 mm mean box error).

## Scan facts
| | MRI (T2) | CT option A | CT option B |
|---|---|---|---|
| Person | 72-year-old male donor | Visible Human Male (donor) | same head as the MRI |
| Original detail | 0.47 x 1 mm | 0.53 x 1 mm | 0.49 x 0.5 mm |
| Braincase surface, median / 95% | carried by CT B | 1.0 / 2.4 mm | 1.0 / 2.0 mm |
| Eyes | 0.7-0.9 mm | matched by landmark | from the MRI |
| Chin | - | 0.9 mm | 11.9 mm reading: a metal pin in the chin throws off the automatic point |
| Cheek arches | - | 3-5 mm | 2-4 mm |
| Looks | great brain and eyes | full teeth, closed mouth, clean brain | few teeth, open mouth, air pockets in the brain, metal pins |

- Option A's midface is much longer than the model's, so the warp there is strong (95% of it under 14 mm, local volume 0.5-2x).
- The MRI has faint horizontal steps in coronal and sagittal views (it was scanned in slabs). The mouth is open.
- MRI and CT option A are different people. All are donors, so captions must say "Reference scan".
- Below the jaw nothing is matched: the neck is not built yet.

## Failed / blocked
- **Dryad (Lüsebrink head MRI):** its server answers 403 to this machine. Not worked around.
- **ICBM average head** (nist.mni.mcgill.ca): not on the environment's allowed list. Backup only, not needed so far.
- **USC hand MRI:** the site asks for a name and organisation before each download. Needs the user.

## Decisions by the user
- Only those already in BRIEF.md section 2. Allowed the five data sites on 2027-01-01. Scan choice and alignment images still need approval.

## Files and licences
| Data | Source | Licence / credit |
|---|---|---|
| 3D models | BodyParts3D 4.0 and 3.0, dbarchive.biosciencedbc.jp | CC BY 4.0. "BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International" |
| Head CT, head MRI | Visible Human Project, data.lhncbc.nlm.nih.gov | NLM terms: free, say "Courtesy of the U.S. National Library of Medicine", don't imply endorsement |

## Missing
- Hand MRI (waiting for the user) and hand CT (no source confirmed).
- See `data/COVERAGE.md`. Main gaps: face arteries, all head veins, parotid, facial and trigeminal nerves, hand nerves.

## Exact next step
1. User approves the MRI and picks CT option A or B (recommended: A). Delete the other `ct_*.bin.gz`, rerun `export_volumes.py index`.
2. User downloads one open-hand MRI from USC (form asks name and organisation) and uploads it. Align it to the hand model.
   Until then the hand cut uses the Anatomy look. A hand label volume is not built yet.
3. Then the laptop: Phase 1 can start now, it needs none of the above. Steps in BRIEF.md 9.5.
