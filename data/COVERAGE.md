# Anatomy coverage

Source: BodyParts3D 4.0, plus 52 face, scalp and chewing muscles and finer hand meshes from BodyParts3D 3.0. Same archive, same licence (CC BY 4.0).

| Region | skin | skeleton | muscles | vessels | brain | eyes |
|---|---|---|---|---|---|---|
| Head | 1 | 65 | 144 | 151 | 112 | 95 |
| Left hand | 1 | 29 | 34 | 41 | - | - |
| Right hand | 1 | 29 | 34 | 43 | - | - |

## Head

**Found:** frontal bone, occipital bone, parietal bone, temporal bone, sphenoid, ethmoid, maxilla, mandible, zygomatic bone, nasal bone, lacrimal bone, palatine bone, inferior nasal concha, vomer, hyoid, masseter, temporalis, medial pterygoid, lateral pterygoid, orbicularis oculi, orbicularis oris, frontalis, buccinator, zygomaticus major, internal carotid artery, middle cerebral artery, ophthalmic artery, superior rectus, superior oblique, optic nerve, cerebellum, corpus callosum, hippocampus, thalamus.

**Missing from both releases:** external carotid, left facial artery, superficial temporal artery, maxillary artery, internal jugular vein, facial vein, sagittal sinus, falx, parotid, facial nerve, trigeminal, third secondary molar, malleus, cochlea, external ear.

## Hand

**Found:** scaphoid, lunate, triquetral, pisiform, trapezium, trapezoid, capitate, hamate, metacarpal bone, distal phalanx, flexor digitorum profundus, flexor digitorum superficialis, extensor digitorum, lumbricals, dorsal interossei, palmar interossei, flexor retinaculum, superficial palmar arterial arch, deep palmar arch, dorsal venous network.

**Missing from both releases:** extensor retinaculum, median nerve, ulnar nerve, nail.

## Notes

- The source model has one mesh per forearm muscle, tendon included. Tendon colour is blended in by height near the wrist, so the exact muscle-tendon junction is approximate.
- Labels contradicting the position (left/right swapped) were corrected by position; the original label is kept as `source_name` in `parts.json`:
  - hand_right: "Left flexor pollicis brevis" is now "Right flexor pollicis brevis"
  - hand_left: "Right flexor pollicis brevis" is now "Left flexor pollicis brevis"
  - head: "Brachium of left superior colliculus" is now "Brachium of right superior colliculus"
  - head: "Brachium of right superior colliculus" is now "Brachium of left superior colliculus"
  - head: "Right middle pharyngeal constrictor" is now "Left middle pharyngeal constrictor"
  - head: "Left middle pharyngeal constrictor" is now "Right middle pharyngeal constrictor"
- Hand structures named only on one side: left none; right medial proper palmar digital artery of middle finger, medial proper palmar digital artery of ring finger.
- Both hands are separate meshes in the source. Nothing was mirrored by this project.
