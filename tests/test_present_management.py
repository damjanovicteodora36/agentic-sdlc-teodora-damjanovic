# Story ID: PRESENT-BE-001.1
# Scenario ID: PRESENT-BE-001.1-S1

import threading

from src.present_management import (
    family_groups,
    presents,
    receive_present,
)


def test_receive_present_stores_new_present():
    # GIVEN: An empty present inventory
    presents.clear()
    family_groups.clear()

    # WHEN: A new present is received
    receive_present(present_id="P001", family_id="F001")

    # THEN: The present is stored with the correct fields
    assert presents["P001"] == {
        "present_id": "P001",
        "family_id": "F001",
        "status": "available",
    }

    # AND: The present belongs to the correct family group
    assert family_groups["F001"] == ["P001"]


# Story ID: PRESENT-STORY-002
# Scenario ID: PRESENT-STORY-002-S1
# Story ID: PRESENT-BE-002.1
# Scenario ID: PRESENT-BE-002.1-S1


def test_present_be_002_1_s1_given_existing_family_when_get_then_return_list():
    # GIVEN: The system has received presents for family F001
    presents.clear()
    family_groups.clear()

    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F001")

    # AND: The family_groups dictionary contains {"F001": ["P001", "P002"]}
    assert family_groups["F001"] == ["P001", "P002"]

    # WHEN: get_family_presents(family_id="F001") is called
    from src.present_management import get_family_presents

    result = get_family_presents(family_id="F001")

    # THEN: The function returns ["P001", "P002"]
    assert result == ["P001", "P002"]


# Story ID: PRESENT-STORY-002
# Scenario ID: PRESENT-STORY-002-S2
# Story ID: PRESENT-BE-002.1
# Scenario ID: PRESENT-BE-002.1-S2


def test_present_be_002_1_s2_given_nonexistent_family_when_get_then_return_empty():
    # GIVEN: The system has received presents for family F001
    presents.clear()
    family_groups.clear()

    receive_present(present_id="P001", family_id="F001")

    # AND: The family_groups dictionary contains {"F001": ["P001"]}
    assert family_groups["F001"] == ["P001"]

    # WHEN: get_family_presents(family_id="F999") is called
    from src.present_management import get_family_presents

    result = get_family_presents(family_id="F999")

    # THEN: The function returns []
    assert result == []


# Story ID: PRESENT-BE-001.2
# Scenario ID: PRESENT-BE-001.2-S1


def test_present_be_001_2_s1_given_concurrent_arrivals_then_both_stored():
    # GIVEN: An empty present inventory
    presents.clear()
    family_groups.clear()

    # Track exceptions raised in worker threads
    exceptions = []

    # Worker function for both threads
    def toy_machine_worker(present_id, family_id):
        try:
            barrier.wait(timeout=5.0)
            receive_present(present_id=present_id, family_id=family_id)
        except Exception as e:
            exceptions.append(e)

    # Use barrier to synchronize both threads before calling receive_present
    barrier = threading.Barrier(2)

    # Create and start threads
    thread_a = threading.Thread(
        target=toy_machine_worker, args=("P001", "F001"), name="ToyMachine-A"
    )
    thread_b = threading.Thread(
        target=toy_machine_worker, args=("P002", "F002"), name="ToyMachine-B"
    )

    thread_a.start()
    thread_b.start()

    # Assert both threads completed successfully
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)

    assert not thread_a.is_alive(), "ToyMachine-A thread did not complete"
    assert not thread_b.is_alive(), "ToyMachine-B thread did not complete"

    # Assert no exceptions occurred in worker threads
    assert len(exceptions) == 0, f"Exceptions raised in worker threads: {exceptions}"

    # THEN: Both presents are added to the inventory without conflict
    assert presents["P001"] == {
        "present_id": "P001",
        "family_id": "F001",
        "status": "available",
    }
    assert presents["P002"] == {
        "present_id": "P002",
        "family_id": "F002",
        "status": "available",
    }

    # AND: No duplicate entries or lost updates occur
    assert len(presents) == 2

    # AND: Each family group contains the correct present
    assert len(family_groups) == 2
    assert "F001" in family_groups
    assert "F002" in family_groups
    assert "P001" in family_groups["F001"]
    assert "P002" in family_groups["F002"]


# Story ID: PRESENT-STORY-002
# Scenario ID: PRESENT-STORY-002-S3
# Story ID: PRESENT-INFRA-002.1
# Scenario ID: PRESENT-INFRA-002.1-S1


def test_present_infra_002_1_s1_given_concurrent_family_then_consistent():
    # GIVEN: The family_groups dictionary is initialized
    presents.clear()
    family_groups.clear()

    # Track exceptions raised in worker threads
    exceptions = []

    # Worker function: both threads add presents for the same family
    def add_present_for_same_family(present_id):
        try:
            barrier.wait(timeout=5.0)
            receive_present(present_id=present_id, family_id="F001")
        except Exception as e:
            exceptions.append(e)

    # Use barrier to synchronize both threads
    barrier = threading.Barrier(2)

    # Create threads that add presents for the same family concurrently
    thread_a = threading.Thread(
        target=add_present_for_same_family, args=("P001",), name="ToyMachine-A"
    )
    thread_b = threading.Thread(
        target=add_present_for_same_family, args=("P002",), name="ToyMachine-B"
    )

    thread_a.start()
    thread_b.start()

    # Assert both threads completed successfully
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)

    assert not thread_a.is_alive(), "ToyMachine-A thread did not complete"
    assert not thread_b.is_alive(), "ToyMachine-B thread did not complete"

    # Assert no exceptions occurred in worker threads
    assert len(exceptions) == 0, f"Exceptions raised in worker threads: {exceptions}"

    # THEN: Family "F001" includes both "P001" and "P002"
    assert len(family_groups["F001"]) == 2
    assert "P001" in family_groups["F001"]
    assert "P002" in family_groups["F001"]

    # AND: No race condition corrupts the family group
    assert len(family_groups) == 1
    assert "F001" in family_groups

    # AND: Both presents are stored with correct family_id
    assert presents["P001"]["family_id"] == "F001"
    assert presents["P002"]["family_id"] == "F001"
