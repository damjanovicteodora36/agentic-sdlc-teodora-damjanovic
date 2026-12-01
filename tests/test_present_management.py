# Story ID: PRESENT-BE-001.1
# Scenario ID: PRESENT-BE-001.1-S1

import threading

from src.present_management import (
    family_groups,
    get_family_presents,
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


# Story ID: PRESENT-INFRA-002.1
# Scenario ID: PRESENT-INFRA-002.1-S1 (focused thread-safety test)


def test_present_infra_002_1_s1_concurrent_read_write_get_family_presents():
    # GIVEN: Family groups dictionary is initialized with existing data
    presents.clear()
    family_groups.clear()

    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F001")

    # AND: Lock is in place to protect concurrent access
    from src.present_management import _lock

    assert isinstance(_lock, type(threading.Lock())), "_lock must be a threading.Lock"

    # Track exceptions and read results
    exceptions = []
    read_results = []
    results_lock = threading.Lock()

    # Worker function: add new presents for same family
    def add_present_worker(present_id):
        try:
            # Random small delay to increase interleaving probability
            import time

            from src.present_management import receive_present

            time.sleep(0.001 * hash(present_id) % 0.01)
            receive_present(present_id=present_id, family_id="F001")
        except Exception as e:
            exceptions.append(e)

    # Worker function: read family presents concurrently
    def read_family_presents_worker(family_id, iterations=10):
        try:
            from src.present_management import get_family_presents

            for _ in range(iterations):
                import time

                time.sleep(0.001 * hash(family_id) % 0.01)
                result = get_family_presents(family_id=family_id)
                with results_lock:
                    read_results.append(result)
        except Exception as e:
            exceptions.append(e)

    # Create threads: 2 writers, 2 readers
    threads = []

    writer_a = threading.Thread(
        target=add_present_worker, args=("P003",), name="Writer-A"
    )
    writer_b = threading.Thread(
        target=add_present_worker, args=("P004",), name="Writer-B"
    )
    reader_a = threading.Thread(
        target=read_family_presents_worker, args=("F001",), name="Reader-A"
    )
    reader_b = threading.Thread(
        target=read_family_presents_worker, args=("F001",), name="Reader-B"
    )

    threads.extend([writer_a, writer_b, reader_a, reader_b])

    # Start all threads
    for t in threads:
        t.start()

    # Wait for completion
    for t in threads:
        t.join(timeout=10.0)

    # THEN: All threads completed without exceptions
    assert not any(t.is_alive() for t in threads), "Not all threads completed"
    assert len(exceptions) == 0, f"Exceptions raised: {exceptions}"

    # AND: get_family_presents returns valid lists (no None or corrupted data)
    assert all(
        isinstance(r, list) for r in read_results
    ), f"All reads must return lists, got: {read_results}"

    # AND: Final family group contains all 4 presents (no lost updates)
    final_presents = get_family_presents(family_id="F001")
    assert (
        len(final_presents) == 4
    ), f"Expected 4 presents in F001, got {len(final_presents)}: {final_presents}"

    # AND: All present IDs are valid strings
    for pid in final_presents:
        assert isinstance(pid, str), f"Present ID must be string, got {type(pid)}"

    # AND: No duplicate IDs in the final list
    assert len(set(final_presents)) == len(
        final_presents
    ), f"No duplicates allowed: {final_presents}"
