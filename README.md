# Christmas Delivery

Christmas Delivery is a Python 3.12 kata that simulates a Christmas toy-delivery
workflow. Toy machines supply presents, Mrs Claus assigns them to delivery
elves, and elves load the presents onto Santa's sleigh.

The implementation is a single-process modular monolith with in-memory state.
It has no application framework, database, network service, API, or graphical
frontend.

## Problem

The kata models the coordination problem behind Santa's delivery pipeline:

- present reception and tracking from toy machines
- family grouping for one or more presents per family
- cancellation of a family's available presents
- assignment of presents to available elves
- holding presents when no elf is free
- release of held presents when an elf completes an assignment
- sleigh loading and elf completion notifications

All state is held in memory for the lifetime of the process. Each application
start begins with an empty state.

## Components

- **Present Management** (`src/present_management.py`): Receives presents, groups
  them by family, tracks availability, cancels a family's available presents,
  and emits a structured INFO log for each reception.
- **Delivery Scheduling** (`src/scheduling.py`): Assigns presents to available
  elves, holds presents when no elf is free, releases held presents in arrival
  order, and tracks available and busy elves.
- **Sleigh Management** (`src/loading.py`): Records loaded presents idempotently
  and forwards elf completion notifications to Delivery Scheduling.

The runnable entry point is `src/__main__.py`. It performs a deterministic
end-to-end simulation: receive present `P001`, assign elf `E001`, record the
load, process completion, and verify the final in-memory state.

## Technology Stack

- **Language:** Python 3.12
- **Architecture:** Modular monolith; three components in a single process
- **State:** In-memory dictionaries, lists, and sets protected by thread locks
- **Application dependencies:** Python standard library only
- **Tests:** pytest
- **Container:** Docker using `python:3.12-slim`
- **Documentation:** Sphinx, MyST Markdown, `sphinx-wagtail-theme`

The application uses `threading.Lock` and `threading.RLock` for shared-state
access. There is no persistence layer and no external runtime dependency.

## Run Locally

Prerequisites: Python 3.12.

```bash
python -m src
python -m pytest tests/ -v
```

`python -m src` runs the deterministic simulation and exits with status `0`
after the final-state checks. The pytest command runs the current 53-test
suite.

## Run with Docker

```bash
docker build -t kata .
docker run --rm kata
docker run --rm kata python -m pytest tests/ -v --tb=short
```

The image's default command is `python -m src`. The final command runs the
pytest suite inside the container.

## Documentation

All documentation source is under `docs/`. The Sphinx site includes this
README, the 12 arc42 chapters, the user-story inventory, and all 10 story
bundles.

### arc42 Architecture

- **1. Introduction and Goals**:
  `docs/architecture/01-introduction-and-goals.md`
- **2. Constraints**: `docs/architecture/02-constraints.md`
- **3. Context and Scope**: `docs/architecture/03-context-and-scope.md`
- **4. Solution Strategy**:
  `docs/architecture/04-solution-strategy.md`
- **5. Building Block View**:
  `docs/architecture/05-building-block-view.md`
- **6. Runtime View**: `docs/architecture/06-runtime-view.md`
- **7. Deployment View**: `docs/architecture/07-deployment-view.md`
- **8. Cross-Cutting Concepts**:
  `docs/architecture/08-cross-cutting-concepts.md`
- **9. Architecture Decisions**:
  `docs/architecture/09-architecture-decisions.md`
- **10. Quality Requirements**:
  `docs/architecture/10-quality-requirements.md`
- **11. Risks and Technical Debts**:
  `docs/architecture/11-risks-and-technical-debts.md`
- **12. Glossary**: `docs/architecture/12-glossary.md`

C4 context, container, and component diagrams are stored as PlantUML sources
and generated SVGs under `docs/architecture/diagrams/`.

### User Stories

- **Inventory** (10 parent stories, Pareto Core 2/2):
  `docs/user-stories/README.md`
- **PRESENT-STORY-001: Present reception**:
  `docs/user-stories/present.md`
- **PRESENT-STORY-002: Family grouping**:
  `docs/user-stories/present-002-family-grouping.md`
- **PRESENT-STORY-003: Cancel family presents**:
  `docs/user-stories/present-003-cancel-family.md`
- **PRESENT-STORY-004: Get available presents**:
  `docs/user-stories/present-004-get-available-presents.md`
- **SCHEDULING-STORY-001: Elf assignment**:
  `docs/user-stories/scheduling.md`
- **SCHEDULING-STORY-002: Present holding**:
  `docs/user-stories/scheduling-002-present-holding.md`
- **SCHEDULING-STORY-003: Held present release**:
  `docs/user-stories/scheduling-003-held-release.md`
- **SCHEDULING-STORY-004: Elf availability tracking**:
  `docs/user-stories/scheduling-004-elf-availability.md`
- **LOADING-STORY-001: Present loading**:
  `docs/user-stories/loading-001-present-loading.md`
- **LOADING-STORY-002: Elf completion notification**:
  `docs/user-stories/loading-002-elf-completion-notification.md`

The story bundles contain the documented scenarios and their Story/Scenario
IDs. The inventory records 75 unique scenario IDs across the 10 parent stories.

### Build the Sphinx Site Locally

```bash
python -m pip install -r docs/requirements.txt
make -C docs html
make -C docs linkcheck
```

The generated site entry point is `docs/_build/html/index.html`. Sphinx
configuration, navigation, and dependencies are defined in `docs/conf.py`,
`docs/index.rst`, and `docs/requirements.txt`.

### Future GitHub Pages URL

```text
https://damjanovicteodora36.github.io/agentic-sdlc-teodora-damjanovic/
```

This is a future publication URL only. It is **not verified or live**, and no
remote GitHub Pages deployment has been confirmed. A deployment workflow
definition exists at `.github/workflows/docs-deploy.yml`; it has not been
claimed as executed or successful for the unpushed Module 6 commits.

## Repository Structure

```text
.
├── src/
│   ├── __main__.py              # Runnable end-to-end simulation
│   ├── present_management.py    # Present Management component
│   ├── scheduling.py            # Delivery Scheduling component
│   └── loading.py               # Sleigh Management component
├── tests/                       # pytest suite
├── docs/
│   ├── architecture/            # 12 arc42 chapters and C4 diagrams
│   ├── user-stories/            # Story inventory and 10 story bundles
│   ├── conf.py                  # Sphinx configuration
│   ├── index.rst                # Sphinx toctree
│   ├── Makefile                 # make html / make linkcheck
│   └── requirements.txt         # Documentation dependencies
├── .github/workflows/
│   ├── ci.yml                   # Application CI workflow definition
│   └── docs-deploy.yml          # GitHub Pages deployment workflow definition
├── Dockerfile                   # Python 3.12 container image
├── pyproject.toml               # Project metadata and tool configuration
└── README.md                    # This file
```

## Testing Approach

The tests are organized by component and named with Story/Scenario IDs. Each
test documents its behavior with GIVEN-WHEN-THEN comments. The suite covers
present reception, family grouping, cancellation, availability queries, elf
assignment, present holding, held-present release, loading, completion
notifications, and concurrent operations.

Run the full suite with:

```bash
python -m pytest tests/ -v
```

## Author and Course Context

- **Author:** Teodora Damjanovic
- **Repository:** `https://github.com/damjanovicteodora36/agentic-sdlc-teodora-damjanovic`
- **Course context:** Agentic SDLC Software Factory, Module 6 final project

This project was developed as part of the Agentic SDLC Software Factory
course. The arc42 chapter structure and user-story bundle format follow the
course materials.


## Interactive Demonstration

In addition to the original application, an optional terminal
demo demonstrates five scenarios using the existing components.

Run the interactive menu:

    python -m demo

Run all five scenarios automatically:

    python -m demo --scenario all

Run the demo using Docker:

    docker build -t kata .
    docker run --rm -it kata python -m demo
    docker run --rm kata python -m demo --scenario all

See docs/DEMO.md for detailed scenario explanations.

## License

The original source code, tests, and documentation authored for this project
are licensed under the [MIT License](LICENSE).

This project was developed for the Agentic SDLC Software Factory course. The
upstream course materials are licensed separately under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) by Momcilo Krunic
(LabSoft AI), as stated in the course repository
(`https://github.com/LabSoft-AI/Agentic-SDLC-Software-Factory-2026-11-16`).
The MIT License applies to this project's original work only and does not
relicense, replace, or override the upstream course materials or their
attribution requirement. Course-provided and course-derived templates,
including agent configuration guidance, remain subject to CC BY 4.0; those
agent configurations were adapted for this kata.
