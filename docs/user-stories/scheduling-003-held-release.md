# SCHEDULING Domain User Stories - Held Present Release

## SCHEDULING-STORY-003

**Parent Story ID**: SCHEDULING-STORY-003
**Parent Story**: AS A Mrs Claus I WANT to release held presents when elves become available SO THAT presents are eventually assigned to elves

### SCENARIO 1: Release first held present when elf becomes available

**Scenario ID**: SCHEDULING-STORY-003-S1

**GIVEN**
* Present "P001" is in the `held_presents` list
* Elf "E001" completes loading and calls `elf_assignment_completed(elf_id="E001")`
* Elf "E001" is moved from `busy_elves` to `available_elves`

**WHEN**
* Delivery Scheduling processes held presents after elf completion

**THEN**
* Present "P001" is assigned to elf "E001" via `assign_present_to_elf(present_id="P001", elf_id="E001")`
* Present "P001" is removed from `held_presents`
* Elf "E001" receives assignment and becomes busy again
* Present "P001" status changes to "assigned"

### SCENARIO 2: Release first held present from cancelled family excluded

**Scenario ID**: SCHEDULING-STORY-003-S2

**GIVEN**
* Present "P001" for family "F001" is in `held_presents`
* Present "P002" for family "F002" is in `held_presents`
* Family "F001" is in the `cancelled_families` set
* Elf "E001" becomes available

**WHEN**
* Delivery Scheduling processes held presents after elf completion

**THEN**
* Present "P001" for cancelled family "F001" is NOT assigned
* Present "P002" for active family "F002" is assigned to elf "E001"
* Present "P002" is removed from `held_presents`

### SCENARIO 3: Multiple held presents assigned sequentially as elves become available

**Scenario ID**: SCHEDULING-STORY-003-S3

**GIVEN**
* Present "P001" and "P002" are in the `held_presents` list
* Elf "E001" becomes available and receives "P001"
* Elf "E002" becomes available and receives "P002"

**WHEN**
* Delivery Scheduling processes held presents for each elf completion

**THEN**
* Present "P001" is assigned to elf "E001"
* Present "P002" is assigned to elf "E002"
* Both presents removed from `held_presents`

## Architecture References

- Delivery Scheduling: Section 5.2 (release mechanism, held_presents state)
- Present Management: Section 5.2 (dependencies for available presents)
- Concurrency: Section 4.4, NFR-01, NFR-02
- Constraints: Section 2.1, 2.2, 2.3
- FR-03: When no elf is available, presents are held until an elf becomes available
- Quality Scenarios: QS-03 (Held Present Integrity)

## Domain: SCHEDULING

## Backend Sub-stories

### SCHEDULING-BE-003.1

**Parent Story ID**: SCHEDULING-STORY-003
**Story Type**: Backend
**Parent Story**: AS A Delivery Scheduling Component I WANT to release held presents when elves become available SO THAT presents are eventually assigned

### SCENARIO 1: Assign first held present to newly available elf

**Scenario ID**: SCHEDULING-BE-003.1-S1

**GIVEN**
* Present "P001" is in the `held_presents` list
* Elf "E001" is in the `available_elves` set
* The `held_presents` list contains ["P001"]

**WHEN**
* Delivery Scheduling calls `assign_held_presents()`

**THEN**
* Present "P001" is assigned to elf "E001" via `assign_present_to_elf(present_id="P001", elf_id="E001")`
* Present "P001" is removed from `held_presents`
* Elf "E001" is moved to `busy_elves`
* Present "P001" status changes to "assigned"

### SCENARIO 2: Cancelled family presents excluded from release

**Scenario ID**: SCHEDULING-BE-003.1-S2

**GIVEN**
* Present "P001" for family "F001" is in `held_presents`
* Family "F001" is in the `cancelled_families` set
* Present "P002" for family "F002" is in `held_presents`
* Family "F002" is not cancelled
* Elf "E001" is available

**WHEN**
* Delivery Scheduling calls `assign_held_presents()`

**THEN**
* Present "P001" for cancelled family "F001" is NOT assigned
* Present "P002" for active family "F002" is assigned to elf "E001"
* Present "P002" is removed from `held_presents`

### SCENARIO 3: Sequential release as elves become available

**Scenario ID**: SCHEDULING-BE-003.1-S3

**GIVEN**
* Present "P001" and "P002" are in the `held_presents` list
* Elf "E001" becomes available, receives "P001"
* Elf "E002" becomes available, receives "P002"

**WHEN**
* Delivery Scheduling calls `assign_held_presents()` for each elf completion

**THEN**
* Present "P001" is assigned to elf "E001"
* Present "P002" is assigned to elf "E002"
* Both presents removed from `held_presents`

### SCENARIO 4: Thread-safe release with concurrent operations

**Scenario ID**: SCHEDULING-BE-003.1-S4

**GIVEN**
* The `held_presents` list and elf state are initialized
* Multiple threads perform holding, release, and assignment operations concurrently

**WHEN**
* Thread A calls `assign_held_presents()`
* Thread B calls `hold_present()` or `receive_present()` concurrently

**THEN**
* Present assignment is atomic
* No race condition corrupts `held_presents` or elf state

## Infrastructure Sub-stories

### SCHEDULING-INFRA-003.1

**Parent Story ID**: SCHEDULING-STORY-003
**Story Type**: Infrastructure
**Parent Story**: AS A Thread-Safe Release Component I WANT held present release to be thread-safe SO THAT concurrent operations maintain data consistency

### SCENARIO 1: Thread-safe release with concurrent operations

**Scenario ID**: SCHEDULING-INFRA-003.1-S1

**GIVEN**
* The `held_presents` list and elf state are initialized
* Multiple threads perform holding, release, and assignment operations concurrently

**WHEN**
* Thread A calls `assign_held_presents()`
* Thread B calls `hold_present()` or `receive_present()` concurrently

**THEN**
* Present assignment is atomic
* No race condition corrupts `held_presents` or elf state

**Shared Docker runtime and CI/testing infrastructure:** The Docker build, local application run, and test execution requirements defined in `PRESENT-INFRA-001.5` and `PRESENT-INFRA-001.6` apply to the entire Python modular monolith, including this component. No additional Docker service, cloud infrastructure, web API, frontend, or component-specific Docker configuration is required.

## Architecture References

- `docs/architecture/02-constraints.md` — Section 2.1: Python 3.12 technology constraints
- `docs/architecture/02-constraints.md` — Section 2.3: architectural constraints
- `docs/architecture/04-solution-strategy.md` — Section 4.3: component responsibilities
- `docs/architecture/04-solution-strategy.md` — Section 4.4: concurrency strategy
- `docs/architecture/05-building-block-view.md` — Section 5.2: Delivery Scheduling component
- `docs/architecture/06-runtime-view.md` — Section 6.3: Hold and Assign runtime view
- `docs/architecture/07-deployment-view.md` — Section 7.1, 7.2: single-process execution model

## Dependencies and Known Gaps

**Dependency on SCHEDULING-STORY-002 (Present Holding):**
- This story implements release mechanism
- Requires `held_presents` state initialized in SCHEDULING-STORY-002
- Uses `assign_present_to_elf()` from SCHEDULING-STORY-001

**Dependency on PRESENT-STORY-003 (Cancel Family Presents):**
- QS-04 requires cancelled presents excluded from assignment
- Cancelled family presents in `held_presents` must be skipped
- Requires `cancelled_families` state from PRESENT-STORY-003

**Dependency on SCHEDULING-STORY-001 (Elf Assignment):**
- Reuses `assign_present_to_elf()` for assignment logic
- Reuses `available_elves`, `busy_elves` state
