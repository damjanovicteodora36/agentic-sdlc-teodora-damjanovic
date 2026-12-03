import json
import logging
import subprocess
import sys
import threading
from pathlib import Path

from src.present_management import (
    family_groups,
    get_family_presents,
    presents,
    receive_present,
)


# Story ID: PRESENT-STORY-001
# Scenario ID: PRESENT-STORY-001-S1
# Story ID: PRESENT-BE-001.1
# Scenario ID: PRESENT-BE-001.1-S1
def test_present_be_001_1_s1_and_story_001_s1_receive_present_stores_new_present():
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


# Story ID: PRESENT-INFRA-001.3
# Scenario ID: PRESENT-INFRA-001.3-S1
def test_present_infra_001_3_s1_present_reception_writes_structured_info_log(caplog):
    # GIVEN: An empty present inventory and INFO-level log capture
    presents.clear()
    family_groups.clear()
    caplog.set_level(logging.INFO, logger="src.present_management")

    # WHEN: A present is successfully received
    receive_present(present_id="P001", family_id="F001")

    # THEN: One INFO log entry records the structured reception event
    records = [r for r in caplog.records if r.name == "src.present_management"]
    assert len(records) == 1
    assert records[0].levelno == logging.INFO
    assert json.loads(records[0].getMessage()) == {
        "event": "present_received",
        "present_id": "P001",
        "family_id": "F001",
    }


# Story ID: PRESENT-INFRA-001.1
# Scenario ID: PRESENT-INFRA-001.1-S1
def test_present_infra_001_1_s1_initializes_empty_state_structures():
    # GIVEN: A fresh Python process imports the application
    repo_root = Path(__file__).resolve().parents[1]
    code = (
        "from src.present_management import "
        "presents, family_groups, cancelled_families; "
        "assert presents == {}; "
        "assert family_groups == {}; "
        "assert cancelled_families == set()"
    )

    # WHEN: The Present Management component is initialized
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=repo_root,
        capture_output=True,
        text=True,
        timeout=30,
    )

    # THEN: All in-memory structures are created empty and ready for reception
    assert result.returncode == 0, result.stderr


# Story ID: PRESENT-STORY-001
# Scenario ID: PRESENT-STORY-001-S2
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

    # AND: Both presents remain "available"
    assert presents["P001"]["status"] == "available"
    assert presents["P002"]["status"] == "available"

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


# Story ID: PRESENT-STORY-001
# Scenario ID: PRESENT-STORY-001-S3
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

    # WHEN: Both toy machines concurrently call receive_present
    thread_a.start()
    thread_b.start()

    # THEN: Both threads complete successfully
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
def test_present_story_002_s3_concurrent_same_family_grouping():
    # GIVEN: The family_groups dictionary is initialized and empty
    presents.clear()
    family_groups.clear()

    # AND: Two toy machines are ready to add presents for the same family
    exceptions = []
    barrier = threading.Barrier(2)

    def toy_machine_worker(present_id):
        try:
            barrier.wait(timeout=5.0)
            receive_present(present_id=present_id, family_id="F001")
        except Exception as exc:
            exceptions.append(exc)

    threads = [
        threading.Thread(target=toy_machine_worker, args=(present_id,))
        for present_id in ("P001", "P002")
    ]

    # WHEN: Toy Machine A and Toy Machine B add presents for F001 concurrently
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=5.0)

    # THEN: Both presents are stored and grouped under F001 without corruption
    assert not any(thread.is_alive() for thread in threads)
    assert exceptions == []
    assert set(presents) == {"P001", "P002"}
    assert len(family_groups["F001"]) == 2
    assert sorted(family_groups["F001"]) == ["P001", "P002"]


# Story ID: PRESENT-INFRA-001.2
# Scenario ID: PRESENT-INFRA-001.2-S1
# Story ID: PRESENT-INFRA-002.1
# Scenario ID: PRESENT-INFRA-002.1-S1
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

    # WHEN: Writers add presents while readers query the family group
    for t in threads:
        t.start()

    # THEN: All threads complete without exceptions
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


# Story ID: PRESENT-STORY-003
# Scenario ID: PRESENT-STORY-003-S1
# Story ID: PRESENT-BE-003.1
# Scenario ID: PRESENT-BE-003.1-S1


def test_present_be_003_1_s1_given_family_with_presents_when_cancel_then_all():
    # GIVEN: The system has received presents for family F001
    from src.present_management import (
        cancelled_families,
        family_groups,
        presents,
        receive_present,
    )

    presents.clear()
    family_groups.clear()
    cancelled_families.clear()

    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F001")

    # AND: Both presents have status "available"
    assert presents["P001"]["status"] == "available"
    assert presents["P002"]["status"] == "available"

    # AND: cancelled_families is empty
    assert len(cancelled_families) == 0

    # WHEN: cancel_family_presents(family_id="F001") is called
    from src.present_management import cancel_family_presents

    cancel_family_presents(family_id="F001")

    # THEN: Family "F001" is added to cancelled_families
    assert "F001" in cancelled_families

    # AND: Present "P001" status changes to "cancelled"
    assert presents["P001"]["status"] == "cancelled"

    # AND: Present "P002" status changes to "cancelled"
    assert presents["P002"]["status"] == "cancelled"

    # AND: Present "P001" is removed from family_groups["F001"]
    assert "P001" not in family_groups["F001"]

    # AND: Present "P002" is removed from family_groups["F001"]
    assert "P002" not in family_groups["F001"]

    # AND: get_available_presents() returns an empty dictionary
    from src.present_management import get_available_presents

    available = get_available_presents()
    assert len(available) == 0


# Story ID: PRESENT-STORY-003
# Scenario ID: PRESENT-STORY-003-S2
# Story ID: PRESENT-BE-003.1
# Scenario ID: PRESENT-BE-003.1-S2


def test_present_be_003_1_s2_given_no_presents_when_cancel_then_only_family_cancelled():
    # GIVEN: cancelled_families is empty
    from src.present_management import cancelled_families, presents

    presents.clear()
    cancelled_families.clear()

    # AND: No presents exist for family F999
    assert "F999" not in presents

    # WHEN: cancel_family_presents(family_id="F999") is called
    from src.present_management import cancel_family_presents

    cancel_family_presents(family_id="F999")

    # THEN: Family "F999" is added to cancelled_families
    assert "F999" in cancelled_families

    # AND: No presents are modified
    assert len(presents) == 0


# Story ID: PRESENT-STORY-003
# Scenario ID: PRESENT-STORY-003-S3
def test_present_story_003_s3_interleaved_family_arrivals_cancel_only_target():
    # GIVEN: Interleaved arrivals for F001 and F002 are received
    from src.present_management import (
        cancelled_families,
        get_available_presents,
        presents,
        receive_present,
    )

    presents.clear()
    cancelled_families.clear()
    for present_id, family_id in (
        ("P001", "F001"),
        ("P002", "F002"),
        ("P003", "F001"),
        ("P004", "F002"),
    ):
        receive_present(present_id=present_id, family_id=family_id)

    # AND: All presents have status "available"
    assert all(present["status"] == "available" for present in presents.values())

    # WHEN: cancel_family_presents(family_id="F001") is called
    from src.present_management import cancel_family_presents

    cancel_family_presents(family_id="F001")

    # THEN: Family F001 is cancelled and only its presents are marked
    assert "F001" in cancelled_families
    assert presents["P001"]["status"] == "cancelled"
    assert presents["P003"]["status"] == "cancelled"

    # AND: Family F002 presents remain "available"
    assert presents["P002"]["status"] == "available"
    assert presents["P004"]["status"] == "available"

    # AND: get_available_presents() returns only the F002 presents
    assert set(get_available_presents()) == {"P002", "P004"}


# Story ID: PRESENT-BE-003.1
# Scenario ID: PRESENT-BE-003.1-S3


def test_present_be_003_1_s3_cancelled_excluded_from_available_presents():
    # GIVEN: Present "P001" for family F001 has status "cancelled"
    from src.present_management import (
        cancelled_families,
        family_groups,
        presents,
        receive_present,
    )

    presents.clear()
    family_groups.clear()
    cancelled_families.clear()

    receive_present(present_id="P001", family_id="F001")
    receive_present(present_id="P002", family_id="F002")

    # AND: Family F001 is cancelled
    cancelled_families.add("F001")
    presents["P001"]["status"] = "cancelled"

    # AND: Family F002 is NOT cancelled, P002 is available
    assert presents["P002"]["status"] == "available"

    # WHEN: get_available_presents() is called
    from src.present_management import get_available_presents

    available = get_available_presents()

    # THEN: Only present "P002" is returned (status "available")
    assert "P002" in available
    assert available["P002"]["status"] == "available"

    # AND: Present "P001" is excluded from the result
    assert "P001" not in available


# Story ID: PRESENT-BE-003.1
# Scenario ID: PRESENT-BE-003.1-S4


def test_present_be_003_1_s4_concurrent_cancel_and_arrival():
    # GIVEN: cancelled_families and presents dictionary are initialized
    from src.present_management import (
        cancelled_families,
        family_groups,
        presents,
    )

    presents.clear()
    family_groups.clear()
    cancelled_families.clear()

    # Track exceptions
    exceptions = []

    # Worker function: cancel family presents
    def cancel_worker():
        try:
            from src.present_management import cancel_family_presents, receive_present

            receive_present(present_id="P001", family_id="F001")
            receive_present(present_id="P002", family_id="F001")
            cancel_family_presents(family_id="F001")
        except Exception as e:
            exceptions.append(e)

    # Worker function: receive present for another family
    def arrival_worker():
        try:
            from src.present_management import receive_present

            receive_present(present_id="P003", family_id="F002")
        except Exception as e:
            exceptions.append(e)

    # WHEN: Cancellation and present arrival run concurrently
    thread_a = threading.Thread(target=cancel_worker, name="Thread-A")
    thread_b = threading.Thread(target=arrival_worker, name="Thread-B")

    thread_a.start()
    thread_b.start()

    # THEN: Both threads complete without exceptions
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)

    # THEN: Both threads completed without exceptions
    assert not thread_a.is_alive(), "Thread-A did not complete"
    assert not thread_b.is_alive(), "Thread-B did not complete"
    assert len(exceptions) == 0, f"Exceptions raised: {exceptions}"

    # AND: Family F001 is in cancelled_families
    from src.present_management import cancelled_families

    assert "F001" in cancelled_families

    # AND: Present P003 is added without conflict
    assert "P003" in presents
    assert presents["P003"]["family_id"] == "F002"


# Story ID: PRESENT-INFRA-003.1
# Scenario ID: PRESENT-INFRA-003.1-S1


def test_present_infra_003_1_s1_concurrent_cancel_and_arrival_with_verification():
    # GIVEN: cancelled_families and presents dictionary are initialized
    from src.present_management import (
        cancelled_families,
        family_groups,
        get_available_presents,
        presents,
        receive_present,
    )

    presents.clear()
    family_groups.clear()
    cancelled_families.clear()

    # Track exceptions and verify state
    exceptions = []

    # Worker function: cancel family presents
    def cancel_worker():
        try:
            import time

            time.sleep(0.001)
            from src.present_management import cancel_family_presents

            cancel_family_presents(family_id="F001")
        except Exception as e:
            exceptions.append(e)

    # Worker function: receive presents for another family
    def arrival_worker():
        try:
            import time

            time.sleep(0.001)
            receive_present(present_id="P002", family_id="F002")
            receive_present(present_id="P003", family_id="F002")
        except Exception as e:
            exceptions.append(e)

    # WHEN: Cancellation and present arrival run concurrently
    thread_a = threading.Thread(target=cancel_worker, name="Cancel-F001")
    thread_b = threading.Thread(target=arrival_worker, name="Arrive-F002")

    thread_a.start()
    thread_b.start()

    # THEN: Both threads complete without exceptions
    thread_a.join(timeout=5.0)
    thread_b.join(timeout=5.0)

    assert not thread_a.is_alive(), "Cancel-F001 did not complete"
    assert not thread_b.is_alive(), "Arrive-F002 did not complete"
    assert len(exceptions) == 0, f"Exceptions raised: {exceptions}"

    # AND: Family F001 is in cancelled_families
    assert "F001" in cancelled_families

    # AND: Family F002 has presents without conflict
    assert "F002" in family_groups
    assert len(family_groups["F002"]) == 2

    # AND: get_available_presents() returns only F002 presents (F001 is cancelled)
    available = get_available_presents()
    assert "P002" in available
    assert "P003" in available
    assert len(available) == 2
