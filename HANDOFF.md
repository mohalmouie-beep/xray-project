# HANDOFF

**Phase:** 0 (data, cloud). **Branch:** `claude/confident-dijkstra-qscipt`

## Done
- Project files, access test, network access for the data sites.
- **3D models for head and both hands** (skeleton, muscles, vessels, brain, eyes, skin): `public/models/*.glb` (13 MB),
  `data/parts.json` (copy in `public/`). Coverage and gaps: `data/COVERAGE.md`. Pictures: `previews/models_*.png`.
- Plain viewer, no camera: `npm install`, then `npm run dev`. Keys 1-6 systems, H hides the panel.
- Head CT and MRI candidates downloaded and compared (`previews/scan_candidates_*.png`).

## Model facts
- Units mm. +X = the body's own left, +Y up, +Z front. Nothing is mirrored. Region origins are in `parts.json`.
- One mesh per region and system. Vertex attribute `_PART` = (index into `parts`, tendon weight 0-255).
- Face, scalp and chewing muscles are missing from BodyParts3D 4.0, so they come from 3.0, moved by an affine fit on
  identical bones and teeth (0.08 mm mean error). Hand bones use finer 3.0 meshes (0.08 mm mean box error).

## Failed / blocked
- **Dryad (Lüsebrink head MRI):** its server answers 403 to this machine. Not worked around.
- **ICBM average head** (nist.mni.mcgill.ca): not on the environment's allowed list. Backup only, not needed so far.
- **USC hand MRI:** the site asks for a name and organisation before each download. Needs the user.

## Decisions by the user
- Only those already in BRIEF.md section 2. Scan choice and alignment images still need approval.

## Files and licences
| Data | Source | Licence / credit |
|---|---|---|
| 3D models | BodyParts3D 4.0 and 3.0, dbarchive.biosciencedbc.jp | CC BY 4.0. "BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International" |
| Head CT, head MRI | Visible Human Project, data.lhncbc.nlm.nih.gov | NLM terms: free, say "Courtesy of the U.S. National Library of Medicine", don't imply endorsement |

## Missing
- See `data/COVERAGE.md`. Main gaps: face arteries, all head veins, parotid, facial and trigeminal nerves, hand nerves.

## Exact next step
- Align head CT (Visible Human Male) and head MRI (Additional Head Images, T2) to the skull model: BRIEF.md 9.3 step 5.
