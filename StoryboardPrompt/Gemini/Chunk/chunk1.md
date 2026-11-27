# CHUNK_01_UI_FRAMEWORK — Storyboard UI Card Controller Framework

## Objective
Create a reusable UI Card View prefab capable of displaying titles, graphic illustrations, script/tip text, dialogue text, and dynamic action buttons (SKIP, NEXT, START LESSON, UNDERSTAND).

## Source References
- PAGE_001 / CUT_001 to CUT_006

## Inputs
- CHUNK_00_AUDIT findings
- `storyboard_analysis.json`

## Dependencies
- CHUNK_00_AUDIT must pass.

## Scope
### In Scope
- Constructing `InstructionCardView` Canvas component.
- Creating Text Mesh Pro bindings for: Title, Tip Script, Dialogue Body.
- Image container for lesson diagrams.
- Flexible button bar supporting 1 or 2 action buttons.

### Out of Scope
- Loading specific content data for pages 2–10.

## Tasks
1. Build `InstructionCardView` UI hierarchy.
2. Implement `InstructionCardData` ScriptableObject / Data struct.
3. Wire UI button events to a generic state transition delegate.

## Expected Outputs
- `InstructionCardView.prefab`
- `InstructionCardData.cs` definition script.

## Acceptance Criteria
- UI dynamically renders provided text, sprite reference, and button configurations without visual clipping.

## Verification
- Inspect UI components in play mode with sample data payload.

## Stop Condition
Stop after creating and verifying UI components.

## Open Questions
- None.