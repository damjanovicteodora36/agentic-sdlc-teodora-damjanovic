import threading

import pytest

from src.present_management import (
    family_groups,
    get_available_presents,
    presents,
    receive_present,
)
from src.scheduling import (
    assign_present_to_elf,
    available_elves,
    busy_elves,
    elf_assignment_completed,
)


# Story ID: SCHEDULING-STORY-001
# Scenario ID: SCHEDULING-STORY-001-S1
# Story ID: SCHEDULING-BE-001.1
# Scenario ID: SCHEDULING-BE-001.1-S1
def test_scheduling_be_001_1_s1_assign_available_present():
    # GIVEN: The available_elves set contains elf "E001"
    available_elves.clear()
    available_elves.add("E001")

    # AND: The busy_elves dictionary is empty
    busy_elves.clear()

    # AND: Present "P001" is available from Present Management
    presents.clear()
    presents["P001"] = {
        "present_id": "P001",
        "family_id": "F001",
        "status": "available",
    }

    # WHEN: assign_present_to_elf is called
    assignment = assign_present_to_elf(present_id="P001", elf_id="E001")

    # THEN: Elf "E001" is removed from available_elves
    assert "E001" not in available_elves

    # AND: Elf "E001" is added to busy_elves with value "P001"
    assert busy_elves["E001"] == "P001"

    # AND: The assignment record is returned
    assert assignment is not None

    # AND: Present status is updated to "assigned"
    assert presents["P001"]["status"] == "assigned"


# Story ID: SCHEDULING-BE-001.2
# Scenario ID: SCHEDULING-BE-001.2-S1


def test_scheduling_be_001_2_s1_atomic_elf_assignment():
    # GIVEN: The available_elves set contains elf "E001" only
    available_elves.clear()
    available_elves.add("E001")

    # AND: The busy_elves dictionary is empty
    busy_elves.clear()

    # AND: Present "P001" and "P002" are available from Present Management
    presents.clear()
    presents["P001"] = {
        "present_id": "P001",
        "family_id": "F001",
        "status": "available",
    }
    presents["P002"] = {
        "present_id": "P002",
        "family_id": "F002",
        "status": "available",
    }

    # Track exceptions raised in worker threads
    exceptions = []

    # Track successful assignments
    assignments = []
    assignments_lock = threading.Lock()

    # Worker function: both threads try to assign E001
    def assignment_worker(present_id, elf_id):
        try:
            barrier.wait(timeout=5.0)
            result = assign_present_to_elf(present_id=present_id, elf_id=elf_id)
            with assignments_lock:
                assignments.append(result)
        except Exception as e:
            exceptions.append(e)

    # Use barrier to synchronize both threads
    barrier = threading.Barrier(2)

    # Create threads that BOTH request the same elf E001
    thread_a = threading.Thread(
        target=assignment_worker, args=("P001", "E001"), name="Thread-A"
    )
    thread_b = threading.Thread(
        target=assignment_worker, args=("P002", "E001"), name="Thread-B"
    )

    # WHEN: Both threads concurrently request the same elf E001
    thread_a.start()
    thread_b.start()

    # THEN: Both threads complete without exceptions
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)

    assert not thread_a.is_alive(), "Thread-A did not complete"
    assert not thread_b.is_alive(), "Thread-B did not complete"
    assert len(exceptions) == 0, f"Unexpected exceptions: {exceptions}"

    # AND: Only one assignment succeeded (atomic availability check)
    successful_assignments = [a for a in assignments if a is not None]
    assert len(successful_assignments) == 1, (
        f"Expected 1 successful assignment, got {len(successful_assignments)}: "
        f"{assignments}"
    )

    # AND: The single successful assignment matches busy_elves["E001"]
    assert successful_assignments[0] == {
        "elf_id": "E001",
        "present_id": busy_elves["E001"],
    }

    # AND: E001 is in busy_elves with exactly one mapping
    assert len(busy_elves) == 1
    assert "E001" in busy_elves

    # AND: E001 is no longer in available_elves
    assert "E001" not in available_elves

    # AND: The assigned present has status "assigned"
    assigned_present = busy_elves["E001"]
    assert presents[assigned_present]["status"] == "assigned"

    # AND: The other present remains "available"
    for pid in ["P001", "P002"]:
        if pid != assigned_present:
            assert presents[pid]["status"] == "available"

    # AND: Present state is consistent
    assert len(successful_assignments) == 1
    assert successful_assignments[0]["elf_id"] == "E001"
    assert successful_assignments[0]["present_id"] == assigned_present


# Story ID: PRESENT-STORY-004
# Scenario ID: PRESENT-STORY-004-S1
# Story ID: PRESENT-BE-004.1
# Scenario ID: PRESENT-BE-004.1-S1
# Scenario ID: PRESENT-BE-004.1-S3
# Story ID: SCHEDULING-INFRA-001.2
# Scenario ID: SCHEDULING-INFRA-001.2-S1
def test_scheduling_infra_001_2_s1_query_available_presents():
    # GIVEN: Present Management maintains presents dictionary with available
    # and assigned presents
    from src.present_management import presents

    presents.clear()

    # AND: Present "P001" is available
    presents["P001"] = {
        "present_id": "P001",
        "family_id": "F001",
        "status": "available",
    }

    # AND: Present "P002" is assigned
    presents["P002"] = {
        "present_id": "P002",
        "family_id": "F002",
        "status": "assigned",
    }

    # AND: Present "P003" is available
    presents["P003"] = {
        "present_id": "P003",
        "family_id": "F003",
        "status": "available",
    }

    # WHEN: get_available_presents() is called on Present Management
    available = get_available_presents()

    # THEN: Only presents with status "available" are returned
    assert len(available) == 2
    assert "P001" in available
    assert "P003" in available

    # AND: Assigned presents are excluded from the result
    assert "P002" not in available

    # AND: The original inventory remains unchanged
    assert len(presents) == 3
    assert presents["P001"]["status"] == "available"
    assert presents["P002"]["status"] == "assigned"
    assert presents["P003"]["status"] == "available"


# Story ID: SCHEDULING-INFRA-001.3
# Scenario ID: SCHEDULING-INFRA-001.3-S1


def test_scheduling_infra_001_3_s1_elf_completion():
    # GIVEN: Elf "E001" has completed loading present "P001" onto the sleigh
    available_elves.clear()
    busy_elves.clear()

    # AND: Present "P001" is assigned to elf "E001"
    presents.clear()
    presents["P001"] = {
        "present_id": "P001",
        "family_id": "F001",
        "status": "assigned",
    }
    busy_elves["E001"] = "P001"

    # AND: Elf "E001" is NOT in available_elves
    assert "E001" not in available_elves

    # WHEN: Sleigh Management calls elf_assignment_completed(elf_id="E001")
    elf_assignment_completed(elf_id="E001")

    # THEN: Elf "E001" is removed from busy_elves
    assert "E001" not in busy_elves

    # AND: Elf "E001" is added to available_elves
    assert "E001" in available_elves


# Story ID: SCHEDULING-STORY-001
# Scenario ID: SCHEDULING-STORY-001-S2


def test_scheduling_story_001_s2_multiple_elf_assignments():
    # GIVEN: Present "P001" and "P002" are in the "available" status
    # in Present Management inventory
    presents.clear()
    presents["P001"] = {
        "present_id": "P001",
        "family_id": "F001",
        "status": "available",
    }
    presents["P002"] = {
        "present_id": "P002",
        "family_id": "F002",
        "status": "available",
    }

    # AND: Elf "E001" and "E002" are in the `available_elves` set
    available_elves.clear()
    available_elves.update(["E001", "E002"])

    # AND: The `busy_elves` dictionary is empty
    busy_elves.clear()

    # WHEN: Mrs Claus calls assign_present_to_elf for both elves
    assignment_1 = assign_present_to_elf(present_id="P001", elf_id="E001")
    assignment_2 = assign_present_to_elf(present_id="P002", elf_id="E002")

    # THEN: Elf "E001" receives present "P001" and is moved to busy_elves
    assert assignment_1 is not None
    assert assignment_1 == {"elf_id": "E001", "present_id": "P001"}
    assert busy_elves["E001"] == "P001"

    # AND: Elf "E002" receives present "P002" and is moved to busy_elves
    assert assignment_2 is not None
    assert assignment_2 == {"elf_id": "E002", "present_id": "P002"}
    assert busy_elves["E002"] == "P002"

    # AND: Both presents are marked as "assigned" in Present Management
    assert presents["P001"]["status"] == "assigned"
    assert presents["P002"]["status"] == "assigned"

    # AND: No duplicate assignments occur
    assert len(busy_elves) == 2
    assert busy_elves == {"E001": "P001", "E002": "P002"}

    # AND: Both elves are removed from available_elves
    assert "E001" not in available_elves
    assert "E002" not in available_elves
    assert len(available_elves) == 0


# Story ID: SCHEDULING-INFRA-001.1
# Scenario ID: SCHEDULING-INFRA-001.1-S1


def test_scheduling_infra_001_1_s1_concurrent_assignments():
    # GIVEN: The available_elves set contains elves "E001" and "E002"
    available_elves.clear()
    available_elves.update(["E001", "E002"])

    # AND: The busy_elves dictionary is empty
    busy_elves.clear()

    # AND: Present "P001" and "P002" are available from Present Management
    presents.clear()
    presents["P001"] = {
        "present_id": "P001",
        "family_id": "F001",
        "status": "available",
    }
    presents["P002"] = {
        "present_id": "P002",
        "family_id": "F002",
        "status": "available",
    }

    # Track exceptions raised in worker threads
    exceptions = []

    # Track successful assignments
    assignments = []
    assignments_lock = threading.Lock()

    # Worker function: concurrent assignment calls for different elves
    def assignment_worker(present_id, elf_id):
        try:
            barrier.wait(timeout=5.0)
            result = assign_present_to_elf(present_id=present_id, elf_id=elf_id)
            with assignments_lock:
                assignments.append(result)
        except Exception as e:
            exceptions.append(e)

    # Use barrier to synchronize both threads
    barrier = threading.Barrier(2)

    # Create threads that request DIFFERENT elves concurrently
    thread_a = threading.Thread(
        target=assignment_worker, args=("P001", "E001"), name="Thread-A"
    )
    thread_b = threading.Thread(
        target=assignment_worker, args=("P002", "E002"), name="Thread-B"
    )

    # WHEN: Both threads concurrently assign different elves
    thread_a.start()
    thread_b.start()

    # THEN: Both threads complete without exceptions
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)

    assert not thread_a.is_alive(), "Thread-A did not complete"
    assert not thread_b.is_alive(), "Thread-B did not complete"
    assert len(exceptions) == 0, f"Unexpected exceptions: {exceptions}"

    # AND: Both assignments are non-None and match exact expected mappings
    assert (
        len(assignments) == 2
    ), f"Expected 2 successful assignments, got {len(assignments)}: {assignments}"

    # E001 -> P001
    assignment_e001_p001 = next(
        (a for a in assignments if a["elf_id"] == "E001" and a["present_id"] == "P001"),
        None,
    )
    assert assignment_e001_p001 is not None, "E001 -> P001 assignment not found"

    # E002 -> P002
    assignment_e002_p002 = next(
        (a for a in assignments if a["elf_id"] == "E002" and a["present_id"] == "P002"),
        None,
    )
    assert assignment_e002_p002 is not None, "E002 -> P002 assignment not found"

    # AND: E001 is in busy_elves with present P001
    assert "E001" in busy_elves
    assert busy_elves["E001"] == "P001"

    # AND: E002 is in busy_elves with present P002
    assert "E002" in busy_elves
    assert busy_elves["E002"] == "P002"

    # AND: Both presents are marked as "assigned"
    assert presents["P001"]["status"] == "assigned"
    assert presents["P002"]["status"] == "assigned"

    # AND: No race condition corrupts available_elves state (both moved to busy)
    assert len(available_elves) == 0
    assert "E001" not in available_elves
    assert "E002" not in available_elves


# Story ID: SCHEDULING-STORY-001
# Scenario ID: SCHEDULING-STORY-001-S3


def test_scheduling_story_001_s3_cross_component_concurrent_operations():
    # GIVEN: Present "P001" is in the "available" status in Present Management
    # inventory
    presents.clear()
    family_groups.clear()

    presents["P001"] = {
        "present_id": "P001",
        "family_id": "F001",
        "status": "available",
    }

    # AND: Elf "E001" is in the `available_elves` set in Delivery Scheduling
    available_elves.clear()
    available_elves.add("E001")

    # AND: The `busy_elves` dictionary is empty
    busy_elves.clear()

    # Track exceptions raised in worker threads
    exceptions = []

    # Track assignment result
    assignment_result = []
    assignment_lock = threading.Lock()

    # WHEN: Mrs Claus calls assign_present_to_elf while Present Management
    # processes receive_present
    def assignment_worker():
        try:
            barrier.wait(timeout=5.0)
            result = assign_present_to_elf(present_id="P001", elf_id="E001")
            with assignment_lock:
                assignment_result.append(result)
        except Exception as e:
            exceptions.append(e)

    def present_arrival_worker():
        try:
            barrier.wait(timeout=5.0)
            receive_present(present_id="P002", family_id="F002")
        except Exception as e:
            exceptions.append(e)

    # Use barrier to synchronize both threads
    barrier = threading.Barrier(2)

    # Create threads for concurrent operations
    thread_a = threading.Thread(target=assignment_worker, name="Thread-A")
    thread_b = threading.Thread(target=present_arrival_worker, name="Thread-B")

    thread_a.start()
    thread_b.start()

    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)

    # THEN: Both threads completed without exceptions
    assert not thread_a.is_alive(), "Thread-A did not complete"
    assert not thread_b.is_alive(), "Thread-B did not complete"
    assert len(exceptions) == 0, f"Unexpected exceptions: {exceptions}"

    # AND: Elf "E001" receives present "P001" (atomic assignment)
    assert len(assignment_result) == 1
    assert assignment_result[0] == {"elf_id": "E001", "present_id": "P001"}

    # AND: Present "P002" is added to inventory without conflict
    assert "P002" in presents
    assert presents["P002"]["present_id"] == "P002"
    assert presents["P002"]["family_id"] == "F002"
    assert presents["P002"]["status"] == "available"

    # AND: E001 is moved to busy_elves
    assert "E001" in busy_elves
    assert busy_elves["E001"] == "P001"

    # AND: E001 is removed from available_elves
    assert "E001" not in available_elves

    # AND: Present "P001" is marked assigned
    assert presents["P001"]["status"] == "assigned"

    # AND: Family group for F002 contains P002
    assert "F002" in family_groups
    assert "P002" in family_groups["F002"]

    # AND: No race condition corrupts state
    # Verify final state consistency
    assert len(presents) == 2
    assert presents["P001"]["status"] == "assigned"


# Story ID: SCHEDULING-STORY-004
# Scenario ID: SCHEDULING-STORY-004-S1
# Story ID: SCHEDULING-BE-004.1
# Scenario ID: SCHEDULING-BE-004.1-S1


def test_scheduling_be_004_1_s1_given_mixed_available_when_get_then_available_only():
    # GIVEN: The available_elves set contains elves "E001" and "E003"
    from src.scheduling import available_elves, busy_elves, get_available_elves

    available_elves.clear()
    available_elves.update(["E001", "E003"])

    # AND: The busy_elves dictionary contains "E002" with present "P001"
    busy_elves.clear()
    busy_elves["E002"] = "P001"

    # WHEN: get_available_elves() is called
    result = get_available_elves()

    # THEN: The function returns {"E001", "E003"}
    assert result == {"E001", "E003"}

    # AND: Elf "E002" is excluded (busy)
    assert "E002" not in result


# Story ID: SCHEDULING-STORY-004
# Scenario ID: SCHEDULING-STORY-004-S2
# Story ID: SCHEDULING-BE-004.1
# Scenario ID: SCHEDULING-BE-004.1-S2


def test_scheduling_be_004_1_s2_given_no_available_when_get_then_empty_set():
    # GIVEN: The available_elves set is empty
    from src.scheduling import available_elves, busy_elves, get_available_elves

    available_elves.clear()

    # AND: The busy_elves dictionary contains all elves
    busy_elves.clear()
    busy_elves["E001"] = "P001"
    busy_elves["E002"] = "P002"

    # WHEN: get_available_elves() is called
    result = get_available_elves()

    # THEN: An empty set is returned
    assert result == set()


# Story ID: PRESENT-STORY-004
# Scenario ID: PRESENT-STORY-004-S2
# Story ID: PRESENT-BE-004.1
# Scenario ID: PRESENT-BE-004.1-S2


def test_present_be_004_1_s2_given_no_available_presents_when_get_then_empty():
    # GIVEN: All presents in the inventory have status "assigned"
    from src.present_management import get_available_presents, presents

    presents.clear()

    presents["P001"] = {
        "present_id": "P001",
        "family_id": "F001",
        "status": "assigned",
    }
    presents["P002"] = {
        "present_id": "P002",
        "family_id": "F002",
        "status": "assigned",
    }

    # WHEN: get_available_presents() is called
    available = get_available_presents()

    # THEN: An empty dictionary is returned
    assert len(available) == 0
    assert available == {}


# Story ID: SCHEDULING-BE-004.1
# Scenario ID: SCHEDULING-BE-004.1-S3
def test_scheduling_be_004_1_s3_concurrent_read_with_writes_get_available_elves():
    # GIVEN: The available_elves set contains multiple elves
    from src.scheduling import (
        assign_present_to_elf,
        available_elves,
        busy_elves,
        get_available_elves,
    )

    available_elves.clear()
    available_elves.update(["E001", "E002", "E003"])
    busy_elves.clear()

    exceptions = []
    read_results = []
    results_lock = threading.Lock()

    # Worker function: read available elves concurrently with assignments
    def read_worker():
        try:
            for _ in range(10):
                result = get_available_elves()
                with results_lock:
                    read_results.append(result)
        except Exception as exc:
            exceptions.append(exc)

    # Worker function: assign an available elf
    def assignment_worker(present_id, elf_id):
        try:
            assign_present_to_elf(present_id=present_id, elf_id=elf_id)
        except Exception as exc:
            exceptions.append(exc)

    threads = [
        threading.Thread(target=read_worker),
        threading.Thread(target=assignment_worker, args=("P001", "E001")),
        threading.Thread(target=assignment_worker, args=("P002", "E002")),
    ]

    # WHEN: Thread A reads while threads B and C assign elves
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10.0)

    # THEN: All reads return consistent snapshots without corruption
    assert not any(thread.is_alive() for thread in threads)
    assert exceptions == []
    assert read_results
    assert all(isinstance(result, set) for result in read_results)
    assert all(result <= {"E001", "E002", "E003"} for result in read_results)

    # AND: The final view excludes the two elves that were assigned
    assert get_available_elves() == {"E003"}


# Story ID: SCHEDULING-BE-004.1
# Scenario ID: SCHEDULING-BE-004.1-S4
def test_scheduling_be_004_1_s4_available_elves_after_completion():
    # GIVEN: Elf "E001" is busy with present "P001"
    from src.present_management import presents
    from src.scheduling import (
        available_elves,
        busy_elves,
        elf_assignment_completed,
        get_available_elves,
    )

    available_elves.clear()
    busy_elves.clear()
    presents.clear()
    presents["P001"] = {
        "present_id": "P001",
        "family_id": "F001",
        "status": "assigned",
    }
    busy_elves["E001"] = "P001"

    # WHEN: elf_assignment_completed(elf_id="E001") is called
    elf_assignment_completed(elf_id="E001")

    # THEN: The query returns a set containing "E001"
    result = get_available_elves()
    assert "E001" in result

    # AND: Elf "E001" has been moved from busy to available
    assert "E001" not in busy_elves


# Story ID: SCHEDULING-INFRA-004.1
# Scenario ID: SCHEDULING-INFRA-004.1-S1
def test_scheduling_infra_004_1_s1_concurrent_availability_operations():
    # GIVEN: The available_elves set and busy_elves dictionary are initialized
    from src.scheduling import available_elves, busy_elves, get_available_elves

    available_elves.clear()
    available_elves.update(["E001", "E002", "E003"])
    busy_elves.clear()

    # Track exceptions and results
    exceptions = []
    read_results = []
    results_lock = threading.Lock()

    # Worker function: read available elves concurrently with assignments
    def read_worker(iterations=10):
        try:
            import time

            for _ in range(iterations):
                time.sleep(0.001)
                result = get_available_elves()
                with results_lock:
                    read_results.append(result)
        except Exception as e:
            exceptions.append(e)

    # Worker function: assign present to an available elf
    def assignment_worker(present_id, elf_id):
        try:
            import time

            from src.scheduling import assign_present_to_elf

            time.sleep(0.001)
            assign_present_to_elf(present_id=present_id, elf_id=elf_id)
        except Exception as e:
            exceptions.append(e)

    # Create threads: 2 assignments, 2 readers
    threads = []

    threads.append(
        threading.Thread(
            target=assignment_worker, args=("P001", "E001"), name="Assign-E001"
        )
    )
    threads.append(
        threading.Thread(
            target=assignment_worker, args=("P002", "E002"), name="Assign-E002"
        )
    )
    threads.append(threading.Thread(target=read_worker, name="Read-A"))
    threads.append(threading.Thread(target=read_worker, name="Read-B"))

    # WHEN: Readers query availability while assignments mutate elf state
    for t in threads:
        t.start()

    # THEN: All threads completed without exceptions
    for t in threads:
        t.join(timeout=10.0)

    assert not any(t.is_alive() for t in threads), "Not all threads completed"
    assert len(exceptions) == 0, f"Exceptions raised: {exceptions}"

    # AND: get_available_elves returns sets (no None or corrupted data)
    assert all(
        isinstance(r, set) for r in read_results
    ), f"All reads must return sets, got: {read_results}"

    # AND: Final state - E001 and E002 are busy, E003 is available
    final_available = get_available_elves()
    assert final_available == {"E003"}
    assert "E001" not in final_available
    assert "E002" not in final_available


# Story ID: SCHEDULING-STORY-002
# Scenario ID: SCHEDULING-STORY-002-S1
# Story ID: SCHEDULING-BE-002.1
# Scenario ID: SCHEDULING-BE-002.1-S1


def test_scheduling_be_002_1_s1_given_no_available_elves_when_hold_then_present_held():
    # GIVEN: All elves are busy (available_elves is empty)
    from src.scheduling import available_elves, busy_elves, held_presents

    available_elves.clear()
    busy_elves.clear()
    held_presents.clear()

    available_elves.add("E001")
    busy_elves["E001"] = "P000"

    # AND: Present "P001" has status "available"
    from src.present_management import presents, receive_present

    presents.clear()
    receive_present(present_id="P001", family_id="F001")
    assert presents["P001"]["status"] == "available"

    # WHEN: Delivery Scheduling calls hold_present(present_id="P001")
    from src.scheduling import hold_present

    hold_present(present_id="P001")

    # THEN: Present "P001" is added to the held_presents list
    assert "P001" in held_presents

    # AND: Present "P001" status remains "available"
    assert presents["P001"]["status"] == "available"


# Regression: #14 - hold_present() must not hold the same present twice
# Story ID: SCHEDULING-BE-002.1
# Scenario ID: SCHEDULING-BE-002.1-S1
def test_scheduling_be_002_1_s1_hold_present_does_not_duplicate():
    # GIVEN: All elves are busy (available_elves is empty)
    from src.scheduling import available_elves, busy_elves, held_presents

    available_elves.clear()
    busy_elves.clear()
    held_presents.clear()

    busy_elves["E001"] = "P000"

    # AND: Present "P001" has status "available"
    from src.present_management import presents, receive_present

    presents.clear()
    receive_present(present_id="P001", family_id="F001")
    assert presents["P001"]["status"] == "available"

    # WHEN: hold_present(present_id="P001") is called twice
    from src.scheduling import hold_present

    hold_present(present_id="P001")
    hold_present(present_id="P001")

    # THEN: Present "P001" is held exactly once
    assert held_presents == ["P001"]

    # AND: Present "P001" status remains "available"
    assert presents["P001"]["status"] == "available"


# Story ID: SCHEDULING-STORY-002
# Scenario ID: SCHEDULING-STORY-002-S2
# Story ID: SCHEDULING-BE-002.1
# Scenario ID: SCHEDULING-BE-002.1-S2


def test_scheduling_be_002_1_s2_multiple_presents_held_in_arrival_order():
    # GIVEN: All elves are busy
    from src.scheduling import available_elves, busy_elves, held_presents

    available_elves.clear()
    busy_elves.clear()
    held_presents.clear()

    available_elves.add("E001")
    busy_elves["E001"] = "P000"

    # AND: Present "P001" is held
    from src.present_management import presents, receive_present

    presents.clear()
    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F002")

    from src.scheduling import hold_present

    hold_present(present_id="P001")
    hold_present(present_id="P002")

    # WHEN: Delivery Scheduling queries held_presents
    # THEN: held_presents contains both presents in arrival order
    # "P001" is first, "P002" is second
    assert len(held_presents) == 2
    assert held_presents[0] == "P001"
    assert held_presents[1] == "P002"


# Story ID: SCHEDULING-STORY-002
# Scenario ID: SCHEDULING-STORY-002-S3
# Story ID: SCHEDULING-BE-002.1
# Scenario ID: SCHEDULING-BE-002.1-S3
def test_scheduling_be_002_1_s3_cancelled_family_presents_not_held():
    # GIVEN: Family "F001" is in cancelled_families set
    from src.present_management import cancelled_families

    cancelled_families.clear()
    cancelled_families.add("F001")

    # AND: Present "P001" for family "F001" is available
    from src.present_management import presents, receive_present

    presents.clear()
    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F002")

    # AND: All elves are busy
    from src.scheduling import available_elves, busy_elves, held_presents

    available_elves.clear()
    busy_elves.clear()
    held_presents.clear()
    available_elves.add("E001")
    busy_elves["E001"] = "P000"

    # WHEN: Delivery Scheduling determines which presents to hold
    from src.scheduling import hold_present

    # Present for F001 should not be held (cancelled)
    # Present for F002 should be held
    hold_present(present_id="P001")  # Cancelled family - should NOT add
    hold_present(present_id="P002")  # Active family - should add

    # THEN: Present "P001" for cancelled family F001 is NOT held
    assert "P001" not in held_presents

    # AND: Present "P002" for active family F002 is held
    assert "P002" in held_presents


# Story ID: SCHEDULING-BE-002.1
# Scenario ID: SCHEDULING-BE-002.1-S4
def test_scheduling_be_002_1_s4_concurrent_hold_and_arrival():
    # GIVEN: The held_presents list is initialized
    from src.scheduling import available_elves, busy_elves, held_presents

    held_presents.clear()
    available_elves.clear()
    busy_elves.clear()

    # All elves are busy (required for hold_present to work)
    available_elves.add("E001")
    busy_elves["E001"] = "P000"

    # Track exceptions
    exceptions = []

    # Worker function: hold present
    def hold_worker():
        try:
            from src.present_management import receive_present
            from src.scheduling import hold_present

            receive_present(present_id="P001", family_id="F001")
            hold_present(present_id="P001")
        except Exception as e:
            exceptions.append(e)

    # Worker function: receive present for another family
    def arrival_worker():
        try:
            from src.present_management import receive_present

            receive_present(present_id="P002", family_id="F002")
        except Exception as e:
            exceptions.append(e)

    # WHEN: Holding and present arrival run concurrently
    thread_a = threading.Thread(target=hold_worker, name="Hold-P001")
    thread_b = threading.Thread(target=arrival_worker, name="Arrive-P002")

    thread_a.start()
    thread_b.start()

    # THEN: Both threads complete without exceptions
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)
    assert not thread_a.is_alive(), "Hold-P001 did not complete"
    assert not thread_b.is_alive(), "Arrive-P002 did not complete"
    assert len(exceptions) == 0, f"Exceptions raised: {exceptions}"

    # AND: Both presents are added to their respective data structures
    from src.present_management import presents

    assert "P001" in presents
    assert "P002" in presents

    # AND: P001 is in held_presents
    assert "P001" in held_presents


# Story ID: SCHEDULING-INFRA-002.1
# Scenario ID: SCHEDULING-INFRA-002.1-S1


def test_scheduling_infra_002_1_s1_concurrent_hold_and_arrival_verification():
    # GIVEN: The held_presents list is initialized
    from src.scheduling import available_elves, busy_elves, held_presents

    available_elves.clear()
    busy_elves.clear()
    held_presents.clear()

    # Add one busy elf (required for hold_present to work)
    available_elves.add("E001")
    busy_elves["E001"] = "P000"

    # Track exceptions and verify state
    exceptions = []

    # Worker function: hold presents
    def hold_worker():
        try:
            from src.present_management import receive_present
            from src.scheduling import hold_present

            receive_present(present_id="P001", family_id="F001")
            hold_present(present_id="P001")
        except Exception as e:
            exceptions.append(e)

    # Worker function: receive presents for another family
    def arrival_worker():
        try:
            from src.present_management import receive_present

            receive_present(present_id="P002", family_id="F002")
        except Exception as e:
            exceptions.append(e)

    # WHEN: Holding and present arrival run concurrently
    thread_a = threading.Thread(target=hold_worker, name="Hold-P001")
    thread_b = threading.Thread(target=arrival_worker, name="Arrive-P002")

    thread_a.start()
    thread_b.start()

    # THEN: Both threads complete without exceptions
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)
    assert not thread_a.is_alive(), "Hold-P001 did not complete"
    assert not thread_b.is_alive(), "Arrive-P002 did not complete"
    assert len(exceptions) == 0, f"Exceptions raised: {exceptions}"

    # AND: P001 is in held_presents, P002 is in presents
    assert "P001" in held_presents
    assert "P002" in presents


# Story ID: SCHEDULING-STORY-003
# Scenario ID: SCHEDULING-STORY-003-S1
# Story ID: SCHEDULING-BE-003.1
# Scenario ID: SCHEDULING-BE-003.1-S1


def test_scheduling_be_003_1_s1_assign_first_held_present_to_available_elf():
    # GIVEN: Present "P001" is in the held_presents list
    from src.scheduling import held_presents

    held_presents.clear()
    held_presents.append("P001")

    # AND: Elf "E001" is in the available_elves set
    from src.scheduling import available_elves, busy_elves

    available_elves.clear()
    busy_elves.clear()
    available_elves.add("E001")

    # AND: Present "P001" has status "available"
    from src.present_management import presents, receive_present

    presents.clear()
    receive_present(present_id="P001", family_id="F001")
    assert presents["P001"]["status"] == "available"

    # WHEN: Delivery Scheduling calls assign_held_presents()
    from src.scheduling import assign_held_presents

    assign_held_presents()

    # THEN: Present "P001" is assigned to elf "E001"
    # Note: The elf should be in busy_elves with P001 as the present
    assert "E001" in busy_elves, "E001 should be in busy_elves"
    assert busy_elves["E001"] == "P001", "E001 should be assigned P001"

    # AND: Present "P001" is removed from held_presents
    assert "P001" not in held_presents

    # AND: Present "P001" status changes to "assigned"
    assert presents["P001"]["status"] == "assigned"


# Story ID: SCHEDULING-STORY-003
# Scenario ID: SCHEDULING-STORY-003-S2
# Story ID: SCHEDULING-BE-003.1
# Scenario ID: SCHEDULING-BE-003.1-S2


def test_scheduling_be_003_1_s2_cancelled_family_presents_not_released():
    # GIVEN: Present "P001" for family "F001" is in held_presents
    from src.scheduling import held_presents

    held_presents.clear()
    held_presents.append("P001")

    # AND: Family "F001" is in cancelled_families set
    from src.present_management import cancelled_families

    cancelled_families.add("F001")

    # AND: Present "P002" for family "F002" is in held_presents
    from src.present_management import presents, receive_present

    presents.clear()
    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F002")

    held_presents.clear()
    held_presents.append("P001")
    held_presents.append("P002")

    # AND: Present "P002" has status "available"
    assert presents["P002"]["status"] == "available"

    # AND: Elf "E001" is available
    from src.scheduling import available_elves, busy_elves

    available_elves.clear()
    busy_elves.clear()
    available_elves.add("E001")

    # WHEN: Delivery Scheduling calls assign_held_presents()
    from src.scheduling import assign_held_presents

    assign_held_presents()

    # THEN: Present "P001" for cancelled family F001 is NOT assigned
    assert "P001" not in busy_elves.values()

    # AND: Present "P002" for active family F002 is assigned to E001
    assert busy_elves["E001"] == "P002"

    # AND: P002 is removed from held_presents
    assert "P002" not in held_presents

    # AND: P001 remains in held_presents (not released)
    assert "P001" in held_presents


# Story ID: SCHEDULING-STORY-003
# Scenario ID: SCHEDULING-STORY-003-S3
# Story ID: SCHEDULING-BE-003.1
# Scenario ID: SCHEDULING-BE-003.1-S3
def test_scheduling_be_003_1_s3_sequential_release_as_elves_become_available():
    # GIVEN: Present "P001" and "P002" are in held_presents
    from src.scheduling import held_presents

    held_presents.clear()
    held_presents.append("P001")
    held_presents.append("P002")

    # AND: Both presents have status "available"
    from src.present_management import presents, receive_present

    presents.clear()
    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F002")
    assert presents["P001"]["status"] == "available"
    assert presents["P002"]["status"] == "available"

    # AND: Elf "E001" is available
    from src.scheduling import available_elves, busy_elves

    available_elves.clear()
    busy_elves.clear()
    available_elves.add("E001")

    # WHEN: Delivery Scheduling calls assign_held_presents() for E001
    from src.scheduling import assign_held_presents

    assign_held_presents()

    # THEN: Present "P001" is assigned to elf "E001"
    # Note: get the elf that was assigned
    assigned_to_p001 = None
    for eid, pid in busy_elves.items():
        if pid == "P001":
            assigned_to_p001 = eid
            break
    assert assigned_to_p001 is not None, "P001 was not assigned"
    assert busy_elves[assigned_to_p001] == "P001"
    assert "P001" not in held_presents
    assert presents["P001"]["status"] == "assigned"

    # AND: Elf "E002" becomes available
    available_elves.add("E002")

    # WHEN: Delivery Scheduling calls assign_held_presents() for E002
    assign_held_presents()

    # THEN: Present "P002" is assigned to elf "E002"
    assigned_to_p002 = None
    for eid, pid in busy_elves.items():
        if pid == "P002":
            assigned_to_p002 = eid
            break
    assert assigned_to_p002 is not None, "P002 was not assigned"
    assert busy_elves[assigned_to_p002] == "P002"
    assert "P002" not in held_presents
    assert presents["P002"]["status"] == "assigned"


# Story ID: SCHEDULING-BE-003.1
# Scenario ID: SCHEDULING-BE-003.1-S4


def test_scheduling_be_003_1_s4_concurrent_release_and_operations():
    # GIVEN: The held_presents list and elf state are initialized
    from src.scheduling import available_elves, busy_elves, held_presents

    held_presents.clear()
    available_elves.clear()
    busy_elves.clear()

    # Add some held presents
    from src.present_management import presents, receive_present

    presents.clear()
    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F002")

    held_presents.append("P001")
    held_presents.append("P002")
    available_elves.add("E001")
    available_elves.add("E002")

    # Track exceptions
    exceptions = []

    # Worker function: assign held presents
    def assign_held_worker():
        try:
            from src.scheduling import assign_held_presents

            assign_held_presents()
        except Exception as e:
            exceptions.append(e)

    # Worker function: receive and hold new present
    def hold_worker():
        try:
            from src.present_management import receive_present
            from src.scheduling import hold_present

            receive_present(present_id="P003", family_id="F003")
            hold_present(present_id="P003")
        except Exception as e:
            exceptions.append(e)

    # WHEN: Release and holding operations run concurrently
    thread_a = threading.Thread(target=assign_held_worker, name="Assign-Held")
    thread_b = threading.Thread(target=hold_worker, name="Hold-P003")

    thread_a.start()
    thread_b.start()

    # THEN: Both threads complete without exceptions
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)
    assert not thread_a.is_alive(), "Assign-Held did not complete"
    assert not thread_b.is_alive(), "Hold-P003 did not complete"
    assert len(exceptions) == 0, f"Exceptions raised: {exceptions}"

    # AND: P003 is in held_presents
    assert "P003" in held_presents


# Story ID: SCHEDULING-INFRA-003.1
# Scenario ID: SCHEDULING-INFRA-003.1-S1


def test_scheduling_infra_003_1_s1_concurrent_release_and_operations_verification():
    # GIVEN: The held_presents list and elf state are initialized
    from src.scheduling import available_elves, busy_elves, held_presents

    held_presents.clear()
    available_elves.clear()
    busy_elves.clear()

    # Add some held presents
    from src.present_management import presents, receive_present

    presents.clear()
    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F002")

    held_presents.append("P001")
    held_presents.append("P002")
    available_elves.add("E001")
    available_elves.add("E002")

    # Track exceptions
    exceptions = []

    # Worker function: assign held presents
    def assign_held_worker():
        try:
            from src.scheduling import assign_held_presents

            assign_held_presents()
        except Exception as e:
            exceptions.append(e)

    # Worker function: receive and hold new present
    def hold_worker():
        try:
            from src.present_management import receive_present
            from src.scheduling import hold_present

            receive_present(present_id="P003", family_id="F003")
            hold_present(present_id="P003")
        except Exception as e:
            exceptions.append(e)

    # WHEN: Release and holding operations run concurrently
    thread_a = threading.Thread(target=assign_held_worker, name="Assign-Held")
    thread_b = threading.Thread(target=hold_worker, name="Hold-P003")

    thread_a.start()
    thread_b.start()

    # THEN: Both threads complete without exceptions
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)
    assert not thread_a.is_alive(), "Assign-Held did not complete"
    assert not thread_b.is_alive(), "Hold-P003 did not complete"
    assert len(exceptions) == 0, f"Exceptions raised: {exceptions}"

    # AND: P003 is in held_presents
    assert "P003" in held_presents


# Cleanup module-level state after each test


@pytest.fixture(autouse=True)
def cleanup_state():
    """Clean up module-level state before each test."""
    from src.present_management import cancelled_families, family_groups, presents
    from src.scheduling import available_elves, busy_elves, held_presents

    available_elves.clear()
    busy_elves.clear()
    held_presents.clear()
    presents.clear()
    family_groups.clear()
    cancelled_families.clear()


# Story ID: SCHEDULING-STORY-003
# Scenario ID: SCHEDULING-STORY-003-S1
# Verify end-to-end: elf_assignment_completed() triggers held present assignment
def test_scheduling_story_003_s1_e2e_elf_completion_triggers_held_assignment():
    # GIVEN: Present "P001" is held, elf "E001" is busy with another present
    from src.present_management import presents, receive_present
    from src.scheduling import available_elves, busy_elves, held_presents

    held_presents.clear()
    available_elves.clear()
    busy_elves.clear()
    presents.clear()

    receive_present(present_id="P001", family_id="F001")

    # AND: All elves are busy - none is simultaneously available and busy.
    # E001 is the busy elf that will complete; E002 remains busy throughout.
    busy_elves["E001"] = "P002"
    busy_elves["E002"] = "P000"
    assert available_elves == set()

    # Hold present while no elves are available
    from src.scheduling import hold_present

    hold_present(present_id="P001")
    assert "P001" in held_presents
    assert available_elves == set()

    # WHEN: E001 completes and triggers held present assignment
    from src.scheduling import elf_assignment_completed

    elf_assignment_completed(elf_id="E001")

    # THEN: E001 is freed (removed from busy_elves) and then assigned held present
    assert "E001" in busy_elves  # Now assigned to P001
    assert busy_elves["E001"] == "P001"
    assert "P001" not in held_presents  # P001 is no longer held
    assert "P001" in presents
    assert presents["P001"]["status"] == "assigned"
