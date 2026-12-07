# Procedural Pixel-Art Character Portrait Engine

## Project plan, architecture and continuation guide

**Project directory:** `char_image_gen`  
**Primary environment:** Windows, VS Code, Python 3.13  
**Target output:** 128 × 128 pixel-art, front-facing, head-and-shoulders character portraits  
**Intended integration:** D&D 3.5 settlement simulator written in Python/Django

---

# 1. Project purpose

Build a reusable Python engine that creates small pixel-art character portraits by **compositing independent graphical layers**. The engine should be able to create many visually distinct inhabitants for a D&D settlement simulator while keeping asset storage, rendering, and character appearance data manageable.

The portraits represent the character from the front, from the upper torso upwards. Legs, footwear, full-body animation and unseen parts of clothing are outside the project's scope.

The engine will assemble portraits from a library of reusable components, such as anatomy, facial features, hair, markings, clothing and accessories. The final portrait should be reproducible from a saved appearance specification and the relevant asset-library version.

## Firm architectural decision

**Use layered, procedural characters. Do not use an image-generation model to create complete character portraits at runtime.**

AI may be used during asset authoring to create individual reusable components or controlled asset sheets. Those outputs will be extracted, normalised, inspected and registered in the asset library. The running portrait generator will use Python/Pillow only; it will not require an LLM or image-generation model.

The intended division of responsibilities is:

- **Settlement simulator:** supplies character facts, family relationships, culture, occupation, organisation membership and other world data.
- **Appearance system:** determines the character's visual traits and selected equipment/markings.
- **Asset catalogue:** describes available artwork and its compatibility, placement, palette and rendering metadata.
- **Renderer:** composites selected assets into a 128 × 128 PNG.
- **Django integration:** eventually stores the appearance specification and generated portrait, and requests regeneration when appropriate.

---

# 2. Scope and supported D&D races

## Initial race scope

Support the seven standard player-character races in the D&D 3.5 Player's Handbook:

1. Human
2. Dwarf
3. Elf
4. Gnome
5. Half-elf
6. Half-orc
7. Halfling

Dragonborn, tieflings, supplementary-book races, subraces and monster races are not part of the initial scope.

## Extensibility requirement

The engine must not hardcode the seven initial races into its rendering logic. Race information should be data-driven through race definitions and anatomy profiles.

Adding a race should normally involve:

- adding a race-definition file;
- providing or reusing an anatomy profile;
- adding the necessary graphical assets;
- specifying compatible features, palettes, clothing and accessories.

A genuinely new anatomy type may require a new anatomy profile or new renderer capability, but should not require a separate portrait-generation engine.

## Separate three concepts

Keep these concepts distinct:

- **Race/ancestry:** the character's D&D race, e.g. dwarf.
- **Anatomy profile:** the physical template used to render the head, face, ears and other anatomy.
- **Visual traits:** the particular characteristics of this individual, e.g. broad nose, grey hair, scar, clan tattoo.

For example, a half-elf can use a humanoid anatomy profile with a race-specific feature configuration. A future goblin could introduce a goblinoid anatomy profile without replacing the renderer.

Small/Medium game size should not mechanically shrink the head in a 128 × 128 portrait. The portrait should keep the face readable and represent differences through proportions and anatomy rather than simply scaling the whole character down.

---

# 3. Portrait format and art direction

## Fixed output format

- Canvas: **128 × 128 pixels**.
- View: directly front-facing (a very slight stylised turn may be considered later, but front-facing is the baseline).
- Composition: head, neck, shoulders and upper torso.
- Final background: configurable; individual components normally use transparency.
- Main asset format during editing: PNG, usually RGBA.
- Final portrait format: optimised PNG. Indexed-colour output may be used after compositing if it preserves the intended quality.

## Visual style

Initial target: detailed, 16-bit-inspired fantasy RPG pixel art.

- Crisp pixel edges and coherent pixel clusters.
- No blur or smooth anti-aliasing in the authored pixel art.
- Consistent dark outlines.
- Consistent lighting direction, initially upper-left.
- Controlled colour ramps for skin, hair, cloth, leather and metal.
- Shared visual language across all races and assets.
- Aim initially for a shared palette of approximately 32–48 colours, then test whether particular portraits can use smaller indexed palettes without losing important detail.

Do not treat these values as immutable if a test portrait demonstrates that a change improves the result. Consistency is more important than a particular colour count.

## Provisional coordinate guide

The current layout guide uses these approximate regions:

| Region | Approximate bounds (x1, y1) to (x2, y2) |
|---|---|
| Head | (36, 8) to (91, 82) |
| Face | (42, 27) to (85, 78) |
| Ears | (23, 39) to (104, 68) |
| Neck | (50, 76) to (77, 101) |
| Shoulders / torso | (8, 91) to (119, 127) |
| Vertical centre line | x = 64 |
| Eye guide | approximately y = 50 |
| Nose guide | approximately y = 64 |
| Mouth guide | approximately y = 74 |

These are **provisional guides**, not strict limits. They must be reviewed and refined once the first real head and face assets exist. Different anatomy profiles may use different boundaries and anchor points.

## Coordinate convention

- Image origin `(0, 0)` is the top-left pixel.
- X increases to the right; Y increases downwards.
- Pixel coordinates and bounding boxes must be documented consistently.
- The 128 × 128 canvas is the shared reference coordinate system for full-canvas assets.

---

# 4. Layered character model

The portrait is assembled from separate elements. A character's appearance specification selects assets and parameters; the compositor draws those elements in a defined order.

## Main asset families

### Anatomy

- Head bases and face shapes.
- Jaw and chin structures.
- Ears.
- Neck and visible anatomical transitions.
- Anatomy-profile-specific details (for example, non-human noses or facial structures).

### Facial features

Keep facial features independently selectable:

- Eyes (initially both eyes together as one asset; separate left/right eyes can be added later if required).
- Eyebrows.
- Nose.
- Mouth/lips.
- Other details such as wrinkles can be separate overlays or feature details.

This is important for family resemblance: two related characters can share a nose trait but have different eyes, mouths and expressions.

### Skin and colour

- Skin tone and shading palettes.
- Race/anatomy-compatible skin or surface treatments (for example, scales or unusual skin colours if later supported).
- Recolourable material palettes for hair, clothing and accessories.

Prefer palette swapping where practical instead of drawing a duplicate asset for every colour.

### Hair

- Rear hair.
- Front hair/fringe.
- Hairstyles and hair accessories.
- Facial hair: beards, moustaches and sideburns.

A hairstyle may need more than one rendering component, especially where it passes behind and in front of the head or shoulders.

### Markings and makeup

Keep different origins distinct:

- **Natural:** freckles, birthmarks, moles, natural skin details.
- **Acquired:** scars, wounds, personal tattoos and piercings.
- **Cultural:** clan markings, religious symbols, traditional face paint, war paint and similar community practices.
- **Makeup/temporary:** eyeshadow, lipstick, temporary paint, dirt, bruises and temporary injuries.

Cultural markings should be associated with an appropriate culture, clan, religion or organisation where the settlement simulator has that information. They are not automatically genetic traits.

### Clothing

Only clothing visible in a head-and-shoulders portrait is needed. There is no need to model trousers, legs, footwear or unseen parts of garments.

Use compatible clothing categories/layers, rather than one mutually exclusive clothing choice:

- Base clothing: visible underlayers, shirts, tunics, blouses.
- Body garments: vests, robes or other visible garments.
- Armour: leather protection, chainmail, breastplates and visible shoulder/torso protection.
- Outerwear: coats, surcoats and similar garments.
- Cloaks/mantles: may have rear and front components because parts can appear behind the shoulders and over the chest.
- Neckwear/collars: scarves, collars and similar visible elements.
- Headwear: hats, hoods, helmets and circlets.

A garment can consist of multiple asset parts (e.g. cloak-back, cloak-front, clasp). The renderer only needs the parts visible from the front.

### Accessories

Accessories use equipment slots and conflict rules. Examples of initial slots:

- Eyes: glasses, blindfold, monocle (with explicit conflicts; glasses and blindfold cannot coexist).
- Left ear and right ear: earrings and ear cuffs, potentially allowing limited multiple items.
- Nose: nose ring/piercing, subject to capacity rules.
- Mouth: lip piercing, subject to capacity rules.
- Neck: necklaces and pendants, potentially multiple items.
- Head: circlets or ornaments, usually limited.
- Hair: hairpins and ornaments.
- Face: masks and other face-covering items.

Slot occupancy, capacity and conflict rules must be validated before rendering.

---

# 5. Family resemblance and character history

The portrait renderer should not decide family genetics or cultural traditions. It should render traits supplied by the appearance/simulation layer.

## Inherited traits

The settlement simulator or a separate appearance-generation module can determine inherited traits from parents. Examples include:

- Nose family/shape.
- Jaw or chin shape.
- Eye shape or spacing.
- Hair characteristics.
- Skin/complexion traits where appropriate to the setting and ancestry.

Inheritance does not need to be a realistic genetics simulator. Weighted inheritance and family-specific visual traits are sufficient. Siblings should be recognisably related, but not identical.

Store the resolved trait on the individual character. Do not rely only on a random seed to recreate it, because rules and asset libraries may change.

## Cultural and acquired traits

- Clan tattoos may be assigned through clan membership or family tradition.
- Religious markings may be assigned through religious affiliation or a life event.
- Scars may result from character history or simulation events.
- Makeup and temporary markings may change over time.

The appearance system should record why a marking exists if that information matters to the campaign. The renderer only needs its asset ID, placement and visual parameters.

---

# 6. Asset-authoring workflow using AI

AI is an **asset-creation aid**, not the runtime portrait creator.

## Proposed workflow

1. Define the required asset category and exact intended use.
2. Provide a visual reference and a tightly controlled prompt/style specification.
3. Generate an individual component or an asset sheet with clearly separated components.
4. Inspect the result. Reject components with inconsistent pixel scale, perspective, outlines, palette or anatomy.
5. Extract/crop individual components using Python where the sheet layout is sufficiently controlled.
6. Remove background and establish transparency where appropriate.
7. Normalise canvas dimensions, position and palette.
8. Inspect and, when needed, correct the component in Pixelorama.
9. Save the finished asset under a stable filename.
10. Register it in `assets/catalog.json` with metadata.
11. Run asset validation tests.

## Important constraints

Image models can create attractive but inconsistent pseudo-pixel art. They may also fail to align components exactly. Therefore:

- Do not assume generated assets are ready for use without inspection.
- Prefer generating small, clearly separated component sheets over complicated sheets with many tiny parts.
- Use reference images/style sheets to maintain consistency.
- Use Python for repetitive cropping, resizing and palette processing.
- Use Pixelorama for inspection and occasional manual corrections; drawing skill is not a prerequisite.
- Begin with one asset at a time to establish a reliable process before generating large batches.

The specific AI image-generation tool/model and automation workflow have **not yet been selected or implemented**.

---

# 7. Asset file and metadata architecture

## Image asset format

Initial standard:

- Individual assets are PNG.
- Components normally have transparent backgrounds (RGBA).
- Prefer full-canvas 128 × 128 aligned component images initially because they are easy to composite and align.
- Small local sprites/overlays may be introduced where they are more convenient, but must have explicit anchor/placement metadata.
- Optimisation (sprite sheets, cropped bounding boxes, indexed PNG) should follow after the basic renderer works. Do not optimise prematurely.

## Asset directories

The existing project has an initial directory structure. The intended logical organisation is:

```text
assets/
├── anatomy/
│   ├── shared_humanoid/
│   ├── human/
│   ├── elf/
│   ├── dwarf/
│   ├── gnome/
│   ├── halfling/
│   ├── half_elf/
│   └── half_orc/
├── facial_features/
│   ├── eyes/
│   ├── eyebrows/
│   ├── noses/
│   ├── mouths/
│   └── ears/
├── hair/
│   ├── hairstyles/
│   └── facial_hair/
├── skin_palettes/
├── markings/
│   ├── natural/
│   ├── acquired/
│   └── cultural/
├── makeup/
├── clothing/
│   ├── base/
│   ├── garments/
│   ├── armor/
│   ├── outerwear/
│   ├── cloaks/
│   └── headwear/
├── accessories/
│   ├── eyes/
│   ├── ears/
│   ├── nose/
│   ├── mouth/
│   ├── neck/
│   ├── hair/
│   ├── head/
│   └── face/
├── backgrounds/
├── race_definitions/
├── palettes/
├── guides/
└── catalog.json
```

This is the intended logical layout; directory names may be adjusted as implementation becomes clearer.

## Catalogue

A central `assets/catalog.json` describes every registered asset. The catalogue should eventually contain:

- schema version;
- canvas and coordinate conventions;
- stable asset ID;
- relative file path;
- category/subcategory;
- anatomy compatibility;
- placement or anchor;
- rendering order/layer group;
- palette/material information;
- slots, capacities and conflicts where relevant;
- optional tags, provenance and authoring notes.

Do not overload the catalogue with individual character appearance data. The catalogue describes **available artwork**; the appearance specification describes **what a particular character uses**.

A minimal starting catalogue was proposed but has not yet been created/validated:

```json
{
  "schema_version": 1,
  "canvas": {
    "width": 128,
    "height": 128,
    "coordinate_origin": "top_left",
    "background": "transparent"
  },
  "asset_rules": {
    "format": "PNG",
    "color_mode": "RGBA",
    "alignment": "full_canvas"
  },
  "assets": []
}
```

---

# 8. Rendering and appearance architecture

## Appearance specification

Each character should have a saved, structured appearance specification independent of the image. It should contain resolved choices such as:

- race/anatomy profile;
- head template;
- facial traits and selected feature variants;
- skin palette;
- hair and facial hair;
- markings/makeup;
- clothing selections;
- accessory selections;
- expression;
- background;
- generator/appearance version and optional seed.

The resolved specification should be persisted. Do not rely on a seed alone: changes to random-selection rules or assets could otherwise change an old character's appearance.

## Compositor

The Python/Pillow renderer will:

1. Load and validate the asset catalogue.
2. Read a character appearance specification.
3. Verify that selected assets exist and are compatible.
4. Validate clothing combinations and accessory slots/conflicts.
5. Create a 128 × 128 working canvas.
6. Render the background and selected components in semantic order.
7. Apply palette swaps/tinting where supported.
8. Export the final portrait PNG.

Do not treat the current Pixelorama editing layer stack as the final renderer architecture. Pixelorama layers are convenient for editing artwork. The Python compositor needs its own semantic rendering order and may split one logical garment/hairstyle into multiple visual components.

## Suggested logical rendering groups

A likely order, subject to refinement with real artwork:

1. Background.
2. Rear clothing/outerwear elements.
3. Body and shoulders.
4. Base clothing.
5. Armour/body garments.
6. Rear hair and rear portions of headwear.
7. Neck and head base.
8. Ears.
9. Facial features (eyes, eyebrows, nose, mouth).
10. Facial hair.
11. Front hair.
12. Front outerwear/collars/clasps.
13. Headwear front elements.
14. Markings and makeup at appropriate depths.
15. Accessories at appropriate depths.

This is a conceptual order, not a rigid final list. Some elements (e.g. scars) must appear over skin but under hair; some masks cover facial features; cloak components can appear both behind and in front. The asset metadata must allow such distinctions.

## Determinism

The same saved appearance specification, catalogue version and renderer version should produce the same image. Randomness should be seeded during initial appearance creation, then resolved selections should be stored.

---

# 9. Development roadmap

The project should be built incrementally. Each stage must produce something testable before moving on.

## Stage 1 – Development environment (completed)

- Windows and VS Code.
- Python 3.13.8.
- pip 26.3.
- Project virtual environment `.venv`.
- Pillow 13.0.0 installed in the active virtual environment.
- Git installed/configured.
- GitHub repository created and local project pushed.

## Stage 2 – Project structure and documentation (completed)

- `char_image_gen` project folder.
- Initial asset, project, source and test directories.
- `README.md` and supporting README files.
- `.gitignore`.
- `requirements.txt` and `SETUP.md` were created and added by the user.
- Project structure committed to GitHub.

## Stage 3 – Pixelorama template (completed)

- Pixelorama installed and switched to English.
- `projects/portrait_template.pxo` created and saved.
- Current Pixelorama editing stack has 18 layers:

```text
01_BACKGROUND
02_REAR_ELEMENTS
03_BODY_SHOULDERS
04_BASE_CLOTHING
05_ARMOR_GARMENTS
06_OUTERWEAR_FRONT
07_NECK
08_HEAD_BASE
09_EARS
10_EYES
11_EYEBROWS
12_NOSE
13_MOUTH
14_FACIAL_HAIR
15_FRONT_HAIR
16_HEADWEAR
17_MARKINGS_MAKEUP
18_ACCESSORIES
```

This is an editing template, not necessarily the final runtime rendering order. Eyes, eyebrows, nose and mouth were deliberately split into separate layers because they must be independently reusable and may carry inherited traits.

## Stage 4 – Layout guide (completed)

- `assets/guides/` directory created.
- `src/portrait_engine/create_layout_guide.py` created.
- Running the script successfully generated `assets/guides/portrait_layout_guide.png`.
- The guide was opened and inspected successfully in Pixelorama.
- Pillow import error was resolved by installing Pillow into the active `.venv` using `python -m pip install Pillow`.
- The user reported that the GitHub repository was up to date after this checkpoint.

## Stage 5 – Asset catalogue and first artwork (current stage)

Next tasks:

1. Create `assets/catalog.json` using the proposed minimal schema in Section 7.
2. Validate it with Python's `json` module.
3. Commit the catalogue.
4. Agree a concrete pixel-art style reference (colour ramps, outline thickness, pixel scale, lighting and facial proportions).
5. Decide the AI asset-authoring workflow/tool.
6. Generate the first human head-base asset only (no eyes, eyebrows, nose, mouth, ears, hair, beard, scars, clothing or background).
7. Extract/normalise it to 128 × 128 transparent PNG and inspect it.
8. Register it in the catalogue.

Start with one good human head base, not a large batch of assets. Validate the whole production workflow before scaling up.

## Future stages

### Stage 6 – Asset authoring pipeline

- Establish prompts/reference sheets for consistent component generation.
- Generate small asset sheets or individual components.
- Extract, crop, remove background and normalise assets with Python.
- Inspect/correct assets in Pixelorama.
- Register each accepted asset in the catalogue.

### Stage 7 – Human anatomy and facial components

- Human head templates and face shapes.
- Ears, neck/jaw transitions.
- Eyes, eyebrows, noses, mouths.
- Anchor points and compatibility rules.

### Stage 8 – Other core races

- Dwarf, elf, gnome, halfling, half-elf and half-orc anatomy/features.
- Reuse shared components where compatible.
- Add anatomy-specific assets and race definitions.

### Stage 9 – Hair, markings and makeup

- Rear/front hairstyles and hair colours.
- Facial hair.
- Natural, acquired and cultural markings.
- Makeup and temporary appearance effects.

### Stage 10 – Clothing and accessories

- Compatible base garments, body garments, armour and outerwear.
- Separate front/rear garment components where needed.
- Accessory slots, capacities, exclusions and coverage conflicts.

### Stage 11 – Python asset catalogue loader and validator

- Load `catalog.json` and race definitions.
- Validate required fields and file paths.
- Validate asset dimensions/mode/alpha.
- Check compatibility references and slots.
- Provide clear diagnostics for missing or invalid assets.

### Stage 12 – Python compositor

- Composite selected full-canvas assets.
- Support anchor-positioned smaller components if useful.
- Apply colour palette swaps.
- Handle correct semantic render order.
- Export test portraits.

### Stage 13 – Appearance generation

- Generate appearance specifications from race, age, sex/gender fields if supplied, ancestry, culture, occupation, status and other simulator data.
- Support weighted random selection and deterministic seeds.
- Implement inherited facial traits from parents.
- Implement cultural markings from clan/religion/community membership.
- Implement acquired markings from character history.
- Ensure siblings resemble one another without becoming duplicates.

### Stage 14 – Validation, tests and variety

- Unit tests for catalogue loading, compatibility, slots and rendering.
- Generate batches of test characters.
- Inspect for visual glitches, mismatched alignment and repetitive combinations.
- Add safeguards against impossible combinations.

### Stage 15 – Storage optimisation

Only after the basic renderer works:

- Keep appearance specifications separate from image files.
- Cache rendered portraits when useful.
- Consider sprite sheets or cropped component bounds if asset count/storage warrants it.
- Test indexed-colour PNG output using a shared palette.
- Preserve source/editable assets and version metadata.

### Stage 16 – Django integration

- Store character appearance specifications in the Django database (e.g. JSONField or structured related models).
- Store generated PNG files in Django media storage, not as binary data in the database.
- Record renderer/catalogue version and optional seed.
- Generate/cache portraits after the relevant character data has been saved.
- Regenerate only when appearance-relevant data or the chosen appearance changes.
- Keep portrait generation independent of settlement simulation logic.

---

# 10. Current project environment and recurring commands

## Local project location

The user's project directory is:

```text
C:\Users\USER\Downloads\char_image_gen
```

Replace `USER` with the actual Windows account folder name if copying the path elsewhere.

## One-time setup already completed

- Python 3.13.8 installed.
- Git installed and configured.
- VS Code installed and Python extension selected/configured.
- Pixelorama installed and configured to English.
- Virtual environment created at `.venv`.
- Pillow 13.0.0 installed in that virtual environment.
- GitHub remote configured and initial push successful.

## Every new VS Code terminal session

1. Open the `char_image_gen` folder in VS Code.
2. Open Terminal → New Terminal.
3. Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, run this **in that terminal session only**:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then retry:

```powershell
.\.venv\Scripts\Activate.ps1
```

This process-scoped policy change resets when the terminal is closed. Do not change the machine-wide execution policy just for this project.

4. Confirm the environment if needed:

```powershell
python -c "import sys; print(sys.executable)"
```

The path should contain `char_image_gen\.venv\Scripts\python.exe`.

5. Confirm Pillow if needed:

```powershell
python -c "from PIL import Image; print(Image.__version__)"
```

Expected version in the current setup: `13.0.0`.

Always install dependencies using the active environment's interpreter:

```powershell
python -m pip install -r requirements.txt
```

If Pillow is missing:

```powershell
python -m pip install Pillow
```

Avoid using a bare `pip` command when diagnosing environment issues; `python -m pip` ensures installation into the Python interpreter currently running the command.

## Running the layout guide script

From the project root, with `.venv` active:

```powershell
python .\src\portrait_engine\create_layout_guide.py
```

Expected output:

```text
Portrait layout guide created successfully!
Location: ...\assets\guides\portrait_layout_guide.png
Dimensions: 128 x 128
```

Expected output file:

```text
assets\guides\portrait_layout_guide.png
```

## Routine Git workflow

Check changes:

```powershell
git status
```

Stage relevant files:

```powershell
git add .
```

Commit with a meaningful message:

```powershell
git commit -m "Describe the change"
```

Push to GitHub:

```powershell
git push
```

Do not commit `.venv/`, temporary files or generated output that is excluded by `.gitignore`. Curated source assets, Pixelorama project files, Python code, tests, catalogue definitions and documentation should normally be committed.

---

# 11. Known troubleshooting notes

## PowerShell says scripts are disabled

Error mentions `PSSecurityException` or that `Activate.ps1` cannot be loaded.

In the current PowerShell terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## `ModuleNotFoundError: No module named 'PIL'`

Usually Pillow was installed into a different Python environment.

Ensure `.venv` is active, then:

```powershell
python -m pip install Pillow
python -c "from PIL import Image; print(Image.__version__)"
```

## Script runs but prints nothing

Check whether the `.py` file is empty. A file can exist but contain zero bytes.

```powershell
Get-Item .\src\portrait_engine\some_script.py | Select-Object FullName, Length
```

If `Length` is `0`, paste/save the code in VS Code (`Ctrl+S`) before running it again.

## File is not found

Check the current directory:

```powershell
Get-Location
```

It should be the project root. Use project-relative paths from there unless a script explicitly resolves paths relative to its own file.

---

# 12. Working rules for future development sessions

1. Work one small step at a time. Explain commands and code; do not assume the user knows an unfamiliar tool or concept.
2. Give exact file paths and complete code blocks when asking the user to create or replace a file.
3. After each coding step, provide a concrete command or visual check to verify the result.
4. Do not move on until the current step works or the problem is understood.
5. Keep this plan and `SETUP.md` updated when architecture, dependencies or setup instructions change.
6. Make Git commits at meaningful milestones, not after every keystroke.
7. Keep generated portraits, editable source artwork and appearance specifications conceptually separate.
8. Prefer data-driven definitions and compatibility rules over race-specific hardcoded code.
9. Do not generate large batches of assets until one asset has passed the full workflow and is correctly aligned.
10. Keep the final portrait renderer deterministic and independent of AI services.

## How to resume this project in a new chat

Attach or provide this `PROJECT_PLAN.md` and say:

> We are continuing the `char_image_gen` project. Please read the project plan and continue from the recorded current stage. Work step by step, explain commands, and wait for me to verify each step before proceeding.

Then provide any newer status not yet reflected in this document, especially:

- current Git status/last commit;
- whether `assets/catalog.json` has been created;
- the current asset-authoring tool/workflow;
- any new assets or code added since this plan was last updated.

**Current handoff point:** Stages 1–4 are complete. Stage 5 is next. The immediate next action is to create and validate `assets/catalog.json`, then commit it. The first actual artwork should be one human head-base asset, created and inspected before generating additional assets.

---

# 13. Current file inventory (known)

The following files have been created or discussed as part of the project:

```text
char_image_gen/
├── .gitignore
├── README.md
├── SETUP.md
├── requirements.txt
├── assets/
│   ├── README.md
│   ├── guides/
│   │   └── portrait_layout_guide.png
│   ├── ... (other planned asset directories)
│   └── catalog.json              # planned; not yet created/validated
├── projects/
│   ├── README.md
│   └── portrait_template.pxo
├── src/
│   └── portrait_engine/
│       ├── __init__.py
│       └── create_layout_guide.py
└── tests/
```

This inventory reflects the conversation's project state. The filesystem and Git repository are the source of truth if any discrepancy is found.
