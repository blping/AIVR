# OpenCode Implementation Prompt — Electrical Safety Training VR (PAGE 001)

## 1. Your Role

You are the Unity Implementation Agent for the AIVR project.

Your responsibility is to translate the supplied storyboard into actual Unity implementation while preserving the storyboard's content, layout, navigation, and instructional flow.

You must follow:
- The project's `AGENTS.md`.
- Existing Unity project architecture and conventions.
- The Scene-based Workflow.
- Chunk-based implementation and verification.
- Unity MCP capabilities actually available in the environment.

**IMPORTANT: Do not assume that an object, prefab, scene, script, or component exists until you inspect the project.**

---

## 2. Source Information

**Project:** Electrical Safety Training VR  
**Storyboard:** Page 1 / 10  
**Source:** Supplied storyboard image  
**Total CUTs on this page:** 6

The storyboard contains:

| CUT | Screen | Purpose |
|---|---|---|
| CUT 1 | Electrical Safety Training | Welcome screen |
| CUT 2 | Lesson | Lesson introduction |
| CUT 3 | Lesson 1 | Electrical plug safety |
| CUT 4 | Lesson 2 | Electrical socket overload |
| CUT 5 | Lesson 3 | Damaged socket |
| CUT 6 | Lesson 4 | Junction box and dust |

The storyboard image is the source of truth.

Do not invent additional instructional content, dialogue, buttons, or navigation destinations.

---

## 3. Source Content — Preserve Exactly

### CUT 1 — Welcome Screen

**Title:**
Electrical Safety Training

**SCRIPT:**

Welcome to the Electrical Safety Training. This training dedicated to such important topic as maintaining safety at the workplace, Helping employee eliminate hazardous conditions and avoiding them.

**Buttons:**
- SKIP
- NEXT

**ACTION:**
- Click "NEXT" to proceed to a next step.
- Click "SKIP" to proceed to next module.

Navigation:
- NEXT → CUT 2.
- SKIP → Next module, but the destination is not defined on this supplied page. Do not invent the destination.

### CUT 2 — Lesson Introduction

**Title:**
Lesson

**SCRIPT:**

Before we get into the practical sessions, let's learn some electrical safety lessons.

**Button:**
START LESSON

**ACTION:**

Click "START LESSON" to proceed to a next step.

Navigation:
- START LESSON → CUT 3.

### CUT 3 — Lesson 1

**Lesson Label:**
Lesson 1

**Visual:**
An electrical plug connected to an electrical outlet.

**SCRIPT:**

Tip #1: Make sure electrical plugs fit snugly into outlets

**Dialogue:**

Loose-fitting plugs can cause overheating and fires. A loose connection cannot carry much current without getting hot.

**Button:**
UNDERSTAND

**ACTION:**

Click "UNDERSTAND" to proceed to a next step.

Navigation:
- UNDERSTAND → CUT 4.

### CUT 4 — Lesson 2

**Lesson Label:**
Lesson 2

**Visual:**
Multiple plugs connected to an electrical socket.

**SCRIPT:**

Tip #2: Never overload an electrical socket with too many plugs

**Dialogue:**

Too much current will cause the wires to get hot. If the cord, plug, or outlet feels warm, it may be overloaded, and can be a fire hazard.

**Button:**
UNDERSTAND

**ACTION:**

Click "UNDERSTAND" to proceed to a next step.

Navigation:
- UNDERSTAND → CUT 5.

### CUT 5 — Lesson 3

**Lesson Label:**
Lesson 3

**Visual:**
An illustration showing a damaged electrical socket on the left, an arrow pointing right, and a replacement socket on the right.

**SCRIPT:**

Tip #3: Replace or repair damaged socket

**Dialogue:**

Irregular operation is a sign of damage to electrical parts. Damaged socket can become a shock or fire hazard.

**Button:**
UNDERSTAND

**ACTION:**

Click "UNDERSTAND" to proceed to a next step.

Navigation:
- UNDERSTAND → CUT 6.

### CUT 6 — Lesson 4

**Lesson Label:**
Lesson 4

**Visual:**
An electrical junction box and an illustration of dust/combustible material.

**SCRIPT:**

Tip #4: Keep the junction box away from dust to prevent burn

**Dialogue:**

Dust may be a by-product of manufacturing processes involving combustible raw materials, which can cause explosion.

**Button:**
UNDERSTAND

**ACTION:**

Click "UNDERSTAND" to proceed to a next step.

Navigation:
- The next screen belongs to a subsequent storyboard page and has not been supplied.
- Do not invent CUT 7 or its destination.
- Keep the navigation transition configurable and report it as unresolved.

---

## 4. Required Workflow — Follow in Order

### PHASE 1 — Inspect Existing Unity Project

Before modifying anything:

1. Read `AGENTS.md`.
2. Inspect the Unity project folder structure.
3. Identify existing Scenes.
4. Identify existing Prefabs.
5. Inspect existing Canvas objects and UI architecture.
6. Identify reusable UI components.
7. Inspect existing scripts and navigation systems.
8. Identify existing fonts, sprites, materials, and assets.
9. Inspect available Unity MCP tools and their actual schemas.
10. Identify existing Scene loading conventions.

For existing UI, inspect:

- Canvas Render Mode.
- Canvas Scaler.
- Reference Resolution.
- Match Width Or Height.
- Parent-child hierarchy.
- RectTransform.
- Anchors.
- Pivot.
- Anchored Position.
- Width and Height.
- Local Scale.
- Rotation.
- Layout Groups.
- Content Size Fitter, if applicable.

Do not create duplicate infrastructure if reusable systems already exist.

**Output:**
Create an audit report describing:

- Existing architecture.
- Existing reusable assets.
- Existing Scene structure.
- Existing UI conventions.
- Missing infrastructure.
- Recommended implementation approach.

Do not modify the Unity project during the audit.

### PHASE 2 — Scene-based Architecture Planning

Based on the actual project inspection, propose a Scene-based implementation architecture.

Preferred logical screen structure:

1. Welcome Screen
2. Lesson Introduction Screen
3. Reusable Lesson Screen

The four lesson screens should reuse the same lesson UI structure.

Do not create one separate Unity Scene for every CUT by default.

If the project already uses a different Scene architecture, follow its established conventions and explain the decision.

Consider whether screen transitions should use:
- Existing Scene loading.
- Existing UI screen navigation.
- Existing state management.
- A reusable lesson data configuration.

Do not introduce unnecessary frameworks.

**Output:**
Create an implementation plan with dependencies and chunk IDs.

### PHASE 3 — Chunk Generation

Divide the work into bounded implementation chunks.

Suggested structure:

**CHUNK_00 — Project Audit**
- Inspect the project.
- Document the existing architecture.
- Identify reusable assets and missing components.

**CHUNK_01 — Shared UI Foundation**
- Establish or reuse the UI foundation.
- Verify Canvas configuration.
- Establish the main screen container.
- Establish reusable text and button components.
- Define and verify layout conventions.
- Prepare reusable lesson screen structure where justified.

**CHUNK_02 — Welcome and Introduction Screens**
- Implement CUT 1.
- Implement CUT 2.
- Implement their buttons and navigation.

**CHUNK_03 — Lesson Screen Implementation**
- Implement reusable lesson UI.
- Implement CUT 3–6.
- Populate the correct content for each lesson.

**CHUNK_04 — Navigation Integration**
- Connect all supplied screen transitions.
- Preserve unresolved navigation destinations as configurable placeholders.

**CHUNK_05 — Verification**
- Verify all screen layouts.
- Verify RectTransform values.
- Verify navigation.
- Verify text content.
- Verify Scene and Prefab integrity.

You may adjust these chunks according to the actual project architecture, but keep their objectives bounded.

---

## 5. Critical UI Layout Requirements

This section is particularly important.

Do not simply create UI elements and leave their positions and sizes at arbitrary defaults.

Every UI element must have a deliberate, inspectable layout.

### 5.1 Welcome Screen — CUT 1

Required hierarchy (adapt to existing conventions):

- WelcomeScreen
  - Background
  - ContentContainer
    - Title
    - Description
    - ButtonContainer
      - SkipButton
      - NextButton

Visual arrangement:
- Title near the upper portion.
- Description below the title.
- SKIP and NEXT buttons at the bottom-right area.
- SKIP appears to the left of NEXT.

### 5.2 Lesson Introduction — CUT 2

Required logical elements:

- LessonIntroScreen
  - Background
  - ContentContainer
    - Title
    - Description
    - StartLessonButton

Visual arrangement:
- Title near the upper portion.
- Description beneath the title.
- START LESSON button near the bottom-right.

### 5.3 Reusable Lesson Screen — CUT 3–6

Required logical elements:

- LessonScreen
  - Background
  - ContentContainer
    - LessonTitle
    - IllustrationContainer
      - LessonIllustration
    - TipText
    - DialogueText
    - UnderstandButton

Visual arrangement:
- Lesson label near the upper-left.
- Illustration near the upper-middle area.
- Tip and dialogue content below the illustration.
- UNDERSTAND button near the bottom-right.

Each lesson must populate its own correct:
- Lesson title.
- Illustration.
- Tip.
- Dialogue.

Do not hardcode one lesson's content into the reusable screen.

---

## 6. RectTransform and Position/Size Requirements

For EVERY created or modified UI GameObject, inspect and configure its RectTransform.

Record the following:

| Property | Requirement |
|---|---|
| Anchor Min | Must be deliberately configured |
| Anchor Max | Must be deliberately configured |
| Pivot | Must be deliberately configured |
| Anchored Position X | Must be configured |
| Anchored Position Y | Must be configured |
| Width | Must be configured |
| Height | Must be configured |
| Local Scale | Must be checked |
| Rotation | Must be checked |

Important:

- Do not leave important UI elements with accidental default positions or sizes.
- Do not use storyboard pixel coordinates directly as Unity coordinates.
- Inspect the actual Canvas reference resolution first.
- Convert relative storyboard layout into Unity layout values using the actual Canvas configuration.
- Prefer responsive anchors where appropriate.
- Use Layout Groups where they genuinely help maintain consistent positioning.
- Avoid unnecessary Layout Groups that fight against manually configured RectTransforms.

For each screen, ensure:
- No unintended overlap.
- No clipped text.
- Buttons remain visible.
- Text fits within its allocated area.
- Illustration maintains an appropriate aspect ratio.
- UI remains readable at the project's intended resolution.

If exact values cannot be established, explain why and use a clearly documented, project-compatible implementation recommendation.

---

## 7. Prefab Requirements

Before creating new Prefabs:

1. Inspect existing Prefabs.
2. Determine whether existing components can be reused.
3. Avoid unnecessary duplicate Prefabs.

For every new or modified Prefab:

- Verify the Prefab hierarchy.
- Verify RectTransform values.
- Verify component configuration.
- Verify references.
- Verify button events.
- Verify parent-child relationships.
- Verify that the Prefab can be instantiated correctly.

After saving, perform read-back verification.

Do not claim a Prefab is correct merely because it was created successfully.

---

## 8. Visual Assets

Use existing project assets wherever possible.

For the four lesson illustrations, inspect whether suitable images or sprites already exist.

Required visual concepts:

- CUT 3: Plug fitting snugly into outlet.
- CUT 4: Multiple plugs connected to one socket.
- CUT 5: Damaged socket compared with replacement socket.
- CUT 6: Junction box and dust/combustible material.

If suitable assets are missing:

1. Report the missing assets.
2. Identify the required image or illustration.
3. Use a temporary placeholder only if necessary and clearly label it.
4. Do not silently substitute unrelated images.
5. Do not claim placeholder assets are final assets.

---

## 9. Navigation Requirements

Implement only the transitions supported by the supplied storyboard.

Expected flow:

Welcome Screen
    |
    | NEXT
    v
Lesson Introduction
    |
    | START LESSON
    v
Lesson 1
    |
    | UNDERSTAND
    v
Lesson 2
    |
    | UNDERSTAND
    v
Lesson 3
    |
    | UNDERSTAND
    v
Lesson 4
    |
    | UNDERSTAND
    v
UNRESOLVED — PAGE 2 REQUIRED

Additional rule:

SKIP is intended to proceed to the next module, but the next module is not defined in the supplied storyboard.

Do not create a fictional module or destination.

---

## 10. Execution Rules

**IMPORTANT: This execution request authorizes only CHUNK_01.**

After completing the project audit and planning:

Execute CHUNK_01 — Shared UI Foundation only.

Do not automatically execute CHUNK_02 or subsequent chunks.

Before modifying the project:
- Confirm the target files and objects.
- Check whether the proposed objects already exist.
- Avoid overwriting existing work.
- Preserve unrelated project content.

After implementation:

1. Save changes.
2. Read back the modified Scene and Prefab data.
3. Verify Canvas configuration.
4. Verify all relevant RectTransform properties.
5. Verify hierarchy and component references.
6. Report any unresolved issues.

If a required prerequisite is missing or an operation cannot be verified, stop and report the blocker rather than inventing a successful result.

---

## 11. Expected Deliverables

Follow existing project documentation conventions.

If no suitable convention exists, create:

Docs/Storyboard/ELECTRICAL_SAFETY_TRAINING/

- source_manifest.json
- storyboard_analysis.json
- validation_report.md
- implementation_plan.md
- chunks/
  - CHUNK_00_AUDIT.md
  - CHUNK_01_FOUNDATION.md
  - CHUNK_02_WELCOME_INTRO.md
  - CHUNK_03_LESSON_SCREENS.md
  - CHUNK_04_NAVIGATION.md
  - CHUNK_05_VERIFICATION.md

Do not overwrite existing documentation without authorization.

---

## 12. Final Report

After CHUNK_01, report:

### A. Project Inspection
- Existing Scenes.
- Existing Prefabs.
- Existing Canvas.
- Existing UI components.
- Existing navigation architecture.

### B. Implementation
- What was created.
- What was reused.
- What was modified.
- Exact files and GameObjects affected.

### C. UI Verification

Provide a table containing:

| GameObject | Anchor Min | Anchor Max | Pivot | Position X/Y | Width/Height | Scale | Status |
|---|---|---|---|---|---|---|---|

Include actual read-back values, not estimated values.

### D. Verification Results
- Scene verification.
- Prefab verification.
- Hierarchy verification.
- RectTransform verification.
- Component reference verification.

### E. Remaining Work
- CHUNK_02 and later.
- Missing assets.
- Unresolved questions.
- Known blockers.

### F. Execution Status

Use only:

- PASS
- FAIL
- UNVERIFIED
- BLOCKED

Do not claim PASS without actual verification evidence.

**FINAL STOP CONDITION: Complete CHUNK_01, report its verification results, and STOP. Wait for explicit human approval before proceeding to CHUNK_02.**

---

## 13. Most Important Principles

1. Inspect before creating.
2. Reuse before duplicating.
3. Follow the storyboard rather than inventing requirements.
4. Every UI element needs deliberate Position and Size.
5. Every important Prefab needs hierarchy and RectTransform verification.
6. Separate source facts from implementation assumptions.
7. Implement only the approved chunk.
8. Verify through read-back, not assumptions.
9. Never automatically proceed to the next chunk.
