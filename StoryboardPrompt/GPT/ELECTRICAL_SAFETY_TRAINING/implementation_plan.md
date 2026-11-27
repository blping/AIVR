# Implementation Plan — Electrical Safety Training VR

## Scope and source status
- Source reviewed: `testVisionModel(1).png`, labelled PAGE 1 / 10.
- Supplied and processed: PAGE_001 only.
- Detected panels: CUT_001–CUT_006, in left-to-right, top-to-bottom order.
- This plan covers only requirements evidenced on PAGE_001. It does not claim to represent the complete 10-page training.

## Recommended implementation shape
Use a shared training flow and reusable lesson-screen presentation rather than one Unity scene per CUT. The page shows a consistent screen pattern for Lessons 1–4: lesson heading, illustration, text area, and UNDERSTAND control. This reuse recommendation is an implementation inference, not an explicit storyboard instruction.

## Ordered chunks
1. `CHUNK_00_AUDIT` — inspect project conventions and existing reusable systems; no modifications until audit is complete.
2. `CHUNK_01_SHARED_UI_FOUNDATION` — establish/reuse the common screen layout only after project audit.
3. `CHUNK_02_INTRO_AND_LESSON_ENTRY` — implement welcome and lesson-entry screens and their explicitly named controls.
4. `CHUNK_03_LESSON_CONTENT_01_TO_04` — implement the four lesson information screens with verbatim text and corresponding illustrative placeholders/assets.
5. `CHUNK_04_FLOW_INTEGRATION_AND_VERIFICATION` — connect only confirmed navigation transitions, verify all visible content and report unresolved navigation as blocked/unverified.

## Cross-cutting constraints
- Preserve all source wording exactly, including grammatical phrasing in the source.
- Do not invent content for placeholder lines.
- Do not infer physical plug/socket manipulation from illustrations.
- Do not select an input modality until established by project conventions or human approval.
- Do not invent the destination of any button.
- Inspect `AGENTS.md`, project architecture, and existing UI/navigation systems before implementation.
- Downstream Unity agents must discover actual available tools and verify changes by read-back.
