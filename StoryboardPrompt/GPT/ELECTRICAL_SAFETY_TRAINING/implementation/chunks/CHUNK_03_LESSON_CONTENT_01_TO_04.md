# CHUNK_03 — Four Electrical Safety Lesson Screens

## Objective
Implement the four lesson information screens using one reusable lesson presentation pattern.

## Source References
- PAGE_001 / CUT_003
- PAGE_001 / CUT_004
- PAGE_001 / CUT_005
- PAGE_001 / CUT_006

## Inputs
- Approved shared UI foundation.
- Verbatim Tip and Dialogue text in `storyboard_analysis.json`.
- Existing project-approved illustration assets, if any.

## Dependencies
- CHUNK_00 and CHUNK_01 must PASS.
- CHUNK_02 should establish the entry flow, but lesson screen implementation can be developed independently if project architecture permits.

## Scope
### In Scope
- Lesson 1: plug fits snugly into outlets; associated plug/outlet illustration.
- Lesson 2: do not overload electrical sockets; associated multiple-plug/socket illustration.
- Lesson 3: replace or repair damaged socket; associated damaged-part-to-socket diagram.
- Lesson 4: keep junction box away from dust to prevent burn; associated junction-box/dust-symbol illustration.
- Each screen includes its exact Tip, Dialogue, and `UNDERSTAND` control.

### Out of Scope
- Physical plug insertion, socket overloading simulation, repair procedure, dust-cleaning interaction, or explosion simulation.
- Unapproved safety claims or additional instructions.
- Inferring exact 3D asset dimensions/materials from the hand-drawn sketches.

## Tasks
1. Populate four lesson data entries with exact source wording.
2. Reuse the shared lesson UI.
3. Use existing approved assets or clearly identified temporary illustrative placeholders.
4. Keep `UNDERSTAND` behavior limited to a confirmed next step.

## Expected Outputs
- Four lesson content entries and their presentation through the reusable lesson screen.
- Supporting illustrations/placeholders only where justified and clearly labelled.

## Acceptance Criteria
- Lesson headings and all Tip/Dialogue wording match PAGE_001 exactly.
- The correct lesson illustration is associated with each lesson.
- Every lesson has an `UNDERSTAND` control.
- No unsupported physical interaction or simulation is introduced.

## Verification
- Read back all four content entries.
- Verify screen-to-content mapping and button labels.
- Capture evidence for each of the four lesson screens.

## Stop Condition
Stop after all four lesson screens are verified. Do not execute CHUNK_04 automatically.

## Open Questions
- Are final illustrations supplied on later pages or in an asset library?
- What destination follows each `UNDERSTAND` action?
- Does Lesson 4's phrase “prevent burn” intentionally end there?
