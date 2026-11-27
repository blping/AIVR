# CHUNK_01 — Reuse or Establish Shared Training UI

## Objective
Prepare one reusable screen presentation pattern for the page's training screens, based on verified project conventions.

## Source References
- PAGE_001 / CUT_001–CUT_006

## Inputs
- CHUNK_00 audit report.
- `storyboard_analysis.json`.

## Dependencies
- CHUNK_00 must PASS.

## Scope
### In Scope
- Reuse or create a shared layout matching the visible screen mock-ups: content area, heading, illustration area, text area, and action-button area.
- Support the different button labels evidenced on this page: SKIP, NEXT, START LESSON, UNDERSTAND.
- Keep lesson content data separate from reusable presentation where consistent with the existing architecture.

### Out of Scope
- Inventing copy for the horizontal placeholder lines.
- Choosing controller/gaze/hand interaction without project evidence.
- Defining unconfirmed navigation destinations.
- Finalizing exact 3D asset geometry from sketch pixels.

## Tasks
1. Review audit findings.
2. Implement only the minimal shared UI foundation required by PAGE_001.
3. Verify layout and text scaling in the project's supported VR display configuration.

## Expected Outputs
- Reused or new shared UI prefab/component, only if justified by the audit.
- Any supporting script/data structure actually required by the existing architecture.

## Acceptance Criteria
- Shared layout can represent the welcome, lesson-entry, and lesson-information screen patterns.
- Button labels can be set to the exact source labels.
- No unsupported copy or interaction behavior is added.

## Verification
- Read back changed files and inspect the resulting UI in Unity.
- Capture evidence of the shared layout.

## Stop Condition
Stop after the shared UI foundation is verified. Do not execute CHUNK_02 automatically.

## Open Questions
- Should the horizontal placeholder lines remain blank, or will approved copy be supplied?
