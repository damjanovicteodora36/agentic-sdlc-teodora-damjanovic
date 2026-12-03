# PRESENT Domain User Stories - Family Grouping

## PRESENT-STORY-002

**Parent Story ID**: PRESENT-STORY-002
**Parent Story**: AS A Mrs Claus I WANT to retrieve presents by family SO THAT I can plan delivery routes for efficiency

### SCENARIO 1: Get presents for an existing family

**Scenario ID**: PRESENT-STORY-002-S1

**GIVEN**
* The system has received presents: "P001" for family "F001", "P002" for family "F001"
* The `family_groups` dictionary contains {"F001": ["P001", "P002"]}

**WHEN**
* `get_family_presents(family_id="F001")` is called

**THEN**
* The function returns ["P001", "P002"]

### SCENARIO 2: Get presents for a non-existent family

**Scenario ID**: PRESENT-STORY-002-S2

**GIVEN**
* The system has received presents: "P001" for family "F001"
* The `family_groups` dictionary contains {"F001": ["P001"]}

**WHEN**
* `get_family_presents(family_id="F999")` is called

**THEN**
* The function returns []

### SCENARIO 3: Concurrent family grouping updates

**Scenario ID**: PRESENT-STORY-002-S3

**GIVEN**
* The system receives presents for the same family concurrently
* Present "P001" for family "F001" is being added by Toy Machine A

**WHEN**
* Toy Machine A calls `receive_present(present_id="P001", family_id="F001")`
* Toy Machine B calls `receive_present(present_id="P002", family_id="F001")` concurrently

**THEN**
* Family "F001" includes both "P001" and "P002"
* No race condition corrupts the family group
* The family group remains consistent

## Architecture References

- Present Management: Section 5.2 (`get_family_presents(family_id)` interface)
- Delivery Scheduling: Section 5.2 (dependencies on Present Management for available presents)
- Concurrency: Section 4.4, NFR-01, NFR-02
- Constraints: Section 2.1, 2.2, 2.3
- Quality Scenarios: QS-02 (Family Grouping Accuracy), QS-05 (Concurrent State Consistency)
- US-3: Family grouping for presents

## Domain: PRESENT

## Backend Sub-stories

### PRESENT-BE-002.1

**Parent Story ID**: PRESENT-STORY-002
**Story Type**: Backend
**Parent Story**: AS A Mrs Claus I WANT to retrieve presents by family SO THAT I can plan delivery routes for efficiency

### SCENARIO 1: Retrieve presents for an existing family

**Scenario ID**: PRESENT-BE-002.1-S1

**GIVEN**
* The `family_groups` dictionary contains {"F001": ["P001", "P002"], "F002": ["P003"]}

**WHEN**
* `get_family_presents(family_id="F001")` is called

**THEN**
* The function returns ["P001", "P002"]

### SCENARIO 2: Retrieve presents for a non-existent family

**Scenario ID**: PRESENT-BE-002.1-S2

**GIVEN**
* The `family_groups` dictionary contains {"F001": ["P001", "P002"]}

**WHEN**
* `get_family_presents(family_id="F999")` is called

**THEN**
* The function returns []

## Infrastructure Sub-stories

### PRESENT-INFRA-002.1

**Parent Story ID**: PRESENT-STORY-002
**Story Type**: Infrastructure
**Parent Story**: AS A Thread-Safe Family Grouping Component I WANT concurrent present arrivals to update family groups safely SO THAT no present is lost during grouping

### SCENARIO 1: Thread-safe family grouping updates

**Scenario ID**: PRESENT-INFRA-002.1-S1

**GIVEN**
* The `family_groups` dictionary is initialized and contains existing family groups
* Multiple toy machines simultaneously add presents for the same family

**WHEN**
* Thread A calls `receive_present(present_id="P001", family_id="F001")`
* Thread B calls `receive_present(present_id="P002", family_id="F001")` concurrently

**THEN**
* Family "F001" includes both "P001" and "P002"
* No race condition corrupts the family group
* The family group remains consistent

**Shared Docker runtime and CI/testing infrastructure:** The Docker build, local application run, and test execution requirements defined in `PRESENT-INFRA-001.5` and `PRESENT-INFRA-001.6` apply to the entire Python modular monolith, including this component. No additional Docker service, cloud infrastructure, web API, frontend, or component-specific Docker configuration is required.

## Architecture References

- `docs/architecture/02-constraints.md` — Section 2.1: Python 3.12 technology constraints
- `docs/architecture/02-constraints.md` — Section 2.3: architectural constraints
- `docs/architecture/04-solution-strategy.md` — Section 4.3: component responsibilities
- `docs/architecture/04-solution-strategy.md` — Section 4.4: concurrency strategy
- `docs/architecture/05-building-block-view.md` — Section 5.2: Present Management component
- `docs/architecture/07-deployment-view.md` — Section 7.1, 7.2: single-process execution model
