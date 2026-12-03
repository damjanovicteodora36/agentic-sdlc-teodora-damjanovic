# SCHEDULING Domain User Stories - Present Holding

## SCHEDULING-STORY-002

**Parent Story ID**: SCHEDULING-STORY-002
**Parent Story**: AS A Mrs Claus I WANT to hold presents when no elves are available SO THAT presents are not lost and are assigned when elves become free

### SCENARIO 1: Hold present when no elves available

**Scenario ID**: SCHEDULING-STORY-002-S1

**GIVEN**
* All elves are busy (no elves in `available_elves`)
* Present "P001" has status "available"
* The `held_presents` list is empty

**WHEN**
* Delivery Scheduling calls `hold_present(present_id="P001")`

**THEN**
* Present "P001" is added to the `held_presents` list
* Present "P001" status remains "available"
* `held_presents` contains ["P001"]

### SCENARIO 2: Multiple presents held in arrival order

**Scenario ID**: SCHEDULING-STORY-002-S2

**GIVEN**
* All elves are busy
* Present "P001" for family "F001" is held
* Present "P002" for family "F002" is held
* The `held_presents` list contains ["P001", "P002"]

**WHEN**
* Delivery Scheduling queries `held_presents`

**THEN**
* `held_presents` contains both presents in arrival order
* "P001" is first, "P002" is second

### SCENARIO 3: Cancelled family presents excluded from holding

**Scenario ID**: SCHEDULING-STORY-002-S3

**GIVEN**
* Family "F001" is in the `cancelled_families` set
* Present "P001" for family "F001" is available
* Family "F002" is not cancelled
* Present "P002" for family "F002" is available

**WHEN**
* Delivery Scheduling determines which presents to hold

**THEN**
* Present "P001" for cancelled family "F001" is NOT held
* Present "P002" for active family "F002" is held when no elves available

## Architecture References

- Delivery Scheduling: Section 5.2 (`held_presents` state, hold mechanism)
- Present Management: Section 5.2 (dependencies for available presents)
- Concurrency: Section 4.4, NFR-01, NFR-02
- Constraints: Section 2.1, 2.2, 2.3
- FR-03: When no elf is available, presents are held until an elf becomes available
- Quality Scenarios: QS-03 (Held Present Integrity)

## Domain: SCHEDULING

## Backend Sub-stories

### SCHEDULING-BE-002.1

**Parent Story ID**: SCHEDULING-STORY-002
**Story Type**: Backend
**Parent Story**: AS A Delivery Scheduling Component I WANT to hold presents when no elves are available SO THAT presents are not lost

### SCENARIO 1: Store present in held_presents when no elves available

**Scenario ID**: SCHEDULING-BE-002.1-S1

**GIVEN**
* All elves are busy (available_elves is empty)
* Present "P001" has status "available"

**WHEN**
* Delivery Scheduling calls `hold_present(present_id="P001")`

**THEN**
* Present "P001" is added to the `held_presents` list
* Present "P001" status remains "available"

### SCENARIO 2: Multiple presents held in arrival order

**Scenario ID**: SCHEDULING-BE-002.1-S2

**GIVEN**
* All elves are busy
* Present "P001" is held
* Present "P002" is held

**WHEN**
* Delivery Scheduling queries `held_presents`

**THEN**
* `held_presents` contains both presents in arrival order
* "P001" is first, "P002" is second

### SCENARIO 3: Cancelled family presents excluded from holding

**Scenario ID**: SCHEDULING-BE-002.1-S3

**GIVEN**
* Family "F001" is in the `cancelled_families` set
* Present "P001" for family "F001" is available
* Family "F002" is not cancelled
* Present "P002" for family "F002" is available

**WHEN**
* Delivery Scheduling determines which presents to hold

**THEN**
* Present "P001" for cancelled family "F001" is NOT held
* Present "P002" for active family "F002" is held when no elves available

### SCENARIO 4: Thread-safe holding with concurrent present arrivals

**Scenario ID**: SCHEDULING-BE-002.1-S4

**GIVEN**
* The `held_presents` list is initialized
* Multiple threads perform holding and present arrival operations concurrently

**WHEN**
* Thread A calls `hold_present(present_id="P001")`
* Thread B calls `receive_present(present_id="P002", family_id="F002")` concurrently

**THEN**
* Both presents are added to their respective data structures without conflict
* No race condition corrupts state

## Infrastructure Sub-stories

### SCHEDULING-INFRA-002.1

**Parent Story ID**: SCHEDULING-STORY-002
**Story Type**: Infrastructure
**Parent Story**: AS A Thread-Safe Holding Component I WANT present holding to be thread-safe SO THAT concurrent operations maintain data consistency

### SCENARIO 1: Thread-safe holding with concurrent present arrivals

**Scenario ID**: SCHEDULING-INFRA-002.1-S1

**GIVEN**
* The `held_presents` list is initialized
* Multiple threads perform holding and present arrival operations concurrently

**WHEN**
* Thread A calls `hold_present(present_id="P001")`
* Thread B calls `receive_present(present_id="P002", family_id="F002")` concurrently

**THEN**
* Both presents are added to their respective data structures without conflict
* No race condition corrupts state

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

**Dependency on PRESENT-STORY-003 (Cancel Family Presents):**
- QS-04 requires cancelled presents excluded from assignment
- Cancelled family presents must not be held
- Requires `cancelled_families` state from PRESENT-STORY-003

**Dependency on SCHEDULING-STORY-003 (Held Present Release):**
- This story implements holding mechanism
- Release/assignment happens in SCHEDULING-STORY-003
- Arrival order (FIFO) is an implementation choice; no FIFO/priority policy is
  mandated by the architecture

**Dependency on SCHEDULING-STORY-001 (Elf Assignment):**
- Uses existing `available_elves`, `busy_elves` state
- Reuses `assign_present_to_elf()` for assignment logic
