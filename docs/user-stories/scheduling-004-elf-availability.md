# SCHEDULING Domain User Stories - Elf Availability Tracking

## SCHEDULING-STORY-004

**Parent Story ID**: SCHEDULING-STORY-004
**Parent Story**: AS A Mrs Claus I WANT to query available elves SO THAT I can coordinate presents to available delivery elves

### SCENARIO 1: Get available elves returns only available elves

**Scenario ID**: SCHEDULING-STORY-004-S1

**GIVEN**
* Elf "E001" is in the `available_elves` set
* Elf "E002" is in the `busy_elves` dictionary with present "P001"
* Elf "E003" is in the `available_elves` set

**WHEN**
* `get_available_elves()` is called

**THEN**
* The function returns {"E001", "E003"}
* Elf "E002" is excluded (busy)

### SCENARIO 2: Get available elves returns empty set when no elves available

**Scenario ID**: SCHEDULING-STORY-004-S2

**GIVEN**
* All elves are in the `busy_elves` dictionary

**WHEN**
* `get_available_elves()` is called

**THEN**
* An empty set is returned

## Architecture References

- Delivery Scheduling: Section 5.2 (`get_available_elves()` mandatory interface)
- Present Management: Section 5.2 (dependencies on Delivery Scheduling for available elves)
- Concurrency: Section 4.4, NFR-01, NFR-02
- Constraints: Section 2.1, 2.2, 2.3
- US-2: Mrs Claus coordinates elf assignment

## Domain: SCHEDULING

## Backend Sub-stories

### SCHEDULING-BE-004.1

**Parent Story ID**: SCHEDULING-STORY-004
**Story Type**: Backend
**Parent Story**: AS A Mrs Claus I WANT to query available elves SO THAT I can coordinate presents to available delivery elves

### SCENARIO 1: Retrieve available elves

**Scenario ID**: SCHEDULING-BE-004.1-S1

**GIVEN**
* The `available_elves` set contains elves "E001" and "E003"
* The `busy_elves` dictionary contains {"E002": "P001"}

**WHEN**
* `get_available_elves()` is called

**THEN**
* The function returns {"E001", "E003"}

### SCENARIO 2: Retrieve available elves when none available

**Scenario ID**: SCHEDULING-BE-004.1-S2

**GIVEN**
* The `available_elves` set is empty
* The `busy_elves` dictionary contains all elves

**WHEN**
* `get_available_elves()` is called

**THEN**
* An empty set is returned

### SCENARIO 3: Thread-safe retrieval of available elves

**Scenario ID**: SCHEDULING-BE-004.1-S3

**GIVEN**
* The `available_elves` set contains multiple elves
* Multiple threads simultaneously call `get_available_elves()` while elves are being assigned

**WHEN**
* Thread A calls `get_available_elves()`
* Thread B calls `assign_present_to_elf()` concurrently

**THEN**
* Thread A receives consistent view of available elves
* No race condition corrupts the result

### SCENARIO 4: Retrieve available elves after elf completion

**Scenario ID**: SCHEDULING-BE-004.1-S4

**GIVEN**
* Elf "E001" is in `busy_elves` with present "P001"
* `elf_assignment_completed(elf_id="E001")` has been called

**WHEN**
* `get_available_elves()` is called

**THEN**
* The function returns a set containing "E001"
* Elf "E001" has been moved from busy to available

## Infrastructure Sub-stories

### SCHEDULING-INFRA-004.1

**Parent Story ID**: SCHEDULING-STORY-004
**Story Type**: Infrastructure
**Parent Story**: AS A Thread-Safe Elf Availability Component I WANT elf availability queries to be safe SO THAT concurrent operations maintain consistency

### SCENARIO 1: Thread-safe availability query

**Scenario ID**: SCHEDULING-INFRA-004.1-S1

**GIVEN**
* The `available_elves` set and `busy_elves` dictionary are initialized
* Multiple threads perform operations on elf availability concurrently

**WHEN**
* Multiple threads call `get_available_elves()`, `assign_present_to_elf()`, and `elf_assignment_completed()` concurrently

**THEN**
* All queries return consistent views of available elves
* No race condition corrupts state access

**Shared Docker runtime and CI/testing infrastructure:** The Docker build, local application run, and test execution requirements defined in `PRESENT-INFRA-001.5` and `PRESENT-INFRA-001.6` apply to the entire Python modular monolith, including this component. No additional Docker service, cloud infrastructure, web API, frontend, or component-specific Docker configuration is required.

## Architecture References

- `docs/architecture/02-constraints.md` — Section 2.1: Python 3.12 technology constraints
- `docs/architecture/02-constraints.md` — Section 2.3: architectural constraints
- `docs/architecture/04-solution-strategy.md` — Section 4.3: component responsibilities
- `docs/architecture/04-solution-strategy.md` — Section 4.4: concurrency strategy
- `docs/architecture/05-building-block-view.md` — Section 5.2: Delivery Scheduling component
- `docs/architecture/07-deployment-view.md` — Section 7.1, 7.2: single-process execution model

## Dependencies and Known Gaps

**Dependency on SCHEDULING-STORY-002 (Present Holding):**
- This story only implements the elf availability QUERY interface
- Present holding logic (when no elves available) belongs to SCHEDULING-STORY-002
- No implementation of holding or queuing in this story
