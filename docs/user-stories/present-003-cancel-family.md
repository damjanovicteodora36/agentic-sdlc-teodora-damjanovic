# PRESENT Domain User Stories - Cancel Family Presents

## PRESENT-STORY-003

**Parent Story ID**: PRESENT-STORY-003
**Parent Story**: AS A Santa Claus I WANT to request cancellation of presents for a family SO THAT Mrs Claus discards those presents and does not assign them to elves

### SCENARIO 1: Cancel family with pending presents

**Scenario ID**: PRESENT-STORY-003-S1

**GIVEN**
* The system has received presents: "P001", "P002" for family "F001"
* Both presents have status "available"
* The `cancelled_families` set is empty

**WHEN**
* `cancel_family_presents(family_id="F001")` is called

**THEN**
* Family "F001" is added to the `cancelled_families` set
* Present "P001" status changes to "cancelled"
* Present "P002" status changes to "cancelled"
* Present "P001" is removed from `family_groups["F001"]`
* Present "P002" is removed from `family_groups["F001"]`
* `get_available_presents()` returns an empty dictionary

### SCENARIO 2: Cancel family with no presents

**Scenario ID**: PRESENT-STORY-003-S2

**GIVEN**
* The `cancelled_families` set is empty
* No presents exist for family "F999"

**WHEN**
* `cancel_family_presents(family_id="F999")` is called

**THEN**
* Family "F999" is added to the `cancelled_families` set
* No presents are modified
* The `family_groups` dictionary remains unchanged

### SCENARIO 3: Cancel family with interleaved arrival pattern

**Scenario ID**: PRESENT-STORY-003-S3

**GIVEN**
* The system receives presents in order: F001-P001, F002-P002, F001-P003, F002-P004
* Family "F001" has presents "P001" and "P003"
* Family "F002" has presents "P002" and "P004"
* Both families have status "available"

**WHEN**
* `cancel_family_presents(family_id="F001")` is called

**THEN**
* Family "F001" is added to `cancelled_families`
* Present "P001" status changes to "cancelled"
* Present "P003" status changes to "cancelled"
* Present "P002" status remains "available"
* Present "P004" status remains "available"
* `get_available_presents()` returns only "P002" and "P004"

## Architecture References

- Present Management: Section 5.2 (`cancel_family_presents(family_id)` interface, `cancelled_families` state)
- Delivery Scheduling: Section 5.2 (dependencies on Present Management for available presents)
- Concurrency: Section 4.4, NFR-01, NFR-02
- Constraints: Section 2.1, 2.2, 2.3
- Quality Scenarios: QS-04 (Cancellation Exclusion from Assignment)
- FR-08: Santa may request cancellation of presents for families
- FR-09: Mrs Claus discards presents from cancelled families

## Domain: PRESENT

## Backend Sub-stories

### PRESENT-BE-003.1

**Parent Story ID**: PRESENT-STORY-003
**Story Type**: Backend
**Parent Story**: AS A Present Management Component I WANT to mark all family presents as cancelled SO THAT they are excluded from future assignments

### SCENARIO 1: Mark all family presents as cancelled

**Scenario ID**: PRESENT-BE-003.1-S1

**GIVEN**
* The system has received presents: "P001", "P002" for family "F001"
* Both presents have status "available"
* The `cancelled_families` set is empty

**WHEN**
* `cancel_family_presents(family_id="F001")` is called

**THEN**
* Family "F001" is added to the `cancelled_families` set
* Present "P001" status changes to "cancelled"
* Present "P002" status changes to "cancelled"
* Present "P001" is removed from `family_groups["F001"]`
* Present "P002" is removed from `family_groups["F001"]`

### SCENARIO 2: Cancel family with no presents

**Scenario ID**: PRESENT-BE-003.1-S2

**GIVEN**
* The `cancelled_families` set is empty
* No presents exist for family "F999"

**WHEN**
* `cancel_family_presents(family_id="F999")` is called

**THEN**
* Family "F999" is added to the `cancelled_families` set
* No presents are modified

### SCENARIO 3: Cancelled presents excluded from get_available_presents()

**Scenario ID**: PRESENT-BE-003.1-S3

**GIVEN**
* Present "P001" for family "F001" has status "cancelled"
* Present "P002" for family "F002" has status "available"
* Family "F001" is in the `cancelled_families` set

**WHEN**
* `get_available_presents()` is called

**THEN**
* Only present "P002" is returned (status "available")
* Present "P001" is excluded from the result

### SCENARIO 4: Thread-safe cancellation

**Scenario ID**: PRESENT-BE-003.1-S4

**GIVEN**
* The `cancelled_families` set and presents dictionary are initialized
* Multiple threads perform cancellation and present arrival operations concurrently

**WHEN**
* Thread A calls `cancel_family_presents(family_id="F001")`
* Thread B calls `receive_present(present_id="P003", family_id="F002")` concurrently

**THEN**
* Family "F001" is added to `cancelled_families`
* Present "P003" is added without conflict
* No race condition corrupts state

## Infrastructure Sub-stories

### PRESENT-INFRA-003.1

**Parent Story ID**: PRESENT-STORY-003
**Story Type**: Infrastructure
**Parent Story**: AS A Thread-Safe Cancellation Component I WANT family cancellation to be thread-safe SO THAT concurrent operations maintain data consistency

### SCENARIO 1: Thread-safe cancellation with concurrent present arrivals

**Scenario ID**: PRESENT-INFRA-003.1-S1

**GIVEN**
* The `cancelled_families` set and presents dictionary are initialized
* Multiple threads perform cancellation and present arrival operations concurrently

**WHEN**
* Thread A calls `cancel_family_presents(family_id="F001")`
* Thread B calls `receive_present(present_id="P003", family_id="F002")` concurrently

**THEN**
* Family "F001" is added to `cancelled_families`
* Present "P003" is added without conflict
* No race condition corrupts state

**Shared Docker runtime and CI/testing infrastructure:** The Docker build, local application run, and test execution requirements defined in `PRESENT-INFRA-001.5` and `PRESENT-INFRA-001.6` apply to the entire Python modular monolith, including this component. No additional Docker service, cloud infrastructure, web API, frontend, or component-specific Docker configuration is required.

## Architecture References

- `docs/architecture/02-constraints.md` — Section 2.1: Python 3.12 technology constraints
- `docs/architecture/02-constraints.md` — Section 2.3: architectural constraints
- `docs/architecture/04-solution-strategy.md` — Section 4.3: component responsibilities
- `docs/architecture/04-solution-strategy.md` — Section 4.4: concurrency strategy
- `docs/architecture/05-building-block-view.md` — Section 5.2: Present Management component
- `docs/architecture/06-runtime-view.md` — Section 6.4: Cancellation Handling runtime view
- `docs/architecture/07-deployment-view.md` — Section 7.1, 7.2: single-process execution model

## Dependencies and Unresolved Ambiguities

**Dependency on PRESENT-STORY-004 (Get Available Presents):**
- QS-04 requires cancelled presents to be excluded from `get_available_presents()`
- This story includes PRESENT-BE-003.1-S3 to verify cancellation exclusion
- Requires implementation of `get_available_presents()` in PRESENT-STORY-004
- **Reuses story bundle** rather than duplicating acceptance criteria

**Unresolved Ambiguity (Section 6.4):**
- Original kata does not define cancellation behavior for presents already assigned to elves
- This story only handles presents with status "available"
- Behavior for already-assigned presents: **NO IMPLEMENTATION**
- Design decision required: assignment takes priority or cancellation takes priority

**Dependency on PRESENT-STORY-002 (Family Grouping):**
- Uses existing `family_groups` dictionary
- Existing `receive_present()` populates `family_groups`
- Cancellation removes items from `family_groups`
