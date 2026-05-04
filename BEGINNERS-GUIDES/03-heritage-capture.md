# Heritage Artifact Capture — Beginner's Guide

> **Document ancient marks, carvings, and faded text on stone, wood, leather, and paper.**
> This guide assumes no prior experience with photography or imaging software.

---

## What This Tool Does

When you're studying old carvings, scratched glyphs, or faded writing on artifacts, they're often hard to see with the naked eye. This tool helps by:

1. Taking photos under different lighting angles (raking light)
2. Creating enhanced images that reveal hidden marks (contrast, edge detection, embossing)
3. Showing which areas change most when lighting changes (shadow variance — reveals depth)
4. Finding candidate marks automatically
5. Scoring confidence for each mark
6. Providing a field checklist so you don't miss anything

It's designed for archaeologists, historians, conservators, and anyone documenting cultural heritage objects.

---

## Before You Start

You need:
- A camera (phone camera is fine for most objects)
- A light source you can move around (desk lamp, flashlight, or phone flashlight)
- A computer with Python installed
- About 30 minutes for setup

---

## Step 1: Download the Tool

```bash
git clone https://github.com/zhilsinger/ocr-book-tools.git
cd ocr-book-tools/heritage-capture
```

---

## Step 2: Install Python Tools

```bash
pip install --break-system-packages opencv-python numpy
```

If you get an error about "externally-managed-environment":

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install opencv-python numpy
```

---

## Step 3: Photograph Your Artifact

This is the most important step. Good photos = good results.

### What you need:
- Your artifact on a stable surface
- A light source you can move around
- A way to keep your camera still (tripod, stack of books, or just steady hands)
- A ruler or coin for scale
- Something to write with (for notes)

### The capture sequence (do this for every object):

**Step A — Before you start:**
- [ ] Write down: what is this object? (Object ID)
- [ ] Take a photo of your written label
- [ ] Take a photo showing the WHOLE object
- [ ] Place a ruler or coin next to it and take a photo (for scale)
- [ ] Write down: what material is it? (stone, wood, leather, paper?)
- [ ] Write down: where is it from?

**Step B — Normal photos:**
- [ ] Take a photo from directly in front
- [ ] Take photos from slight angles (so you can see the surface)
- [ ] Take a close-up of any interesting marks (get as close as your camera focuses)

**Step C — Raking light photos:**
> **What is raking light?** It's light that skims across the surface at a very shallow angle — almost parallel to the surface. It casts shadows in every tiny groove and scratch, making them visible.

1. Turn off all other lights (dark room works best)
2. Hold your light at a VERY shallow angle — almost touching the surface
3. Take photos with the light coming from:
   - [ ] The left side
   - [ ] The right side
   - [ ] The top
   - [ ] The bottom
   - [ ] Each of the four corners (diagonal)

That's 8 raking-light photos. They don't need to be perfect — just try to keep the camera in the same position for all of them.

**Step D — After capture:**
- [ ] Check: are the photos sharp? (zoom in to verify)
- [ ] Check: did you get all the angles?
- [ ] Copy all photos to a folder on your computer
- [ ] Write down anything uncertain ("camera may have moved between shots," "light was uneven")

### Material-specific tips:

**Stone**: Raking light is your best friend. The surface texture of stone means even shallow marks cast clear shadows. Try multiple light angles.

**Wood**: Watch out for wood grain — it can look like writing! Compare marks against the grain direction. Real marks often cut across the grain.

**Leather/Parchment**: Use soft, even lighting. UV or infrared light (if you have it) can reveal faded ink. Don't press or flatten the surface — document wrinkles as they are.

**Paper/Old Books**: A flatbed scanner works better than a camera if the item is flat and not fragile. If it IS fragile, use a camera on a copy stand (or just hold it very steady).

---

## Step 4: Organize Your Photos

Create a folder for each object:

```
projects/object_0001/
├── raw/
│   ├── visible/    # Normal photos go here
│   └── raking/     # Raking light photos go here
├── processed/
└── metadata/
```

Copy your photos into the right folders. Name them clearly:

```
object_0001_visible_front.jpg
object_0001_raking_left.jpg
object_0001_raking_right.jpg
object_0001_raking_top.jpg
object_0001_raking_bottom.jpg
```

---

## Step 5: Generate Enhancement Layers

This creates different views of your artifact that reveal different features:

```bash
python3 scripts/04_enhancement_layers.py enhance projects/object_0001/raw/visible/object_0001_visible_front.jpg --output projects/object_0001/processed/enhanced/
```

This creates 7 enhanced images in the output folder:

| File | What It Shows |
|------|--------------|
| `01_gray.png` | Grayscale version (removes color distraction) |
| `02_autocontrast.png` | Enhanced contrast (makes marks pop) |
| `03_clahe.png` | Local contrast enhancement (reveals detail in shadows AND highlights) |
| `04_edges.png` | Edge detection (outlines of marks) |
| `05_emboss.png` | Relief-like view (makes depth visible) |
| `06_inverted.png` | Negative image (sometimes reveals things you missed) |
| `07_sobel_magnitude.png` | Edge strength map (shows all edges, strong and weak) |

Open each one and compare. Different images reveal different things — there's no single "correct" view.

---

## Step 6: Create a Shadow Variance Map

This is the most powerful tool. It shows which pixels change the most when you move the light — those are usually intentional marks.

```bash
python3 scripts/04_enhancement_layers.py variance projects/object_0001/raw/raking/ --output projects/object_0001/processed/enhanced/shadow_variance_map.png
```

**How to read it:**
- **Bright areas** = surface features that react to light (likely intentional marks)
- **Dark areas** = flat, featureless surface (background)
- **Linear bright features** = grooves, scratches, or carved lines

---

## Step 7: Create a Raking Light Difference Image

This subtracts opposite lighting angles to reveal surface relief:

```bash
python3 scripts/04_enhancement_layers.py diff projects/object_0001/raw/raking/object_0001_raking_left.jpg projects/object_0001/raw/raking/object_0001_raking_right.jpg --output projects/object_0001/processed/enhanced/raking_difference.png
```

Marks that cast shadows in one direction but not the other become very visible.

---

## Step 8: Find Candidate Marks Automatically

```bash
python3 scripts/04_enhancement_layers.py marks projects/object_0001/processed/enhanced/shadow_variance_map.png --output projects/object_0001/processed/overlays/
```

This creates:
- `candidate_marks_overlay.png` — Your image with green rectangles around possible marks
- `candidate_marks.json` — A list of all found marks with their positions and sizes

**Important**: This is an ASSISTANT, not an authority. It finds things that MIGHT be marks. You (or a domain expert) must review them. The tool can't tell the difference between an intentional glyph and a natural scratch.

---

## Step 9: Score Confidence

Open the confidence scoring tool to see the checklist and scoring system:

```bash
python3 scripts/confidence_scoring.py
```

This prints:
- The field capture checklist (use it for every new object)
- Positive evidence weights (what increases confidence)
- Negative evidence weights (what decreases confidence)
- Recommended starting plan

**How confidence scoring works:**

Each mark gets points for:
- + Visible in normal photo
- + Visible in raking light difference
- + Visible in shadow variance map
- + Visible in RTI (if you have it)
- + Visible in photogrammetry depth map (if you have it)
- + Matches a known glyph from your reference library
- + Matches a known tool mark

Points are subtracted for:
- - Only visible in one image
- - Follows natural grain/crack pattern
- - Disappears under opposite lighting
- - Inconsistent with neighboring marks

---

## Step 10: Build Your Reference Library

The best way to get better at identifying marks is to create your own reference samples.

For each material type you study:
1. Get a sample of the same material
2. Use the same tool type (bone stylus, metal chisel, etc.)
3. Make controlled marks: shallow, medium, and deep
4. Photograph them using the exact same capture sequence
5. Store them in `reference_libraries/`

Example:
```
reference_libraries/
├── known_glyphs/       # Photos of known letters/symbols
├── known_scripts/      # Photos of known writing systems
├── tool_mark_samples/  # Test marks made with specific tools
└── material_baselines/ # Photos of unmarked material for comparison
```

---

## Troubleshooting

### "No module named 'cv2'"
OpenCV isn't installed. Run Step 2 again.

### Photos are blurry
Use a tripod, stack of books, or rest your elbows on a table. Raking light photos need the camera to be very still.

### Shadow variance map is all dark or all bright
Your photos might not be aligned (camera moved between shots). Try again, keeping the camera in the same position. Use a tripod if possible.

### Candidate mark detector finds too many marks
Lower the sensitivity by increasing the minimum area: add `--min-area 50` (default is 20).

### Candidate mark detector finds too few marks
Lower the minimum area: `--min-area 10`. But beware — this will also find noise and dust.

### The enhanced images look weird or unnatural
That's intentional! Enhancement images are not meant to look "normal." They're designed to reveal features the naked eye misses. Always keep the original photos — enhanced images are interpretive tools, not replacements.

### I can't tell if it's a real mark or a scratch
This is the hardest part of the work. When in doubt:
- Compare against the grain direction (real marks often cut across grain)
- Check multiple lighting angles (real marks cast consistent shadows)
- Consult a domain expert
- Mark it as "uncertain" — it's better to be honest than to guess

---

## Quick Reference

```bash
# Generate all enhancement layers for one image
python3 scripts/04_enhancement_layers.py enhance photo.jpg --output processed/enhanced/

# Create shadow variance map from raking photos
python3 scripts/04_enhancement_layers.py variance raw/raking/ --output processed/enhanced/shadow_variance.png

# Create left-right difference image
python3 scripts/04_enhancement_layers.py diff left.jpg right.jpg --output processed/enhanced/diff.png

# Find candidate marks
python3 scripts/04_enhancement_layers.py marks variance_map.png --output processed/overlays/

# View field checklist and confidence scoring
python3 scripts/confidence_scoring.py
```

---

## The Golden Rules

1. **Never overwrite original photos.** Keep RAW, MASTER, and DERIVATIVE copies.
2. **Enhanced images are interpretations, not facts.** Label them as such.
3. **Multiple evidence layers beat one fancy scan.** Visible + raking + shadow variance is better than any single method.
4. **When in doubt, say so.** "Uncertain" is a valid and important answer.
5. **Start with reference samples.** Known marks on known materials teach you what to look for.
