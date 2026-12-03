# Christmas Delivery — Demonstration Guide

This guide offers **two ways to demonstrate the existing Python 3.12 kata**:

1. **Standard application run** (`python -m src`): the official, unchanged, deterministic end-to-end simulation.
2. **Optional interactive terminal demo** (`python -m demo`): a presentation layer that calls the three existing application components without changing their logic.

The kata is a single-process modular monolith with in-memory state. **There is no graphical interface, database, web API, or network service.**

## Requirements and working directory

Run commands from the **repository root** (the directory containing `src/`, `tests/` and `Dockerfile`). You need either Python 3.12 with `pytest` installed, or Docker.

For local tests, from the repository root:

```bash
python -m pip install pytest pytest-bdd
```

No third-party Python packages are required for the normal application run or the interactive demo itself.

## A. Standard run — original application (recommended first)

```bash
python -m src
```

Expected key output:

```text
Christmas Delivery application starting
Available elves: ['E001']
Received present P001 for family F001
Assigned present P001 to elf E001
Recorded present P001 loaded by elf E001
Processed completion for elf E001
Final state: presents={P001: assigned}, loaded_presents=['P001'], available_elves=['E001'], busy_elves={}
Christmas Delivery application finished successfully
```

This demonstrates **Present Management → Delivery Scheduling → Sleigh Management → completion notification**. It uses one present (`P001`), one family (`F001`), and one elf (`E001`). Successful execution exits with status `0`.

## B. Optional interactive terminal demo

```bash
python -m demo
```

Choose a scenario from the menu. Each selection starts from fresh, independent in-memory state and prints both step-by-step actions and the final state.

| Choice | Scenario | Demonstrated behavior |
|---|---|---|
| 1 | Normal delivery | Receive → assign → load → complete |
| 2 | Multiple presents, one family | Family grouping, independent elf assignments and loading |
| 3 | Cancel a family's presents | Cancel only available presents belonging to the selected family; another family's present stays available |
| 4 | Hold and release | When the sole elf is busy, a present waits; completion automatically assigns the waiting present to that elf |
| 5 | Multiple elves and a waiting present | Two elves are busy, a third present waits and is assigned after an elf completes work |
| 6 | Automated tests | Runs `pytest tests/ -v --tb=short` |
| 0 | Exit | Leaves the demo |

To run a specific scenario without the menu (useful in demonstrations and CI-like environments):

```bash
python -m demo --scenario 4
python -m demo --scenario all
python -m demo --scenario tests
```

**Important state semantics:** a present stays `assigned` after a completed loading task; completion releases the elf, not the present. If held presents exist, Delivery Scheduling immediately assigns one to the newly freed elf. This demo deliberately does **not** introduce a new `delivered` status.

## C. Automated tests

```bash
python -m pytest tests/ -v --tb=short
```

The original project had **53 passing tests** before the optional demo was added. This command should pass all existing tests and any separately added demo smoke tests. It demonstrates reception, family grouping, cancellation, concurrency, elf assignment, hold/release, loading, and cross-component behavior.

## D. Docker demonstration

Build an image from the project root:

```bash
docker build -t kata .
```

Run the original application (default Docker command):

```bash
docker run --rm kata
```

Run the interactive demo (interactive terminal required):

```bash
docker run --rm -it kata python -m demo
```

Run a chosen demo scenario without interactive input:

```bash
docker run --rm kata python -m demo --scenario 4
```

Run the test suite in Docker:

```bash
docker run --rm kata python -m pytest tests/ -v --tb=short
```

The optional demo does not change the Dockerfile's default command: `docker run --rm kata` still launches `python -m src`.

## E. Interpreting the demo's output

- **RECEIVED:** a gift was stored in Present Management with status `available`.
- **ASSIGNED:** Delivery Scheduling assigned a present to an available elf; the present status becomes `assigned` and the elf becomes busy.
- **HELD:** no elf was available; the present ID was added to the waiting list while its status remains `available`.
- **AUTO-ASSIGNED:** a completed task caused Delivery Scheduling to assign a waiting present to a newly freed elf.
- **LOADED:** Sleigh Management recorded the present ID on the sleigh.
- **COMPLETED:** Sleigh Management notified Delivery Scheduling about an elf's completed assignment.
- **CURRENT STATE:** lists presents, family groups, cancelled families, available/busy elves, held presents and loaded presents.
- **SCENARIO COMPLETED SUCCESSFULLY:** the demo's assertions for that scenario all passed.

## F. Source files and architecture

- `src/present_management.py` — receive, group, cancel and list available presents.
- `src/scheduling.py` — assign elves, hold/release presents and track elf availability.
- `src/loading.py` — record loading and forward completion notifications.
- `src/__main__.py` — original, unchanged standard run.
- `demo/__main__.py` — optional terminal demo.
- `tests/` — existing pytest tests.
- `docs/architecture/` — 12 arc42 chapters and C4 diagrams.
- `docs/user-stories/` — user-story inventory and scenario specifications.

For full project documentation, build the Sphinx site:

```bash
python -m pip install -r docs/requirements.txt
make -C docs html
```

Then open `docs/_build/html/index.html` in a browser.

## G. Notes for defense and reproducibility

The standard demonstration and automated tests are the primary project verification. The optional menu is only a clearer way to present existing behavior, **not a new user story or change to the approved architecture**. The demo uses deterministic IDs and resets its in-memory state before each scenario. It does not save data between runs, and it does not simulate a networked service.

If the menu does not accept input inside Docker, ensure it was started with `-it`. For a noninteractive presentation use `--scenario all` or a single `--scenario N`.
