# Anatomy Mirror: build brief for Claude Code

"Anatomy Mirror" is a working name. This file is `BRIEF.md` in the project repository. **Claude: read section 9 (working protocol) before doing anything.** It says which session you are in, what to do there, and what to do when something fails.

## 1. What we are building

A webcam experience that runs in Chrome on a laptop. The user stands in front of the camera and sees real anatomy fitted to their own head and hands. They can:

1. See a scan-style skin appear over them, showing that the system has detected a person.
2. Switch systems on and off: skeleton, muscles, vessels, brain, eyes.
3. Select any single structure to show, hide, isolate or label.
4. Cut through the anatomy with a movable plane and see a real CT or MRI cross-section, fitted to their body.
5. Pull the anatomy out of their head, hold it, spin it, scale it and look at it from any side.
6. Move the cutting plane through it while holding it.

It will be filmed for short vertical social videos, so it must look beautiful, stay locked to the body and respond without visible lag. The user is a medical student and a designer: wrong anatomy and rough visuals are both failures.

**Not in this version:** phone support, several people at once, accounts, a server, or anything diagnostic.

## 2. Decisions made

**Confirmed by the user**

| Topic | Decision |
|---|---|
| Body order | 1) head and hands, 2) arms, 3) neck, chest and abdomen. Nothing from step 3 is built now |
| First effect | **Scan skin**: a simplified, blue-toned default skin over the detected head and hands |
| Cross-sections | **Real scans** of a reference person, fitted to the user. Not grey values invented from the 3D model |
| After pulling the anatomy out | The user stays fully intact on screen. Only the effect leaves the body |

**Defaults, open to change**

| Topic | Default |
|---|---|
| Look of inner layers | Lit tissue colours first, with a translucent X-ray glow as a second look |
| Output | 9:16 canvas at 1080x1920, plus a 16:9 option |
| Language | English interface, with all text in one file so Arabic can be added |

## 3. How it should feel

### Scan skin (the first thing viewers see)
- When a person is detected, a smooth blue skin sweeps over the head and hands, as if a scanner has recognised a human figure.
- It follows the real shape and expression: eyes, nose, lips, jaw and every finger. Simplified, but clearly this person's form, not a flat blue tint.
- It is the top layer and can be switched off like any other. Turning it off reveals the layers underneath.
- Propose two or three variations of the look for the user to choose from.

### Head
- The anatomy follows head turns, tilts and distance. It sits inside the real face outline, never floats in front like a sticker.
- The jaw opens with the user's mouth and the eyeballs follow their gaze.
- The neck isn't built yet, so end the model below the jaw and skull base with a clean, soft fade, never a ragged edge.

### Hands
- Both hands show the same layers: scan skin, bones, muscles and tendons, vessels.
- Every finger bends at the real joints. Bones stay rigid, and soft tissue bends with them.
- Palm side and back of the hand must be correct, because their anatomy is different.
- End at the wrist with a clean fade until arms are added.
- A hand passing in front of the face covers the head anatomy, with its own layers still showing.
- Hands are also the controls, so their anatomy must stay stable during gestures. A switch hides the hand layers while the head is being held.

### The cut
- Three standard planes plus free tilt: **coronal** (front to back), **axial** (top to bottom) and **sagittal** (left to right).
- Everything on the near side of the plane disappears. The cut surface shows the scan and is always filled, never a hollow shell.
- Where the cut removes part of the real head, show the empty room behind it, using a background photo captured at the start.
- Cut looks: **MRI**, **CT** and **Anatomy** (coloured tissue from the 3D model).

**Important geometry problem:** a sagittal cut is seen edge-on when the user faces the camera, so its surface is invisible. Solve it like this:
- Coronal is the default on-body plane, because it faces the camera.
- Axial removes everything above the plane. Its surface shows when the user tips their head forward.
- Sagittal shows its surface as the user turns their head.
- For all three, an optional **slice card** slides out beside the head and shows the cut surface face-on, live.

### Holding the head anatomy
- **Take out:** pinch with both hands, one on each side of the head, then pull toward the camera. The effect detaches with a short, soft animation, and the user's normal face is left behind, untouched.
- **Hold with two hands:** the line between the hands sets the rotation, and the distance between them sets the size.
- **Hold with one hand:** the model rests above the open palm and follows the palm's rotation.
- **Cut while holding:** the free hand becomes a blade. Hold it flat, and the plane of the palm is the cutting plane.
- **Put back:** bring the model to the head and open both hands. It snaps into place.
- If a hand is lost for a moment, the model stays where it is and never jumps.

### Cutting on the body by hand
Don't make the user put a hand over their face, because that hides the result. They raise a flat hand **beside** the head, and its movement shifts the plane by the same amount. Use relative movement, so the cut never jumps when the hand appears.

### Choosing what to see
- A side panel lists systems, then their structures, each with a visibility switch and an opacity control. Head and hands can be controlled separately.
- Every structure has **Solo** (show only this) and **Label** (name with a leader line).
- Point with the index finger to highlight a structure, then pinch to select it.
- Presets: Scan skin, Skeleton, Muscles, Vessels, Brain and eyes, Everything.
- The whole panel hides with one key for clean filming.

### Keyboard and mouse
Every gesture needs a keyboard or mouse equivalent, so a gesture failure never blocks filming or testing. Minimum set: `1`-`6` systems, `X` look, `M` MRI/CT/Anatomy, `C` cut on/off, `A/S/D` plane, scroll to move the plane, `T` take out/put back, drag to rotate, `H` hide the panel, `B` capture background, `R` record.

## 4. Data

### 3D anatomy: BodyParts3D 4.0
- Download: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html (reported archive: `isa_BP3D_4.0_obj_99.zip`)
- Licence page: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html
- Licence: **CC BY 4.0** (page dated 27 Feb 2025). Commercial use is allowed with credit. Older comments inside the OBJ files may still name a share-alike licence; the licence page is the current one.
- Required credit: "BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International"
- An adult male reference body, reported as about 2,200 separate meshes with names and hierarchy tables.
- **Z-Anatomy** (https://github.com/Z-Anatomy/Models-of-human-anatomy) is derived from it with additions, but is **CC BY-SA 4.0**: shared derivatives must carry the same licence. Don't use it without asking the user.

### Real scans: candidates to verify in Phase 0

| Use | Source | Known | Check |
|---|---|---|---|
| Head MRI | Lüsebrink et al. 2017, https://datadryad.org/dataset/doi:10.5061/dryad.38s74 | 7 Tesla T1 scan of one healthy living adult at 0.25 mm. The repository also includes 0.5 and 1 mm versions | Licence, how much of the face, jaw and skull base is included, and whether the face was removed for privacy |
| Head CT | Visible Human Project, https://www.nlm.nih.gov/research/visible/visible_human.html | Whole-body axial CT at 1 mm intervals. No licence required since 2019 | Current terms, quality of the head slices, dental artefacts |
| Head MRI backup | Same Visible Human Project | Same body as the CT | Head MRI slices are 4 mm apart, so reslicing in other planes will look coarse |
| Hand MRI | USC Hand MRI dataset, https://viterbi-web.usc.edu/~jbarbic/hand-mri-dataset/index.html | 4 people, 12 poses each, **CC BY 4.0**, PNG slices | Slice spacing, best subject, closest pose to an open hand |
| Hand CT | None confirmed | | Search for one. If none is suitable, CT stays off for hands |
| Head MRI, small download | ICBM 2009c average head, https://nist.mni.mcgill.ca/?p=904 | About 57 MB at 1 mm. An average of 152 people, so it looks softer than one person's scan | Licence text, and how clear the face and skull are |

The Visible Human Project also has colour photos of real cross-sections. They are photographs of a donor's body, so ask the user before using them.

### Scan rules
- These are real scans of **other people**, fitted to the user. Any caption or credit must say "Reference scan" and never suggest it is the user's own body.
- The scans and the 3D model come from different bodies, so they won't match by themselves. Align them offline (section 5).
- If a scan doesn't cover an area, show that area in the Anatomy look and report the gap. Never paint in fake scan data.
- Download in a sensible size. Don't pull huge raw data when a smaller version is enough.

### Anatomy rules
- Never invent or fake a missing structure. List the gap and ask.
- Keep the source ID (FMA) and English name of every structure.
- Left and right must be correct. Render video and 3D unmirrored, flip the finished picture for the selfie view, then draw text on top. Never mirror the anatomy on its own.
- If only one side of a hand scan or model exists and it is mirrored to make the other, document it.
- On axial and coronal slice cards, use the radiology convention (patient's left on the viewer's right) and show L/R markers.

## 5. Suggested technical approach

These are recommendations. If you find a better method, explain why before switching.

**Stack:** Vite, TypeScript, three.js, `@mediapipe/tasks-vision`, `three-mesh-bvh` for picking. Versions on npm on 1 Jan 2027: three 0.188.0, tasks-vision 1.5.0, three-mesh-bvh 0.10.1, vite 8.4.6. Pin the versions you install, and read the installed type definitions, because APIs change.

**Tracking**
- Face: Face Landmarker gives 478 landmarks, a 4x4 head pose matrix and 52 expression values. The matrix and expressions are off by default, so enable both. On the web, use Video mode.
- Hands: Hand Landmarker, two hands, 21 points each. This is now as important as the face.
- Person and hand masks: an image segmenter, combined with the hand landmarks.
- Smooth with a One Euro filter (or similar): steady at rest, quick in motion. Filter rotations as quaternions.
- Keep heavy work off the main thread where possible. Masks can run less often than face and hands.
- Face tracking weakens near full profile. Hold the last good pose and fade the anatomy out softly rather than letting it jump.

**Scan skin**
- Face: use the live face mesh. Extend it over the scalp, ears and hairline with a fitted head surface plus the person mask, since face landmarks don't cover them.
- Hands: a skinned hand surface driven by the same rig as the bones.

**Fitting the head**
- Define matching points on the skull model and the face landmarks: outer eye corners, nose bridge, chin, jaw angles, temples.
- Calibrate once with the user looking straight ahead. Solve for scale (width, height and depth separately, within sensible limits) and position.
- The top and back of the skull aren't tracked, so estimate them from head proportions and offer manual sliders. Save the calibration locally.
- Rotate the lower jaw around the jaw joint using the jaw-open value.
- Match the virtual camera's field of view to the webcam, with a slider.

**Fitting the hands**
- Build a rig with real joint centres. Each finger bone follows its own segment. The small wrist bones have no tracking points, so move them as a group from the wrist and palm.
- Measure bone lengths from the user's open hand during calibration, then keep them fixed so bones don't stretch.
- Limit joints to realistic ranges, so a tracking error never bends a finger backwards.
- Skin muscles, tendons and vessels to the rig, and check fist, pinch and spread poses for collapsing.

**Model preparation (offline scripts, saved in the repo)**
- Convert to one coordinate system, clean and simplify the meshes, and export compressed GLB files per region and system.
- Spend detail where the camera looks: face, skull, teeth, brain surface, eyes, hand bones and tendons.
- Write `parts.json`: ID, name, region, system, parent, side, colour, tissue type.
- Merge meshes per system and keep a part ID on each vertex, so many parts can be toggled without many draw calls.

**Real-scan cross-sections**
1. Align each scan to the 3D model offline, in two steps: an overall fit using bone landmarks, then a smooth local warp. For the head, match the skull, eye sockets, jaw and skin surface.
2. Save the aligned result as a compact 3D texture in the same coordinates as the model. About 0.5-0.75 mm is a reasonable target for the head.
3. At run time, clip the meshes at the plane and draw the cut surface by sampling that texture. The live head fit then places the scan on the user automatically.
4. Check by overlaying model outlines on the scan in all three planes. Show these images to the user, and give the error in mm at named landmarks.
5. Keep the warp gentle. If a good match needs distortion that makes the anatomy look wrong, tell the user instead of forcing it.

For the **Anatomy** look, convert the meshes into a label volume (a tissue ID in each voxel) and sample it the same way. Space inside the skin with no named structure is generic soft tissue, not a hole. Hidden systems also disappear from this look; MRI and CT always show the full scan.

**Slicing a hand:** scans are of a still hand, but the user's hand moves. Allow live cuts on an open, flat hand first. Bending the scan with the fingers is a stretch goal.

**Gestures**
- One explicit state machine: `onBody`, `detaching`, `held1`, `held2`, `returning`.
- Use separate thresholds for starting and ending a pinch, measured relative to hand size.
- Require a gesture to hold for a few frames before it counts.
- Webcam depth is rough, so use apparent hand size for near/far and keep its effect gentle.

**Recording:** record the canvas without the interface. Everything runs locally and no video leaves the computer.

## 6. Build phases

Stop at the end of each phase. Show the result, list what is weak, and wait for approval. Phase 0 runs in the cloud. Every other phase runs on the user's laptop.

### Phase 0: data, in the cloud
- Download BodyParts3D, recheck the licence and report coverage for the **head** (skull bones, teeth, facial and chewing muscles, arteries, veins, brain regions, eyeballs, eye muscles) and **hands** (all 27 bones, muscles, tendons, arteries, veins).
- Check every scan candidate in section 4 and recommend one per use, with sample slices.
- Prepare the models (section 5, "Model preparation").
- Align the scans to the models offline (section 5, "Real-scan cross-sections", steps 1, 2, 4 and 5).
- Build a plain viewer with layer switches and no camera. It must run from the repository alone.
- **Done when:** the gap list is written, the user has approved the scans and alignment images, everything needed is pushed, and `HANDOFF.md` is complete.

### Phase 1: scan skin and skeleton on head and hands
- Camera, tracking, calibration, scan skin, skull with moving jaw, hand bones with moving fingers, hands in front of the face.
- **Done when:** the skull stays inside the head outline through slow turns of about 45 degrees each way; finger bones stay inside the fingers in open, fist and pinch poses; nothing shakes when the user is still; and it runs at 30 fps or more on the user's laptop.

### Phase 2: all layers and selection
- Muscles, tendons, vessels, brain, eyes; panel, Solo, labels, presets; both looks.
- **Done when:** any structure can be found and isolated in a few seconds, and layers don't poke through each other in normal movement.

### Phase 3: the cut, with real scans
- Uses the scans aligned in Phase 0. Three planes, free tilt, MRI/CT/Anatomy, slice card, background capture, hand control beside the head.
- **Done when:** a slow pass from front to back shows no holes or flicker, the eyes, brain and skull in the scan line up with the 3D model, and the user has approved the alignment images.

### Phase 4: in the hands
- Take out, one-hand and two-hand hold, hand blade, put back.
- **Done when:** the user can take it out, spin it a full turn, cut it and put it back five times in a row without touching the keyboard, and looks completely normal while holding it.

### Phase 5: arms
- Forearm, then upper arm, joined to the hands without a visible seam. Adds body tracking.

### Phase 6: neck, chest and abdomen
- Neck first, to join the head to the body. Then ribs, spine, lungs, heart and abdominal organs.

### Optional extras
- Pulsing vessels, Arabic labels, sound.

## 7. Testing

- You can't see the user's webcam. Ask for a 30-40 second test clip: face still, slow turns, mouth opening; then open hands front and back, fists, pinches, hands passing in front of the face, hands grabbing and pulling. Until it arrives, build with the mouse and keyboard controls.
- Feed the clip into Chrome as a fake camera (`--use-fake-device-for-media-stream` with `--use-file-for-fake-video-capture`), take screenshots and **look at them** before calling a phase done.
- Add a debug view (`G`): landmarks, hand state, frame rate, cutting plane.
- Write automatic tests for left/right, the gesture state machine, plane maths and scan alignment.
- Report honestly what you tested on the clip and what only the user can confirm live.

## 8. Ask the user before

- Using any source that isn't CC BY, public domain or similarly free
- Replacing or leaving out an anatomical structure
- Swapping a real scan for a generated one
- Dropping a feature for performance
- Publishing or deploying anything

## 9. Working protocol

The user's internet at home is slow, but their laptop has a gaming graphics card. So the cloud does the heavy downloading and shrinking, and the laptop does everything that needs a webcam.

**The user won't go back to the chat where this brief was written. You are the guide from here.** Solve what you can, and when you need the user, tell them exactly what to do.

### 9.0 Starting setup, from the user's phone
The user may send you this file before any setup is done. Check what is already in place, skip those steps, and guide them through the rest one at a time.

1. **Repository:** the user creates a private repository on github.com and uploads this file as `BRIEF.md`, using **Add file → Upload files**.
2. **GitHub access:** they open claude.ai/code in the phone's browser and connect GitHub. If the repository doesn't appear, they install the Claude GitHub App and give it access to that repository.
3. **Environment:** they create a new environment with **Network access** set to **Full**, used only for this project. The default level, **Limited**, allows a fixed list of sites that doesn't include the scan sites.
4. **Session:** they start a new session with that repository and environment, and paste the cloud prompt from section 10.

Check these yourself at the start:
- **No repository connected, or a test push fails:** guide the user through steps 1 and 2, and don't download anything large yet. Work that can't be pushed can be lost. If this session can't be connected to the repository, tell them to start a new one with step 4.
- **Sites blocked:** follow the first row of the table in 9.4.
- **This file was attached or pasted but isn't in the repository:** save it there as `BRIEF.md` and push it.
- **This is a normal chat, not a Claude Code session:** say so, and guide the user through steps 1 to 4.

If a button has a different name from the one written here, ask the user what they see or for a screenshot, and don't guess.

**What the user has to do in the cloud part:** this setup, and approving the scans and the alignment images. You do everything else.

### 9.1 Find out where you are
At the start of every session:
1. Read `BRIEF.md`, then `HANDOFF.md` if it exists. `HANDOFF.md` is the truth about progress.
2. Check whether you are in a cloud session or on the user's laptop. If you can't tell, ask.
3. Say in two or three lines: where we are, what you'll do now, and whether you need anything.

Create these two files in the first session:
- `CLAUDE.md`: a short note telling every future session to follow steps 1-3 above.
- `HANDOFF.md`: current phase, what is done, what failed and why, decisions the user made, where each file came from with its licence, what is missing, and **the exact next step**.

### 9.2 How to talk to the user
- They may be on a phone. Keep messages short, with the result first.
- When they need to do something, give numbered steps with the exact button names, one task at a time.
- When there is a choice, give two or three options, recommend one, and say what each costs in time, download size or quality.
- Put pictures in a `previews/` folder as PNG files and push them, so they can be opened on GitHub from a phone. Combine them into a few large, labelled sheets.
- Never say something works unless you tested it. Say what you tested and what you didn't.

### 9.3 Cloud session: the steps
1. **Access test.** Before any large download, request a small piece from every source in section 4, including the final download host, because some sites redirect elsewhere. Show a short table: source, reachable or not, size, licence.
2. **3D models first.** Download BodyParts3D, write the coverage report, and export the head and hand skeletons. **Push.** This alone unlocks Phase 1.
3. **Other layers.** Muscles, tendons, vessels, brain, eyes. **Push.**
4. **Scans, one at a time:** head CT, head MRI, hand MRI. Download, crop to the area we need, shrink, delete the raw file. **Push after each.**
5. **Alignment.** Align, make the check images, ask for approval. **Push.**
6. **Viewer and handoff.** Build the plain viewer, complete `HANDOFF.md`, and give the user the laptop steps from 9.5.

Rules for the cloud:
- The machine has about 4 processors, 16 GB of memory and 30 GB of disk. Check free space before each large download.
- It pauses when idle and can later be wiped. Anything not pushed can be lost, so push after every step above.
- Don't sit waiting on a question if other useful work can continue.
- Never commit raw downloads. Add them to `.gitignore`. Keep every file under 100 MB (GitHub's limit) and all finished data under about 300 MB.
- Save every download and processing step as a script, so it can be repeated on the laptop.
- Push to one branch and tell the user its name. At the end, explain how to merge it, or merge it if they ask.
- Don't start Phase 1 in the cloud, because there is no webcam or real graphics card there.

### 9.4 If something fails
Try a fix twice. If it still fails, write it in `HANDOFF.md`, move on to work that doesn't depend on it, and tell the user.

| Problem | What to do |
|---|---|
| **A site is blocked** (often error 403 or "host not allowed") | This is the environment's network setting, not the site. Try to propose an environment change for the user to accept. Otherwise guide them: open the session's **⋯** menu, choose **Edit environment**, then **Network access**, and pick **Full**, or keep **Limited** and add the domains you list for them under **Allowed domains**. Wait a minute and retest. If it's still blocked, start a new session from the pushed branch. Never use an unofficial copy of the file to get around a block |
| **A site is down or a link has moved** | Look for the new official address. Retry later in the session |
| **BodyParts3D can't be downloaded** | This is the only source that blocks Phase 1. Tell the user at once. Options: retry later, download it on the laptop (9.6), or ask to use Z-Anatomy and explain its share-alike licence |
| **A scan can't be used** (blocked, wrong licence, face removed, poor quality) | Move to the next candidate. Head MRI: Lüsebrink, then ICBM average, then Visible Human MRI. Head CT: Visible Human male, then female. Hand MRI: another person or pose in the USC set. Then search for other official, free sources |
| **No usable scan for one part** | Carry on without it. Leave a clear empty slot for it in the code, use the Anatomy look there, and say so. Don't generate a fake scan unless the user agrees |
| **Alignment looks wrong** | Show the images and the error in mm. Try another method or scan. If it's still poor, offer: a) use the scan only when the model is held, with its own outline, b) use the Anatomy look, c) keep trying with a time limit. Recommend one |
| **Out of disk or memory** | Process one scan at a time, crop first, use a lower resolution, delete raw files |
| **Files too big for GitHub** | Compress more, lower the resolution slightly, or split by region. Check the quality before and after |
| **Can't push to GitHub** | Stop downloading. Help the user check that the Claude GitHub App has access to this repository. Nothing is safe until a push works |
| **The session stops, expires or hits a usage limit** | The next session reads `HANDOFF.md` and continues from the last push. Don't repeat finished work |
| **The cloud doesn't work at all** | Switch to the laptop-only route in 9.6 |

### 9.5 How the cloud part ends
Tell the user which of these happened:

- **A. Everything worked.** Models and scans are ready. Go to the laptop, Phase 1.
- **B. Models worked, some or all scans didn't.** **Still go to the laptop and start Phase 1.** Scans aren't needed until Phase 3. List what is missing and how to get it later.
- **C. Models failed.** Laptop-only route, 9.6.

Then give them these steps, filled in with the real repository and branch:
1. On the laptop, install Git, Node.js and Claude Code if they're missing.
2. Download the project with `git clone`, and state its size first. Use a shallow clone to save data.
3. Put the old X-ray project in `previous-xray`, and the webcam clip in `test-clip`.
4. Open Claude Code in that folder and paste the laptop prompt from section 10.

Starting fresh from `HANDOFF.md` is the main route. Moving the conversation itself with `/teleport` is optional.

### 9.6 Laptop-only route for slow internet
Use this if the cloud fails. The aim is to start Phase 1 with as little downloading as possible.

1. Check the exact size of each file first and tell the user. Ask before any download over 200 MB.
2. Download in this order: program packages and tracking models, then BodyParts3D, then nothing else until Phase 1 is approved.
3. For large files, write a script that can resume after a lost connection and checks the finished file. The user can run it overnight.
4. Later, for scans, choose the small options first:
   - **Head CT:** only the head slices from the Visible Human Project, not the whole body.
   - **Hand MRI:** only one person in one open-hand pose.
   - **Head MRI:** the ICBM average (about 57 MB) or the Visible Human head MRI. The detailed Lüsebrink file is 1.64 GB, so offer it only as an overnight upgrade.
5. Do the alignment on the laptop, then continue with the phases as normal.
6. Make sure everything then runs without internet, including the tracking models.

### 9.7 Laptop sessions
- Follow section 6 from Phase 1, one phase at a time, with the user testing on their webcam.
- Check first that Chrome uses the gaming graphics card and not the built-in one, and explain how to switch if it doesn't.
- Commit after every approved step, and update `HANDOFF.md` at the end of every session.
- If the frame rate is low, measure what is slow before changing anything. Reduce in this order: how often masks run, tracking resolution, hidden layers, model detail. Ask before removing a feature.

## 10. Prompts

### Cloud session
> Read BRIEF.md fully, starting with section 9. This is the cloud session. Create CLAUDE.md and HANDOFF.md, check the setup in 9.0, then do the steps in 9.3 in order, starting with the access test. Push after every step. If something fails, follow 9.4 and guide me from here, because I'm on my phone and won't be going back to the chat where this was planned. Don't start Phase 1.

### Laptop session
> Read CLAUDE.md, HANDOFF.md and BRIEF.md. This is my laptop. Tell me where we are and what is missing. If there is a `previous-xray` folder, study it and tell me what is worth reusing. Then write a short plan for Phase 1 and start it. Stop when it's ready for me to test on my webcam.

### Laptop session, if the cloud failed
> Read BRIEF.md fully, starting with section 9, and HANDOFF.md if it exists. The cloud route failed, so follow the laptop-only route in 9.6. My internet is slow: tell me the size of every download first, and get me to Phase 1 with as little downloading as possible.

### Any time, if I'm lost
> Read HANDOFF.md and tell me in five lines: where we are, what is blocked, and the one thing I should do next.
