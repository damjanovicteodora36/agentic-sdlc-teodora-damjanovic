"""Application entry point and Docker execution scenario tests.

Covers the runnable localhost deployment scenarios introduced for Module 6:
- PRESENT-INFRA-001.4-S1: documented Python entry point runs the monolith.
- PRESENT-INFRA-001.5-S2: the entry point exercises all three components.
- PRESENT-INFRA-001.6-S1: Docker test execution uses an explicit pytest command.
"""

import subprocess
import sys
from pathlib import Path

import pytest

from src import loading, present_management, scheduling

REPO_ROOT = Path(__file__).resolve().parents[1]
EXPLICIT_PYTEST = "python -m pytest tests/ -v --tb=short"


@pytest.fixture(autouse=True)
def cleanup_state():
    """Reset all module-level state before and after each scenario."""
    present_management.presents.clear()
    present_management.family_groups.clear()
    present_management.cancelled_families.clear()
    scheduling.available_elves.clear()
    scheduling.busy_elves.clear()
    scheduling.held_presents.clear()
    loading.loaded_presents.clear()
    yield
    present_management.presents.clear()
    present_management.family_groups.clear()
    present_management.cancelled_families.clear()
    scheduling.available_elves.clear()
    scheduling.busy_elves.clear()
    scheduling.held_presents.clear()
    loading.loaded_presents.clear()


# Story ID: PRESENT-INFRA-001.4
# Scenario ID: PRESENT-INFRA-001.4-S1
def test_present_infra_001_4_s1_python_m_src_runs_application():
    # GIVEN: The application is packaged as the documented `src` module
    # AND: No external service or interactive input is required
    # WHEN: The documented entry point `python -m src` is executed
    result = subprocess.run(
        [sys.executable, "-m", "src"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )

    # THEN: The application exits successfully
    assert result.returncode == 0, (
        f"python -m src failed with exit code {result.returncode}\n"
        f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    )

    # AND: It reports a meaningful end-to-end run
    assert "Christmas Delivery application starting" in result.stdout
    assert "Received present P001 for family F001" in result.stdout
    assert "Assigned present P001 to elf E001" in result.stdout
    assert "Recorded present P001 loaded by elf E001" in result.stdout
    assert "Processed completion for elf E001" in result.stdout
    assert "Christmas Delivery application finished successfully" in result.stdout


# Story ID: PRESENT-INFRA-001.5
# Scenario ID: PRESENT-INFRA-001.5-S2
def test_present_infra_001_5_s2_entry_point_exercises_all_components():
    # GIVEN: The application starts with empty in-memory state
    # AND: One elf is available for assignment
    from src.__main__ import run_application

    # WHEN: The application entry point runs the deterministic simulation
    exit_code = run_application()

    # THEN: It reports success
    assert exit_code == 0

    # AND: Present Management received and assigned the present
    assert present_management.presents["P001"]["status"] == "assigned"
    assert present_management.family_groups["F001"] == ["P001"]

    # AND: Sleigh Management recorded the loaded present
    assert loading.loaded_presents == ["P001"]

    # AND: Delivery Scheduling processed completion and freed the elf
    assert "E001" in scheduling.available_elves
    assert "E001" not in scheduling.busy_elves
    assert scheduling.held_presents == []


# Story ID: PRESENT-INFRA-001.5
# Scenario ID: PRESENT-INFRA-001.5-S2
def test_present_infra_001_5_s2_dockerfile_default_command_runs_application():
    # GIVEN: The Dockerfile packages the Python 3.12 modular monolith
    dockerfile = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
    cmd_lines = [
        line.strip()
        for line in dockerfile.splitlines()
        if line.strip().startswith("CMD ")
    ]

    # WHEN: The default container command is inspected
    # THEN: It runs the application entry point, not the test suite
    assert cmd_lines == ['CMD ["python", "-m", "src"]']


# Story ID: PRESENT-INFRA-001.6
# Scenario ID: PRESENT-INFRA-001.6-S1
def test_present_infra_001_6_s1_docker_checks_use_explicit_pytest():
    # GIVEN: CI and the pre-commit hook run tests inside the application image
    ci_workflow = (REPO_ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    docker_hook = (REPO_ROOT / "scripts/hooks/docker-test.sh").read_text(
        encoding="utf-8"
    )

    # WHEN: The configured Docker commands are inspected
    # THEN: Tests run through an explicit pytest command, not the default CMD
    assert EXPLICIT_PYTEST in ci_workflow
    assert EXPLICIT_PYTEST in docker_hook
