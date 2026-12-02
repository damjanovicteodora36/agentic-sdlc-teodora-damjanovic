"""Scenario tests for LOADING-STORY-001 and LOADING-STORY-002.

Implementation assumptions:
- ``loaded_presents`` stores present IDs, matching the ``load_present(present_id,
  elf_id)`` interface and the project's existing ``held_presents`` convention.
- Recording a load is idempotent so each present is recorded exactly once.
- Completion notification delegates to Delivery Scheduling and does not change
  the loaded record or the present status.
"""

import importlib
import threading

import pytest

from src import loading, present_management, scheduling


@pytest.fixture(autouse=True)
def cleanup_state():
    """Reset all module-level state before each scenario."""
    present_management.presents.clear()
    present_management.family_groups.clear()
    present_management.cancelled_families.clear()
    scheduling.available_elves.clear()
    scheduling.busy_elves.clear()
    scheduling.held_presents.clear()
    loading.loaded_presents.clear()


def _add_present(present_id: str, family_id: str, status: str) -> None:
    present_management.presents[present_id] = {
        "present_id": present_id,
        "family_id": family_id,
        "status": status,
    }


# Story ID: LOADING-STORY-001
# Scenario ID: LOADING-STORY-001-S1
# Story ID: LOADING-BE-001.1
# Scenario ID: LOADING-BE-001.1-S1
def test_loading_story_001_s1_and_be_001_1_s1_record_assigned_present():
    # GIVEN: Present "P001" has status "assigned"
    _add_present("P001", "F001", "assigned")

    # AND: Elf "E001" is in busy_elves with present "P001"
    scheduling.busy_elves["E001"] = "P001"

    # AND: The loaded_presents list is empty
    assert loading.loaded_presents == []

    # WHEN: Sleigh Management records that E001 loaded P001
    loading.load_present(present_id="P001", elf_id="E001")

    # THEN: Present "P001" is recorded in loaded_presents
    assert loading.loaded_presents == ["P001"]

    # AND: Present "P001" status remains "assigned"
    assert present_management.presents["P001"]["status"] == "assigned"

    # AND: Elf "E001" remains busy and is not available
    assert scheduling.busy_elves["E001"] == "P001"
    assert "E001" not in scheduling.available_elves


# Story ID: LOADING-STORY-001
# Scenario ID: LOADING-STORY-001-S2
# Story ID: LOADING-BE-001.1
# Scenario ID: LOADING-BE-001.1-S2
def test_loading_story_001_s2_and_be_001_1_s2_record_multiple_presents():
    # GIVEN: P001 is assigned to E001 and P002 is assigned to E002
    _add_present("P001", "F001", "assigned")
    _add_present("P002", "F002", "assigned")
    scheduling.busy_elves["E001"] = "P001"
    scheduling.busy_elves["E002"] = "P002"

    # AND: The loaded_presents list is empty
    assert loading.loaded_presents == []

    # WHEN: Sleigh Management records both loading operations
    loading.load_present(present_id="P001", elf_id="E001")
    loading.load_present(present_id="P002", elf_id="E002")

    # THEN: Both presents are recorded exactly once
    assert len(loading.loaded_presents) == 2
    assert set(loading.loaded_presents) == {"P001", "P002"}
    assert loading.loaded_presents.count("P001") == 1
    assert loading.loaded_presents.count("P002") == 1

    # AND: Re-recording an already loaded present does not duplicate it
    loading.load_present(present_id="P001", elf_id="E001")
    assert loading.loaded_presents.count("P001") == 1
    assert len(loading.loaded_presents) == 2

    # AND: Present statuses and busy assignments are unchanged by loading
    assert present_management.presents["P001"]["status"] == "assigned"
    assert present_management.presents["P002"]["status"] == "assigned"
    assert scheduling.busy_elves == {"E001": "P001", "E002": "P002"}


# Story ID: LOADING-BE-001.1
# Scenario ID: LOADING-BE-001.1-S3
def test_loading_be_001_1_s3_loading_does_not_release_elf():
    # GIVEN: Elf "E001" is busy with present "P001"
    _add_present("P001", "F001", "assigned")
    scheduling.busy_elves["E001"] = "P001"
    scheduling.available_elves.clear()

    # WHEN: The loading of "P001" is recorded
    loading.load_present(present_id="P001", elf_id="E001")

    # THEN: Elf "E001" is still in busy_elves
    assert "E001" in scheduling.busy_elves
    assert scheduling.busy_elves["E001"] == "P001"

    # AND: Elf "E001" is not added to available_elves
    assert "E001" not in scheduling.available_elves


# Story ID: LOADING-INFRA-001.1
# Scenario ID: LOADING-INFRA-001.1-S1
def test_loading_infra_001_1_s1_initialize_loaded_presents_state():
    # GIVEN: The application starts and in-memory state must be initialized
    # WHEN: Sleigh Management is initialized
    importlib.reload(loading)

    # THEN: The loaded_presents list is created empty
    assert isinstance(loading.loaded_presents, list)
    assert loading.loaded_presents == []

    # AND: A synchronization primitive protects the state
    assert isinstance(loading._lock, type(threading.Lock()))

    # AND: The state is ready to record present loading
    loading.load_present(present_id="P001", elf_id="E001")
    assert loading.loaded_presents == ["P001"]


# Story ID: LOADING-INFRA-001.1
# Scenario ID: LOADING-INFRA-001.1-S2
def test_loading_infra_001_1_s2_thread_safe_concurrent_recording():
    # GIVEN: The loaded_presents state is initialized and empty
    assert loading.loaded_presents == []

    # AND: Multiple elves may load presents concurrently
    present_ids = [f"P{index:03d}" for index in range(1, 21)]
    for present_id in present_ids:
        _add_present(present_id, "F001", "assigned")
        scheduling.busy_elves[f"E{present_id[1:]}"] = present_id

    exceptions = []
    barrier = threading.Barrier(len(present_ids))

    def loading_worker(present_id):
        try:
            barrier.wait(timeout=5.0)
            loading.load_present(present_id=present_id, elf_id=f"E{present_id[1:]}")
        except Exception as exc:  # pragma: no cover - failure capture
            exceptions.append(exc)

    threads = [
        threading.Thread(target=loading_worker, args=(present_id,))
        for present_id in present_ids
    ]

    # WHEN: Multiple threads record loading operations concurrently
    for thread in threads:
        thread.start()

    # THEN: All threads complete without exceptions
    for thread in threads:
        thread.join(timeout=10.0)
    assert not any(thread.is_alive() for thread in threads)
    assert exceptions == []

    # AND: No loading record is lost or duplicated
    assert len(loading.loaded_presents) == len(present_ids)
    assert len(set(loading.loaded_presents)) == len(present_ids)
    assert set(loading.loaded_presents) == set(present_ids)


# Story ID: LOADING-STORY-002
# Scenario ID: LOADING-STORY-002-S1
# Story ID: LOADING-BE-002.1
# Scenario ID: LOADING-BE-002.1-S1
def test_loading_story_002_s1_and_be_002_1_s1_completion_notification():
    # GIVEN: E001 is busy with P001 and P001 is recorded as loaded
    _add_present("P001", "F001", "assigned")
    scheduling.busy_elves["E001"] = "P001"
    scheduling.available_elves.clear()
    loading.loaded_presents.append("P001")

    # AND: The held_presents list is empty
    assert scheduling.held_presents == []

    # WHEN: Sleigh Management sends the completion notification for E001
    loading.elf_assignment_completed(elf_id="E001")

    # THEN: Delivery Scheduling completion handling removes E001 from busy
    assert "E001" not in scheduling.busy_elves

    # AND: E001 remains available because no present is held
    assert "E001" in scheduling.available_elves

    # AND: The loaded record and present status are unchanged
    assert loading.loaded_presents == ["P001"]
    assert present_management.presents["P001"]["status"] == "assigned"


# Story ID: LOADING-STORY-002
# Scenario ID: LOADING-STORY-002-S2
def test_loading_story_002_s2_multiple_elves_complete_independently():
    # GIVEN: E001 is busy with P001 and E002 is busy with P002
    _add_present("P001", "F001", "assigned")
    _add_present("P002", "F002", "assigned")
    scheduling.busy_elves["E001"] = "P001"
    scheduling.busy_elves["E002"] = "P002"
    scheduling.available_elves.clear()
    loading.loaded_presents.extend(["P001", "P002"])

    # AND: The held_presents list is empty
    assert scheduling.held_presents == []

    # WHEN: Sleigh Management sends both completion notifications
    loading.elf_assignment_completed(elf_id="E001")
    loading.elf_assignment_completed(elf_id="E002")

    # THEN: Both elves are removed from busy and remain available
    assert scheduling.busy_elves == {}
    assert scheduling.available_elves == {"E001", "E002"}

    # AND: Neither notification affected the other elf or loaded records
    assert loading.loaded_presents == ["P001", "P002"]
    assert present_management.presents["P001"]["status"] == "assigned"
    assert present_management.presents["P002"]["status"] == "assigned"


# Story ID: LOADING-BE-002.1
# Scenario ID: LOADING-BE-002.1-S2
def test_loading_be_002_1_s2_completion_does_not_alter_records_or_status():
    # GIVEN: P001 is loaded with status "assigned" and E001 is busy with it
    _add_present("P001", "F001", "assigned")
    scheduling.busy_elves["E001"] = "P001"
    scheduling.available_elves.clear()
    loading.loaded_presents.append("P001")

    # WHEN: Sleigh Management sends the completion notification for E001
    loading.elf_assignment_completed(elf_id="E001")

    # THEN: loaded_presents still contains P001
    assert loading.loaded_presents == ["P001"]

    # AND: Present status remains "assigned"
    assert present_management.presents["P001"]["status"] == "assigned"

    # AND: No new present status is introduced
    assert set(
        present["status"] for present in present_management.presents.values()
    ) == {"assigned"}


# Story ID: LOADING-BE-002.1
# Scenario ID: LOADING-BE-002.1-S3
def test_loading_be_002_1_s3_concurrent_completion_notifications():
    # GIVEN: E001 and E002 are busy with P001 and P002, both recorded as loaded
    _add_present("P001", "F001", "assigned")
    _add_present("P002", "F002", "assigned")
    scheduling.busy_elves["E001"] = "P001"
    scheduling.busy_elves["E002"] = "P002"
    scheduling.available_elves.clear()
    loading.loaded_presents.extend(["P001", "P002"])

    # AND: The held_presents list is empty
    assert scheduling.held_presents == []

    exceptions = []
    barrier = threading.Barrier(2)

    def completion_worker(elf_id):
        try:
            barrier.wait(timeout=5.0)
            loading.elf_assignment_completed(elf_id=elf_id)
        except Exception as exc:  # pragma: no cover - failure capture
            exceptions.append(exc)

    threads = [
        threading.Thread(target=completion_worker, args=("E001",)),
        threading.Thread(target=completion_worker, args=("E002",)),
    ]

    # WHEN: Completion notifications for E001 and E002 run concurrently
    for thread in threads:
        thread.start()

    # THEN: Both notifications complete without exceptions
    for thread in threads:
        thread.join(timeout=10.0)
    assert not any(thread.is_alive() for thread in threads)
    assert exceptions == []

    # AND: Both elves are moved to available_elves and remain available
    assert scheduling.busy_elves == {}
    assert scheduling.available_elves == {"E001", "E002"}

    # AND: No completion was lost or applied to the wrong elf
    assert loading.loaded_presents == ["P001", "P002"]
    assert present_management.presents["P001"]["status"] == "assigned"
    assert present_management.presents["P002"]["status"] == "assigned"


# Story ID: LOADING-STORY-002
# Scenario ID: LOADING-STORY-002-S1
# Integration: Sleigh completion notification must reuse Delivery Scheduling's
# existing held-present release logic rather than reimplementing it.
def test_loading_story_002_s1_completion_notification_triggers_held_release():
    # GIVEN: P001 is held while E001 is busy with P002 and E002 is busy
    _add_present("P000", "F000", "assigned")
    _add_present("P001", "F001", "available")
    _add_present("P002", "F002", "assigned")
    scheduling.busy_elves["E001"] = "P002"
    scheduling.busy_elves["E002"] = "P000"
    scheduling.available_elves.clear()
    scheduling.held_presents.clear()
    loading.loaded_presents.append("P002")

    scheduling.hold_present(present_id="P001")
    assert scheduling.held_presents == ["P001"]

    # WHEN: Sleigh Management sends the completion notification for E001
    loading.elf_assignment_completed(elf_id="E001")

    # THEN: Existing Delivery Scheduling held-release logic runs
    assert scheduling.busy_elves["E001"] == "P001"
    assert "P001" not in scheduling.held_presents

    # AND: Delivery Scheduling owns the resulting assignment and status
    assert present_management.presents["P001"]["status"] == "assigned"
    assert "E001" not in scheduling.available_elves
