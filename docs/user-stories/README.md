# User Stories Inventory

## Pareto Analysis Summary

- **Total Parent Stories**: 10
- **Core Stories (20%)**: 2
- **Target Core Count**: round(10 × 0.2) = 2

## Story Inventory

| ID | Domain | Priority | Title | Status |
|---|---|---|---|---|
| PRESENT-STORY-001 | PRESENT | P0 | Present reception | ✅ Completed and approved |
| SCHEDULING-STORY-001 | SCHEDULING | P0 | Elf assignment | ✅ Completed and approved |
| PRESENT-STORY-002 | PRESENT | P0 | Family grouping | ✅ Completed (implemented and verified) |
| PRESENT-STORY-003 | PRESENT | P1 | Cancel family presents | ✅ Completed (implemented and verified) |
| PRESENT-STORY-004 | PRESENT | P0 | Get available presents | ✅ Completed (implemented and verified) |
| SCHEDULING-STORY-002 | SCHEDULING | P0 | Present holding | ✅ Completed (implemented and verified) |
| SCHEDULING-STORY-003 | SCHEDULING | P1 | Held present release | ✅ Completed (implemented and verified) |
| SCHEDULING-STORY-004 | SCHEDULING | P0 | Elf availability tracking | ✅ Completed (implemented and verified) |
| LOADING-STORY-001 | LOADING | P0 | Present loading | ✅ Completed (implemented and verified) |
| LOADING-STORY-002 | LOADING | P0 | Elf completion notification | ✅ Completed (implemented and verified) |

## Pareto Progress

✅ **2/2 Core Parent Stories Completed**

| ID | Title | Status |
|---|---|---|
| PRESENT-STORY-001 | Present reception | ✅ Completed and approved |
| SCHEDULING-STORY-001 | Elf assignment | ✅ Completed and approved |

## Domain Files

- `loading-001-present-loading.md` - LOADING-STORY-001 present loading story bundle
- `loading-002-elf-completion-notification.md` - LOADING-STORY-002 elf completion notification story bundle
- `present-002-family-grouping.md` - PRESENT-STORY-002 family grouping story bundle
- `present-003-cancel-family.md` - PRESENT-STORY-003 cancel family presents story bundle
- `present-004-get-available-presents.md` - PRESENT-STORY-004 get available presents story bundle
- `present.md` - PRESENT-STORY-001 present reception story bundle
- `scheduling-002-present-holding.md` - SCHEDULING-STORY-002 present holding story bundle
- `scheduling-003-held-release.md` - SCHEDULING-STORY-003 held present release story bundle
- `scheduling-004-elf-availability.md` - SCHEDULING-STORY-004 elf availability tracking story bundle
- `scheduling.md` - SCHEDULING-STORY-001 elf assignment story bundle

## Notes

- Frontend stories are not applicable per approved architecture (modular monolith with no graphical interface)
- Infrastructure stories are derived from parent stories as needed
- Backend stories implement component interfaces as defined in architecture
- Module 6 Docker alignment: `PRESENT-INFRA-001.5-S2` is new and `PRESENT-INFRA-001.5-S1`, `PRESENT-INFRA-001.6-S1`, and `PRESENT-INFRA-001.6-S2` are revised to require a runnable application image plus an explicit Docker test command. User-run Docker verification on 2026-12-02 confirmed `PRESENT-INFRA-001.5-S1` (`docker build -t kata .`), `PRESENT-INFRA-001.5-S2` (`docker run --rm kata`), and `PRESENT-INFRA-001.6-S1` (`docker run --rm kata python -m pytest tests/ -v --tb=short`, 53/53 passed). `PRESENT-INFRA-001.6-S2` is **VERIFIED**: an intentionally failing pytest test was executed inside Docker, pytest reported 1 failed, and Docker returned exit code 1. The agent-side Docker rerun was blocked by `permission denied while trying to connect to the docker API at unix:///var/run/docker.sock`. Parent story count remains 10 and Pareto Core remains 2/2.

## Scenario Verification Coverage

The project defines 75 unique documented scenario IDs.

- 73 scenario IDs are explicitly referenced in Python tests
  using GIVEN-WHEN-THEN comments.
- `PRESENT-INFRA-001.5-S1` is verified by successfully
  building the Docker image with `docker build -t kata .`.
- `PRESENT-INFRA-001.6-S2` is verified by running an
  intentionally failing pytest test inside Docker and
  observing Docker exit code 1.
- The complete Python test suite passes: 53/53 tests.

The two Docker-specific scenarios are verified by direct
container execution rather than Python test annotations.

## Story Bundle Generation

### Current Story Bundles (None)

*(None — all 10 parent stories are completed.)*

### Completed Story Bundles

| ID | Status |
|---|---|
| PRESENT-STORY-001 | ✅ Completed and approved |
| SCHEDULING-STORY-001 | ✅ Completed and approved |
| PRESENT-STORY-002 | ✅ Completed (implemented and verified) |
| PRESENT-STORY-003 | ✅ Completed (implemented and verified) |
| PRESENT-STORY-004 | ✅ Completed (implemented and verified) |
| SCHEDULING-STORY-002 | ✅ Completed (implemented and verified) |
| SCHEDULING-STORY-003 | ✅ Completed (implemented and verified) |
| SCHEDULING-STORY-004 | ✅ Completed (implemented and verified) |
| LOADING-STORY-001 | ✅ Completed (implemented and verified) |
| LOADING-STORY-002 | ✅ Completed (implemented and verified) |

### Remaining Stories

*(None — all 10 parent stories are completed.)*
