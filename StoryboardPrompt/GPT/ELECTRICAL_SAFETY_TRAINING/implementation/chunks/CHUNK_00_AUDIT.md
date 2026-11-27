# CHUNK_00 — Audit Existing Unity Project

## Objective
Establish the actual project architecture, instructions, and reusable UI/navigation systems needed for PAGE_001. This is an inspection-only chunk.

## Source References
- PAGE_001 / CUT_001–CUT_006

## Inputs
- `source_manifest.json`
- `storyboard_analysis.json`
- Current Unity project and its `AGENTS.md`, if present.

## Dependencies
- None.

## Scope
### In Scope
- Read `AGENTS.md` and relevant project instructions.
- Inspect existing scenes, UI prefabs, lesson data structures, navigation, input configuration, and reusable presentation systems.
- Identify actual available Unity MCP tools and their schemas if MCP is used.
- Record systems suitable for reuse.

### Out of Scope
- Creating or modifying scenes, GameObjects, components, prefabs, assets, materials, or project settings.
- Assuming any named system exists before inspection.

## Tasks
1. Read project instructions.
2. Inspect current architecture and relevant assets/scripts.
3. Record reusable systems and gaps.
4. Report whether later chunks are unblocked.

## Expected Outputs
- Audit notes identifying verified existing systems and relevant file paths.
- No Unity project modifications.

## Acceptance Criteria
- Project instructions have been checked.
- Existing UI, navigation, and input conventions are identified or explicitly marked unavailable.
- No project files or Unity objects are modified.

## Verification
- Provide inspected file paths and read-back evidence.
- Confirm working tree/project state is unchanged.

## Stop Condition
Stop after the audit report. Do not execute CHUNK_01 automatically.

## Open Questions
- Which Unity version and UI framework are used?
- Which input modality is already established by the project?
