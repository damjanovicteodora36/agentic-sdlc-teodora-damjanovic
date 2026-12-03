# LOADING Domain User Stories - Present Loading

## LOADING-STORY-001

**Parent Story ID**: LOADING-STORY-001
**Parent Story**: AS A Delivery Elf I WANT to load a present assigned to me onto Santa's sleigh SO THAT the present is packed for delivery; my availability is restored only when loading completion is notified (LOADING-STORY-002)

### SCENARIO 1: Load an assigned present onto the sleigh

**Scenario ID**: LOADING-STORY-001-S1

**GIVEN**
* Present "P001" has status "assigned" in Present Management
* Elf "E001" is in `busy_elves` with present "P001" in Delivery Scheduling
* The `loaded_presents` list is empty

**WHEN**
* Sleigh Management records that elf "E001" has loaded present "P001" onto Santa's sleigh (runtime step 4)

**THEN**
* Present "P001" is recorded in `loaded_presents`
* Present "P001" status remains "assigned"
* Elf "E001" remains in `busy_elves`; the elf does not become available until it completes loading and Sleigh Management notifies Delivery Scheduling (runtime steps 5-6, LOADING-STORY-002)

**Note**: Recording the load (runtime step 4) is distinct from the elf completing the loading operation and Sleigh Management sending the completion notification (runtime steps 5-6). The elf stays busy between these steps.

### SCENARIO 2: Load multiple assigned presents for different elves

**Scenario ID**: LOADING-STORY-001-S2

**GIVEN**
* Present "P001" is assigned to elf "E001" and present "P002" is assigned to elf "E002"
* Both elves are in `busy_elves` with their respective presents
* The `loaded_presents` list is empty

**WHEN**
* Sleigh Management records that elf "E001" has loaded present "P001" onto the sleigh
* Sleigh Management records that elf "E002" has loaded present "P002" onto the sleigh

**THEN**
* Both "P001" and "P002" are recorded in `loaded_presents`
* Each present is recorded exactly once
* Both present statuses remain "assigned"
* Both elves remain in `busy_elves` until their loading completion is notified (LOADING-STORY-002)

## Architecture References

- Sleigh Management: Section 5.2 (loading operations, `loaded_presents` state)
- Sleigh Management: Section 5.5 (handles loading operations; not responsible for assignment logic or present inventory)
- Delivery Scheduling: Section 5.2 (owns elf availability and active assignments)
- Present Management: Section 5.2 (owns present records and status)
- Runtime: Section 6.2, steps 3-4 (assignment, then request to record loading)
- Runtime: Section 6.2, steps 5-6 (elf completes loading, then Sleigh Management notifies Delivery Scheduling; see LOADING-STORY-002)
- State ownership: Section 8.1 (`loaded_presents` owned by Sleigh Management)
- Consistency invariant: Section 8.3 (all presents on the sleigh are recorded by Sleigh Management)
- Concurrency: Section 4.4, NFR-01, NFR-02
- Constraints: Section 2.1, 2.2 (no partial completion), 2.3
- Quality Scenarios: QS-05 (loaded presents count is accurate)

## Original Kata Requirements

- **US-1**: A single elf takes presents from a toy machine and packs them onto Santa's sleigh
- **FR-04**: Elves take presents from Mrs Claus, pack them onto Santa's sleigh, and become available again
- **Scope inclusion**: Sleigh loading coordination is included in the system

## Domain: LOADING

## Backend Sub-stories

### LOADING-BE-001.1

**Parent Story ID**: LOADING-STORY-001
**Story Type**: Backend
**Parent Story**: AS A Sleigh Management Component I WANT to record each present loaded by an elf SO THAT the sleigh contents are accurately tracked

### SCENARIO 1: Record a loaded assigned present

**Scenario ID**: LOADING-BE-001.1-S1

**GIVEN**
* Present "P001" exists in the `presents` dictionary with status "assigned"
* Elf "E001" is mapped to "P001" in `busy_elves`
* The `loaded_presents` list is initialized and empty

**WHEN**
* Sleigh Management records the loading of present "P001" by elf "E001"

**THEN**
* A record for present "P001" is appended to `loaded_presents`
* `presents["P001"]["status"]` remains "assigned"
* `busy_elves["E001"]` remains "P001"

### SCENARIO 2: Record multiple loaded presents without loss or duplication

**Scenario ID**: LOADING-BE-001.1-S2

**GIVEN**
* Presents "P001" and "P002" are assigned to elves "E001" and "E002" respectively
* The `loaded_presents` list is empty

**WHEN**
* Sleigh Management records the loading of "P001" by "E001"
* Sleigh Management records the loading of "P002" by "E002"

**THEN**
* `loaded_presents` contains both "P001" and "P002"
* Neither present is lost or recorded twice
* The `presents` and `busy_elves` states are unchanged by loading

### SCENARIO 3: Loading does not release the elf

**Scenario ID**: LOADING-BE-001.1-S3

**GIVEN**
* Elf "E001" is in `busy_elves` with present "P001"
* Present "P001" has status "assigned"

**WHEN**
* The loading of "P001" is recorded

**THEN**
* Elf "E001" is still in `busy_elves`
* Elf "E001" is not added to `available_elves`
* The elf becomes available only through completion notification (LOADING-STORY-002)

## Infrastructure Sub-stories

### LOADING-INFRA-001.1

**Parent Story ID**: LOADING-STORY-001
**Story Type**: Infrastructure
**Parent Story**: AS A Thread-Safe Sleigh Component I WANT the loaded presents state to be initialized and protected SO THAT concurrent loading operations maintain consistent records

### SCENARIO 1: Initialize loaded presents state

**Scenario ID**: LOADING-INFRA-001.1-S1

**GIVEN**
* The Christmas Delivery application starts and in-memory state must be initialized

**WHEN**
* Sleigh Management is initialized

**THEN**
* The `loaded_presents` list is created (empty)
* The state is ready to record present loading

### SCENARIO 2: Thread-safe recording of concurrent loading operations

**Scenario ID**: LOADING-INFRA-001.1-S2

**GIVEN**
* The `loaded_presents` state is initialized
* Multiple elves may load presents concurrently

**WHEN**
* Sleigh Management records loading operations from multiple threads

**THEN**
* A synchronization primitive protects writes to `loaded_presents`
* No loading record is lost or duplicated
* No race condition corrupts the loaded presents state

**Shared Docker runtime and CI/testing infrastructure:** The Docker build, local application run, and test execution requirements defined in `PRESENT-INFRA-001.5` and `PRESENT-INFRA-001.6` apply to the entire Python modular monolith, including this component. No additional Docker service, cloud infrastructure, web API, frontend, or component-specific Docker configuration is required.

## Existing Behavior to Reuse

- **Assignment state**: `assign_present_to_elf()` in `src/scheduling.py` already moves an elf from `available_elves` to `busy_elves` and sets the present status to "assigned".
- **Present records and statuses**: `src/present_management.py` already stores present records with statuses "available", "assigned", and "cancelled".
- **Elf completion handling**: `elf_assignment_completed()` in `src/scheduling.py` already returns an elf to `available_elves` and triggers held present assignment (see LOADING-STORY-002).
- **Concurrency pattern**: Present Management and Delivery Scheduling already use module-level locks for shared state; Sleigh Management should follow the same pattern.

## Dependencies and Known Gaps

**Dependency on SCHEDULING-STORY-001 (Elf assignment):**
- Loading applies only to presents that are already assigned to an elf.
- `busy_elves[elf_id]` and the present status "assigned" are produced by Delivery Scheduling.

**Dependency on PRESENT-STORY-001 / PRESENT-STORY-004 (Present records and availability):**
- Present records and statuses are owned by Present Management.
- Loading does not add or remove presents from the inventory.

**Dependency on SCHEDULING-STORY-002 (Present holding):**
- Held presents are not assigned to an elf and therefore are not loaded.
- A held present becomes loadable only after Delivery Scheduling assigns it to an elf.

**Missing implementation:**
- There is no Sleigh Management module in `src/`; `loaded_presents` and the loading operation do not exist yet.
- No test currently verifies present loading or the `loaded_presents` state.

**Interface status:**
- `load_present(...)` appears in the architecture as a *proposed* internal interface (Section 5.2), a key operation (Section 4.3), and an interaction step (Section 6.2, step 4). The capability is required by US-1/FR-04, but the exact name and signature are not mandated by the requirements.
- The architecture is inconsistent about the first parameter: Section 4.3 shows `load_present(present, elf_id)` while Sections 5.2 and 6.2 show `load_present(present_id, elf_id)`.

## Unresolved Ambiguities

- **Loaded record shape**: Section 5.2 defines `loaded_presents` as `List[Present]`, but `load_present` receives an `elf_id`. It is not specified whether the list stores present records only or a present/elf association. This story requires only that each loaded present is recorded exactly once.
- **Ordering**: The architecture describes lists/queues for ordered processing but does not mandate FIFO or any specific order for `loaded_presents`. Ordering is an implementation choice.
- **Validation**: The architecture does not define behavior for loading a present that is not assigned, is assigned to a different elf, or does not exist. No validation policy is required by this story.
- **Recording timing and actor**: Section 6.2 step 4 has Delivery Scheduling request loading and Sleigh Management record it before the elf completes loading (step 5). Section 6.3 step 7 instead describes the elf performing the loading, Sleigh Management recording "the completion", and then notifying Delivery Scheduling. The architecture does not settle whether loading is recorded at request time, at completion time, or both, nor whether the elf or Delivery Scheduling triggers the recording. This story treats recording (step 4) and completion notification (steps 5-6) as distinct, observable steps and does not prescribe a new actor or interface.
- **Cancellation of assigned presents**: The architecture explicitly leaves cancellation of already-assigned presents unresolved (Sections 5.4, 6.5, 8.2, 10.6, 12; risk R-02). Loading of a present whose family is cancelled therefore has no approved behavior. This story does not define one.
- **No new status**: The approved present statuses are "available", "assigned", and "cancelled". The architecture defines no transition for loading or completion, so keeping "assigned" is an implementation assumption. This story intentionally does not introduce a "loaded" or "delivered" status.

## Frontend (Not Applicable)

**Note**: This Python modular monolith architecture does not include a graphical frontend. Present loading is an internal component operation triggered by:
- Elf simulation code (external actor simulation)
- Test code invoking the Sleigh Management loading operation directly
- Integration scripts coordinating the delivery workflow

The Sleigh Management loading operation serves as the "user story implementation" for the LOADING component.
