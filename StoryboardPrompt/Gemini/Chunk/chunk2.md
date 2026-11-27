# CHUNK_02_LESSON_FLOW — Page 1 Sequence Data & State Machine Wiring

## Objective
Populate data for CUT_001 through CUT_006 and wire the sequence controller to drive step-by-step progress when buttons are pressed.

## Source References
- PAGE_001 / CUT_001, CUT_002, CUT_003, CUT_004, CUT_005, CUT_006

## Inputs
- `InstructionCardView.prefab`
- Verified text content from `storyboard_analysis.json`

## Dependencies
- CHUNK_01_UI_FRAMEWORK must pass.

## Scope
### In Scope
- Data assets for CUT_001 to CUT_006.
- Sequential controller advancing state on button clicks:
  - CUT_001: NEXT -> CUT_002, SKIP -> End of Module / Practical
  - CUT_002: START LESSON -> CUT_003
  - CUT_003 to CUT_005: UNDERSTAND -> Next CUT
  - CUT_006: UNDERSTAND -> Complete Page 1 Flow

### Out of Scope
- Implementation of Page 2 content.

## Tasks
1. Create sequence script `ElectricalSafetyIntroSequence.cs`.
2. Populate content payloads matching extracted storyboard text verbatim.
3. Attach audio trigger hooks to play narration lines upon panel activation.
4. Test step advancement across all 6 CUTs.

## Expected Outputs
- `ElectricalSafetyIntroSequence.cs`
- Page 1 Sequence Asset loaded with CUT_001 to CUT_006 data.

## Acceptance Criteria
- Clicking "NEXT", "START LESSON", and "UNDERSTAND" advances state sequentially through CUT_001–CUT_006.
- Narration text matching Dialogue fields displays on screen accurately.

## Verification
- Unity scene runtime test verifying state transition on each button click.

## Stop Condition
Stop after validating full Page 1 flow.

## Open Questions
- Target scene load parameter when completing CUT_006.