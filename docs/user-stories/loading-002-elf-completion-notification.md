# LOADING Domain User Stories - Elf Completion Notification

## LOADING-STORY-002

**Parent Story ID**: LOADING-STORY-002
**Parent Story**: AS Sleigh Management I WANT to notify Delivery Scheduling when an elf completes loading SO THAT the elf becomes available for the next assignment and Delivery Scheduling can process any held presents

### SCENARIO 1: Notify Delivery Scheduling when an elf completes loading

**Scenario ID**: LOADING-STORY-002-S1

**GIVEN**
* Elf "E001" is in `busy_elves` with present "P001"
* Present "P001" has been recorded in `loaded_presents`
* Elf "E001" is not in `available_elves`
* The `held_presents` list is empty, so completion cannot immediately reassign "E001"

**WHEN**
* Elf "E001" completes loading present "P001" onto Santa's sleigh
* Sleigh Management sends the completion notification for "E001" to Delivery Scheduling

**THEN**
* The completion notification for "E001" is delivered to Delivery Scheduling
* Delivery Scheduling's existing completion handling runs for "E001" (see SCHEDULING-INFRA-001.3-S1)
* With `held_presents` empty, the existing handling removes "E001" from `busy_elves` and leaves it in `available_elves` (see SCHEDULING-STORY-004-S4)
* The loaded record for "P001" in `loaded_presents` is unchanged

**Note**: Preserving the loaded record and leaving present status "assigned" after completion are implementation assumptions inferred from the architecture, which defines no completion status transition (see Unresolved Ambiguities). Availability and held-present outcomes are existing Delivery Scheduling behavior covered by SCHEDULING-INFRA-001.3, SCHEDULING-STORY-003, and SCHEDULING-STORY-004.

### SCENARIO 2: Multiple elves complete loading independently

**Scenario ID**: LOADING-STORY-002-S2

**GIVEN**
* Elf "E001" is busy with "P001" and elf "E002" is busy with "P002"
* Both presents are recorded in `loaded_presents`
* The `held_presents` list is empty, so neither elf is immediately reassigned after completion

**WHEN**
* Sleigh Management sends the completion notification for "E001"
* Sleigh Management sends the completion notification for "E002"

**THEN**
* Both notifications are delivered to Delivery Scheduling
* With `held_presents` empty, both "E001" and "E002" are removed from `busy_elves` and remain in `available_elves` (see SCHEDULING-STORY-004-S4)
* Neither notification affects the other elf's completion
* No race condition corrupts the elf availability or loaded presents state (see SCHEDULING-INFRA-004.1-S1)

## Architecture References

- Sleigh Management: Section 4.3 (`elf_assignment_completed(elf_id)` described as "Mark elf as available after completing delivery")
- Sleigh Management: Section 5.2 (responsibility "Elf assignment completion tracking"; proposed notification interface; `loaded_presents` state)
- Sleigh Management: Section 5.5 (handles elf completion signals; not responsible for assignment logic)
- Delivery Scheduling: Section 5.2 (owns elf availability and active assignments; receives elf completion signals)
- Delivery Scheduling: Section 5.5 (input includes elf completion signals)
- Runtime: Section 6.2, steps 5-6 (elf completes loading, Sleigh Management reports completion, Delivery Scheduling marks the elf available)
- Runtime: Section 6.3, steps 5-7 (completion makes the elf available and Delivery Scheduling processes held presents)
- State ownership: Section 8.1 (elf availability owned by Delivery Scheduling; loaded presents owned by Sleigh Management)
- Consistency invariants: Section 8.3 (elf availability accurately tracked; all loaded presents recorded)
- Concurrency: Section 4.4, NFR-01, NFR-02
- Constraints: Section 2.1, 2.2 (no partial completion), 2.3
- Quality Scenarios: QS-03 (held presents assigned when an elf becomes available), QS-05 (elf availability and loaded presents remain consistent)

## Original Kata Requirements

- **US-1**: A single elf takes presents from a toy machine and packs them onto Santa's sleigh; the elf becomes available again after completing the packing operation
- **FR-04**: Elves take presents from Mrs Claus, pack them onto Santa's sleigh, and become available again

## Domain: LOADING

## Backend Sub-stories

### LOADING-BE-002.1

**Parent Story ID**: LOADING-STORY-002
**Story Type**: Backend
**Parent Story**: AS A Sleigh Management Component I WANT to report elf completion to Delivery Scheduling SO THAT Delivery Scheduling can return the elf to the available pool

### SCENARIO 1: Send completion notification after loading

**Scenario ID**: LOADING-BE-002.1-S1

**GIVEN**
* Elf "E001" is mapped to present "P001" in `busy_elves`
* Present "P001" is recorded in `loaded_presents`
* `available_elves` does not contain "E001"
* The `held_presents` list is empty, so completion cannot immediately reassign "E001"

**WHEN**
* Sleigh Management sends the completion notification for elf "E001"

**THEN**
* A completion notification for "E001" is delivered to Delivery Scheduling
* Delivery Scheduling's completion handling runs for "E001" (see SCHEDULING-INFRA-001.3-S1)
* With `held_presents` empty, "E001" is no longer in `busy_elves` and remains in `available_elves`

### SCENARIO 2: Completion notification does not alter loaded records or present status

**Scenario ID**: LOADING-BE-002.1-S2

**GIVEN**
* Present "P001" is recorded in `loaded_presents` and has status "assigned"
* Elf "E001" is busy with "P001"

**WHEN**
* Sleigh Management sends the completion notification for elf "E001"

**THEN**
* `loaded_presents` still contains "P001"
* Present "P001" remains "assigned"
* No new present status is introduced

**Note**: Preservation of the loaded record and the "assigned" status is an implementation assumption; the architecture does not explicitly mandate a post-completion transition or a new status.

### SCENARIO 3: Concurrent completion notifications for different elves

**Scenario ID**: LOADING-BE-002.1-S3

**GIVEN**
* Elves "E001" and "E002" are busy with presents "P001" and "P002" respectively
* Both presents are recorded in `loaded_presents`
* The `held_presents` list is empty, so both elves remain available after completion

**WHEN**
* Sleigh Management sends completion notifications for "E001" and "E002" concurrently

**THEN**
* Both completion notifications are delivered to Delivery Scheduling
* With `held_presents` empty, both elves are moved from `busy_elves` to `available_elves` and remain available
* No completion is lost or applied to the wrong elf
* The shared elf state remains consistent (see SCHEDULING-INFRA-004.1-S1)

## Infrastructure Sub-stories

*(None required — the notification delegates to Delivery Scheduling's existing thread-safe completion handling. No new Sleigh Management state is defined for completion tracking; `loaded_presents` is covered by LOADING-INFRA-001.1.)*

The application-wide Docker build, local runtime, and Docker test execution requirements are defined in `PRESENT-INFRA-001.5` and `PRESENT-INFRA-001.6`; no component-specific infrastructure is required.

## Existing Behavior to Reuse

- **Delivery Scheduling completion handling**: `elf_assignment_completed()` in `src/scheduling.py` already removes the elf from `busy_elves`, adds it to `available_elves`, and calls `assign_held_presents()`. Sleigh Management's notification must reuse this behavior rather than reimplement it.
- **Held present release**: `assign_held_presents()` in `src/scheduling.py` already assigns held presents in arrival order and skips cancelled families. Because completion immediately calls `assign_held_presents()`, scenarios that assert the elf remains in `available_elves` state that `held_presents` is empty in their GIVEN. The held-present outcome of completion is already specified by SCHEDULING-STORY-003 and must not be re-specified here.
- **Existing coverage**: `tests/test_scheduling.py::test_scheduling_infra_001_3_s1_elf_completion` verifies the Delivery Scheduling side of completion, and `tests/test_scheduling.py::test_scheduling_story_003_s1_e2e_elf_completion_triggers_held_assignment` verifies completion followed by held present assignment. The corresponding scenario coverage is SCHEDULING-INFRA-001.3-S1 (completion handling), SCHEDULING-STORY-003 (held present release), and SCHEDULING-STORY-004-S4 (availability after completion).
- **Present statuses**: Present Management already defines "available", "assigned", and "cancelled"; completion does not change present status.

## Dependencies and Known Gaps

**Dependency on LOADING-STORY-001 (Present loading):**
- Completion notification follows the loading operation and the recording of the present in `loaded_presents`.
- Behavior for a completion notification without a corresponding loaded record is unspecified (see Unresolved Ambiguities).

**Dependency on SCHEDULING-INFRA-001.3 (Elf completion handling):**
- The Delivery Scheduling behavior on completion is already implemented and tested.
- This story adds the Sleigh Management notification that triggers it; it does not duplicate the Delivery Scheduling scenarios.

**Dependency on SCHEDULING-STORY-003 (Held present release):**
- Held present assignment after completion is existing Delivery Scheduling behavior.
- This story does not add or change held present policy.

**Missing implementation:**
- There is no Sleigh Management module in `src/`; no completion notification originates from Sleigh Management yet.
- No test verifies a notification sent from Sleigh Management after a recorded load.

**Interface status:**
- `elf_assignment_completed(elf_id)` appears as a *proposed* Sleigh Management interface in Section 5.2 ("Notify Delivery Scheduling that elf is available") and as a Sleigh Management key operation in Section 4.3 ("Mark elf as available after completing delivery"). Sections 6.2 (steps 5-6) and 6.3 (steps 5-6) then show Sleigh Management notifying Delivery Scheduling and Delivery Scheduling performing the availability change. The capability is required by US-1/FR-04, but the exact name, ownership, and whether the notifier or Delivery Scheduling performs the "mark available" action are not settled. This story requires only the Sleigh-originated notification and does not introduce a new interface.
- `mark_elf_available(elf_id)` is a *proposed* Delivery Scheduling interface (Section 5.2) and is named in the runtime view (Section 6.2, step 6). Section 4.3 instead describes Sleigh Management's `elf_assignment_completed(elf_id)` as marking the elf available. `mark_elf_available` is not implemented as a separate function; the existing `elf_assignment_completed()` in Delivery Scheduling performs this behavior.
- `get_active_assignments()` appears only in the proposed interface table (Section 5.2) and is not referenced by the runtime view or the functional requirements. It is not required by this story.

## Unresolved Ambiguities

- **Notification ownership, naming, and actor**: The architecture assigns the completion operation in three different ways. Section 4.3 lists `elf_assignment_completed(elf_id)` under Sleigh Management with the wording "Mark elf as available after completing delivery". Section 5.2 lists it under Sleigh Management as "Notify Delivery Scheduling that elf is available". Section 6.2 step 6 assigns the availability change itself to Delivery Scheduling (`mark_elf_available(elf_id)`), while `src/scheduling.py` already implements `elf_assignment_completed(elf_id)` on Delivery Scheduling. The architecture does not resolve whether the notifier and handler share a name, whether a separate `mark_elf_available()` interface is required, or which component actually performs the "mark available" action. This story requires the Sleigh-originated notification behavior only; it does not mandate a new public interface, a rename, or a change of ownership.
- **Completion tracking state**: Sleigh Management is responsible for "elf assignment completion tracking" (Section 5.2), but the only Sleigh state defined is `loaded_presents`. Whether completion events must be stored as records is unspecified. This story requires notification, not new completion state.
- **Post-completion state assumptions**: The architecture defines no explicit transition for `loaded_presents` records or present status when loading completes. Preserving the loaded record and leaving the present status "assigned" are implementation assumptions inferred from the absence of any completion transition and from the approved status set. No "loaded" or "delivered" status is introduced.
- **Notification preconditions**: The architecture does not define behavior for notifying completion for an elf with no active assignment, for a present that is not in `loaded_presents`, or for a duplicate notification. No validation or idempotency policy is invented here.
- **Cancellation of assigned presents**: The architecture explicitly leaves cancellation of already-assigned presents unresolved (Sections 5.4, 6.5, 8.2, 10.6, 12; risk R-02). This story therefore does not define completion behavior for such a present.
- **Held present selection**: Which held present is chosen after completion is an existing Delivery Scheduling implementation choice (arrival order); it is not an architecture requirement and is not re-specified here.

## Frontend (Not Applicable)

**Note**: This Python modular monolith architecture does not include a graphical frontend. Completion notification is an internal component interaction triggered by:
- Elf simulation code (external actor simulation)
- Test code invoking the Sleigh Management completion notification directly
- Integration scripts coordinating the delivery workflow

The Sleigh Management completion notification serves as the "user story implementation" for the LOADING component.
