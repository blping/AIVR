# AGENTS.md — AIVR Unity Project Workflow and Tool Policy

These instructions apply to the OpenCode workspace for the AIVR Unity project:

`D:\AIVR\testMCP2`

This file defines workflow and safety policy. It is not a catalogue of every CLI command or MCP tool. Use the separate Unity CLI and Meta VR CLI manifests for command details, and discover MCP tools and schemas from the active session at runtime.

## 1. Core rules

- Select a tool by the operation it owns. The four interfaces below are distinct and must not be treated as interchangeable.
- Before using a CLI command or MCP tool, verify that the command/tool and its arguments are documented in the relevant manifest or exposed by the active MCP session.
- Read the current schema before calling an MCP tool. Validate required fields, types, enum values, and object references against that schema.
- Never invent a command, subcommand, tool name, parameter, enum value, or capability.
- A server connection, accepted command, or successful tool response alone does not prove the requested result. Read back the resulting state when possible.

## 2. Four tool categories and ownership

| Category | Owns | Discover commands/tools from | Do not use it for |
|---|---|---|---|
| **Unity CLI (`unity.exe`)** | Unity CLI command discovery and manifest generation; documented Unity project and Editor management operations | The installed Unity CLI's current discovery/help interface and the separate Unity CLI manifest | Assuming it exposes the same operations as Unity MCP; Meta XR/Quest operations |
| **Unity MCP** | Unity Editor content operations exposed in the active session: Scene hierarchy, GameObjects, Transforms, Components, assets, and Editor state where supported | The active session's MCP tool inventory and each tool's current schema | Meta device/runtime operations; assuming an operation exists because another Unity installation or tool has it |
| **Meta VR CLI (`metavr.exe`)** | Documented Meta XR/Quest workflows such as XR Simulator, devices, APK deployment, device logs, screenshots, and performance diagnostics | The separate Meta VR CLI command manifest and current installed CLI documentation | Editing Unity Scene/GameObject content; assuming it controls Unity Editor Play Mode |
| **Meta XR Operator MCP** | XR runtime interaction exposed by the active Operator MCP session, such as reading runtime pose/state, supported input or pose control, and XR image capture | The active MCP session's runtime tool inventory and each tool's current schema | Unity project/Scene editing; assuming the Meta VR CLI manifest describes its tools |

The Meta XR Operator's runtime `openxr_*` MCP inventory and schemas are **distinct from** the Meta VR CLI command manifest. Discover and validate Operator tools at runtime for the current session. Never derive an Operator tool name, schema, or capability from a `metavr` command or manifest, or vice versa. The examples in this policy describe categories only; actual available capabilities are determined by current tool metadata.

## 3. Manifest and discovery policy

Keep command catalogues in their corresponding manifests, not copied wholesale into this file:

- **Unity CLI manifest:** consult it for Unity CLI command names, arguments, and documented behavior. If missing, stale, or incomplete, use the installed Unity CLI's documented discovery mechanism to refresh/inspect it; do not guess.
- **Meta VR CLI manifest:** consult it for Meta VR CLI command names, arguments, and documented behavior. If missing, stale, or incomplete, use the installed Meta VR CLI's documented discovery mechanism to refresh/inspect it; do not guess.
- **Unity MCP:** inspect the tools exposed by the current OpenCode session, then read the exact schema of the selected tool before use.
- **Meta XR Operator MCP:** inspect the current runtime MCP inventory and exact schema independently of both CLI manifests. If unavailable, report that runtime discovery could not be performed.

A manifest documents its own CLI only. It does not prove that a similarly named MCP tool exists, nor that an MCP server is connected. Runtime inventories can change; use the current session as the source of truth for MCP tools.

## 4. Project and connection facts

Known project path:

`D:\AIVR\testMCP2`

Expected project-level OpenCode configuration:

`D:\AIVR\testMCP2\opencode.jsonc`

Known Unity MCP server configuration launches Unity CLI from:

`C:\Users\logic\AppData\Local\Unity\bin\unity.exe`

with the MCP command and project path:

`mcp --project-path D:\AIVR\testMCP2`

Treat the actual `opencode.jsonc` and active session metadata as the source of truth if configuration changes. Do not silently edit or replace the configuration, executable, or project path. Obtain user authorization before changing connection configuration. Do not assume the workspace directory proves which Unity Editor instance or project is currently connected.

## 5. Required workflow for Unity Editor tasks

1. Identify the requested target: Scene, GameObject, Transform, Component, asset, Editor state, XR runtime, or device.
2. For Unity Editor content work, inspect the active session's Unity MCP inventory and confirm the relevant tools are actually exposed.
3. Read the selected tool's exact schema. Check argument names, required fields, types, enum values, and target/reference formats.
4. Confirm the connected Unity project and Editor instance from available evidence.
5. Inspect the active Scene and relevant hierarchy/state before making changes. If the user named a different Scene, use a scene-loading operation only if an appropriate documented MCP tool is exposed; do not switch Scenes implicitly.
6. Perform only the requested edit using Unity MCP.
7. Read back the hierarchy and requested properties from the Editor. Report completion only when the resulting state confirms the change.
8. If the required operation or evidence is unavailable, stop at that boundary and report what is missing. Do not substitute an unrelated CLI or run shell edits against Scene files.

For example, when asked to create a Cube named `TestCube` at `(0, 0, 0)`, verify that it appears in the intended Scene and that its Transform has the requested values before reporting PASS.

## 6. Combined Scene-editing and XR-testing tasks

When a request includes both Unity Scene changes and XR/Quest testing, perform the work in this order:

1. **Discover and validate editing tools:** inspect Unity MCP tools and schemas; confirm the connected project and Scene.
2. **Edit in Unity:** make the requested Scene/GameObject changes through Unity MCP only.
3. **Verify the Editor result:** read back the Scene hierarchy and relevant properties. If this verification fails or is unavailable, report that status accurately and do not claim the edit passed.
4. **Discover XR tools separately:** inspect the Meta VR CLI manifest for CLI tasks and independently inspect the live Meta XR Operator MCP inventory/schema for runtime MCP tasks. Select the interface matching the requested XR test.
5. **Run the XR-specific stage:** use only documented Meta VR CLI commands for CLI operations, and only currently exposed Operator tools with schema-valid arguments for MCP operations. Do not assume Simulator launch, Play Mode control, or runtime input is available unless current documentation/schema confirms it.
6. **Verify and report each stage separately:** distinguish Scene edit evidence from runtime/device evidence. A successful Scene edit does not establish XR behavior; a runtime connection does not establish the Scene edit.

If an earlier stage cannot be verified, do not describe downstream testing as end-to-end proof of the requested change. Continue only with steps that remain valid and supported, and clearly state the dependency and verification gap.

## 7. Play Mode, runtime, and device boundaries

- Use Unity MCP for Play Mode, Unity Console, or Editor logs only when those operations are exposed and their schemas confirm the behavior.
- Use Meta VR CLI for documented Meta XR Simulator, Quest/device, APK, and Meta-specific diagnostics operations.
- Use Meta XR Operator MCP for runtime state/input/image tasks only when the live inventory and schemas expose those capabilities.
- Do not assume Meta XR Simulator starts or controls Unity Editor Play Mode.
- Do not assume a tool named `start`, `pause`, or `stop` controls Play Mode or an XR session; verify its description and schema.
- If a needed Play Mode, logging, Simulator, device, or Operator tool is absent, report the precise limitation. Do not claim the corresponding behavior was tested.

## 8. Prohibited fallbacks and configuration changes

Unless the user explicitly authorizes the action and the method is documented, do not:

- Use `metavr.exe` or a `metavr unity` command to create, find, move, inspect, or delete Unity Scene objects.
- Guess commands such as `metavr unity scene open`, `metavr unity get_hierarchy`, or `metavr gameobject create`.
- Guess Unity CLI commands or treat CLI discovery as proof of MCP availability.
- Treat the Operator `openxr_*` inventory/schema as part of the Meta VR CLI manifest.
- Edit Unity Scene files directly with shell commands or use generated Editor scripts, arbitrary evaluation, or code execution to bypass a missing tool.
- Switch to another Unity project or Scene without authorization.
- Change `opencode.jsonc`, global OpenCode settings, Unity packages, or project settings without authorization.
- Retry a failed call using guessed names, casing, argument variations, or unsupported fallbacks.

## 9. Error handling and truthful status

When a call fails:

1. Stop and inspect the complete error response.
2. Determine whether the issue is connection/discovery, missing capability, schema/argument validation, Editor/runtime execution, or verification.
3. Do not switch tool categories merely because a call failed.
4. Record the exact tool or command, relevant arguments (excluding secrets), returned error, and whether any state change is confirmed.
5. Choose a next action only if supported by the current manifest, runtime inventory/schema, or user authorization.

Use these status labels accurately and for each relevant stage:

- **PASS** — the requested operation completed and the result was verified from authoritative resulting state/evidence.
- **FAIL** — the operation was attempted and a confirmed execution failure occurred, or verified state contradicts the requirement.
- **UNVERIFIED** — the operation or behavior could not be confirmed because required tools, runtime access, or evidence were unavailable. State the specific gap.

Do not label an operation PASS based only on a connection, command acceptance, model claim, or lack of an error. Do not turn an unavailable verification path into a FAIL when the outcome is simply unknown.

## 10. Default routing summary

- Unity project/Editor command discovery or documented project management → **Unity CLI**, checked against its own manifest.
- Unity Scene, GameObject, Transform, Component, or asset editing → **Unity MCP**, discovered and schema-checked in the current session.
- Meta XR Simulator, Quest/device, APK, or Meta-specific CLI diagnostics → **Meta VR CLI**, checked against its own manifest.
- XR runtime pose/state, supported runtime inputs, or XR image capture → **Meta XR Operator MCP**, discovered and schema-checked live.

When a task crosses categories, follow the staged workflow above and report evidence for each stage independently.
