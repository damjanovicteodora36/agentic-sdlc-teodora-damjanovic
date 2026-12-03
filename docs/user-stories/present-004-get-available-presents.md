# PRESENT Domain User Stories - Get Available Presents

## PRESENT-STORY-004

**Parent Story ID**: PRESENT-STORY-004
**Parent Story**: AS A Mrs Claus I WANT to retrieve only available presents SO THAT I can assign them to elves without including presents that are already assigned or cancelled

### SCENARIO 1: Get available presents excludes assigned presents

**Scenario ID**: PRESENT-STORY-004-S1

**GIVEN**
* Present "P001" has status "available"
* Present "P002" has status "assigned"
* Present "P003" has status "available"

**WHEN**
* `get_available_presents()` is called

**THEN**
* Only presents "P001" and "P003" are returned (status "available")
* Present "P002" with status "assigned" is excluded from the result
* The original inventory remains unchanged

### SCENARIO 2: Get available presents returns empty when no presents available

**Scenario ID**: PRESENT-STORY-004-S2

**GIVEN**
* All presents in the inventory have status "assigned"

**WHEN**
* `get_available_presents()` is called

**THEN**
* An empty dictionary is returned

## Architecture References

- Present Management: Section 5.2 (`get_available_presents()` mandatory interface)
- Delivery Scheduling: Section 5.2 (dependencies on Present Management for available presents)
- Constraints: Section 2.1, 2.2, 2.3
- US-2: Mrs Claus assigns presents to available elves

## Domain: PRESENT

## Backend Sub-stories

### PRESENT-BE-004.1

**Parent Story ID**: PRESENT-STORY-004
**Story Type**: Backend
**Parent Story**: AS A Mrs Claus I WANT to retrieve only available presents SO THAT I can assign them to elves without including presents that are already assigned or cancelled

### SCENARIO 1: Verify filtering of available versus assigned presents

**Scenario ID**: PRESENT-BE-004.1-S1

**GIVEN**
* Present "P001" has status "available"
* Present "P002" has status "assigned"
* Present "P003" has status "available"

**WHEN**
* `get_available_presents()` is called

**THEN**
* Only presents "P001" and "P003" are returned (status "available")
* Present "P002" with status "assigned" is excluded from the result
* The original inventory remains unchanged

### SCENARIO 2: Verify empty result when no presents available

**Scenario ID**: PRESENT-BE-004.1-S2

**GIVEN**
* All presents in the inventory have status "assigned"

**WHEN**
* `get_available_presents()` is called

**THEN**
* An empty dictionary is returned

### SCENARIO 3: Verify original inventory remains unchanged

**Scenario ID**: PRESENT-BE-004.1-S3

**GIVEN**
* The presents dictionary contains 3 presents with varying statuses

**WHEN**
* `get_available_presents()` is called

**THEN**
* The original presents dictionary is not modified
* Status values remain unchanged

## Infrastructure Sub-stories

*(None required — uses existing state initialized in PRESENT-STORY-001)*

The application-wide Docker build, local runtime, and Docker test execution requirements are defined in `PRESENT-INFRA-001.5` and `PRESENT-INFRA-001.6`; no component-specific infrastructure is required.

## Architecture References

- `docs/architecture/02-constraints.md` — Section 2.1: Python 3.12 technology constraints
- `docs/architecture/05-building-block-view.md` — Section 5.2: Present Management component
- `docs/architecture/07-deployment-view.md` — Section 7.1, 7.2: single-process execution model

## Dependencies and Known Gaps

**Dependency on PRESENT-STORY-003 (Cancel Family Presents):**
- The existing `get_available_presents()` implementation only filters by status "available"
- **Must be reverified after PRESENT-STORY-003 implementation**: Cancelled presents must also be excluded from available presents
- Architecture requirement: QS-04 (Quality Scenario 4) — Cancelled presents excluded from assignment

**Existing Test Coverage:**
- `tests/test_scheduling.py::test_scheduling_infra_001_2_s1_query_available_presents` covers available-only filtering and unchanged inventory (PRESENT-BE-004.1-S1/S3)
- `tests/test_scheduling.py::test_present_be_004_1_s2_given_no_available_presents_when_get_then_empty` covers the empty result (PRESENT-BE-004.1-S2)
- `tests/test_present_management.py::test_present_be_003_1_s3_cancelled_excluded_from_available_presents` covers cancellation exclusion
