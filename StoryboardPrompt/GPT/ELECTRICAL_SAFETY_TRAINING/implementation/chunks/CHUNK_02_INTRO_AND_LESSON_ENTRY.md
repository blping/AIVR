# CHUNK_02 — Welcome and Lesson Entry Flow

## Objective
Implement the two entry screens and their visible controls using the verified shared UI foundation.

## Source References
- PAGE_001 / CUT_001
- PAGE_001 / CUT_002

## Inputs
- Approved project audit and shared UI foundation.
- Verbatim text from `storyboard_analysis.json`.

## Dependencies
- CHUNK_00 and CHUNK_01 must PASS.

## Scope
### In Scope
- Welcome screen heading: `Electrical Safety Training`.
- Welcome SCRIPT text exactly as transcribed.
- Controls: `SKIP`, `NEXT`.
- Lesson entry heading: `Lesson`.
- Lesson-entry SCRIPT text exactly as transcribed.
- Control: `START LESSON`.

### Out of Scope
- Inventing the destinations of SKIP, NEXT, or START LESSON.
- Adding new modules or content not present in PAGE_001.
- Rewriting or correcting source grammar.

## Tasks
1. Implement the welcome screen.
2. Implement the lesson-entry screen.
3. Wire only navigation destinations confirmed by the full storyboard or approved by the project owner.
4. If a destination remains unknown, leave it unconnected and report BLOCKED rather than guessing.

## Expected Outputs
- Updated UI screen(s) and only the navigation logic supported by confirmed requirements.

## Acceptance Criteria
- All visible headings, SCRIPT copy, and button labels match PAGE_001.
- NEXT, SKIP, and START LESSON do not lead to invented destinations.
- Both screens can be displayed using the project's established interaction method.

## Verification
- Read back screen hierarchy and button labels.
- Capture screenshots or equivalent Unity evidence.
- Test only approved transitions.

## Stop Condition
Stop after the two entry screens are verified. Do not execute CHUNK_03 automatically.

## Open Questions
- What exactly does “next module” mean for SKIP?
- What screen/state follows NEXT and START LESSON?
