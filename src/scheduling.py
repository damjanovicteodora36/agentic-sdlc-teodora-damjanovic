"""Delivery Scheduling component."""

import threading

from src.present_management import cancelled_families, presents

available_elves = set()
busy_elves = {}
held_presents = []
_lock = threading.RLock()


def assign_present_to_elf(present_id: str, elf_id: str):
    """Assign a present to an elf atomically.

    Returns the assignment dict if successful, None if the elf is unavailable.
    """
    with _lock:
        # Check if elf is available
        if elf_id not in available_elves:
            return None

        # Remove elf from available and add to busy
        available_elves.discard(elf_id)
        busy_elves[elf_id] = present_id

        # Update present status to assigned
        if present_id in presents:
            presents[present_id]["status"] = "assigned"

        # Return assignment record
        return {"elf_id": elf_id, "present_id": present_id}


def get_available_elves() -> set:
    """Return a set of available elf IDs.

    Returns a defensive copy (snapshot) of available elves, not the internal
    mutable set. Thread-safe: uses locking to ensure consistent read.

    Used by Mrs Claus to query which elves are free for assignment.
    """
    with _lock:
        return set(available_elves)


def hold_present(present_id: str) -> None:
    """Hold a present when no elves are available.

    Adds the present to held_presents list only if:
    - The present exists
    - The family is not cancelled
    - The present is not already in held_presents

    Uses thread-safe locking to ensure atomic state changes.
    Note: Does not modify present status - remains "available".
    """
    with _lock:
        # Get the family_id for this present
        if present_id not in presents:
            return

        # Don't hold if already in held_presents (prevent duplicates)
        if present_id in held_presents:
            return

        family_id = presents[present_id]["family_id"]

        # Only hold if family is not cancelled
        if family_id not in cancelled_families:
            held_presents.append(present_id)


def assign_held_presents() -> None:
    """Assign held presents to available elves.

    Processes held_presents in arrival order, skipping cancelled families.
    Each available elf receives one held present until no elves or holds remain.
    Uses thread-safe locking for atomic state transitions.

    Skips held presents that no longer exist in the presents dictionary.
    """
    with _lock:
        # Process held presents until no elves or no holds remain
        while available_elves and held_presents:
            # Get first available elf
            elf_id = next(iter(available_elves))

            # Find first held present from a non-cancelled family
            present_id = None
            for pid in held_presents:
                # Skip if present no longer exists
                if pid not in presents:
                    continue
                family_id = presents[pid]["family_id"]
                if family_id not in cancelled_families:
                    present_id = pid
                    break

            # If no valid held present found, stop
            if present_id is None:
                break

            # Remove from held_presents
            held_presents.remove(present_id)

            # Assign present to elf
            available_elves.discard(elf_id)
            busy_elves[elf_id] = present_id

            # Update present status
            if present_id in presents:
                presents[present_id]["status"] = "assigned"


def elf_assignment_completed(elf_id: str) -> None:
    """Process elf completion of assignment.

    Removes elf from busy_elves and adds back to available_elves.
    Triggers assignment of held presents to newly available elves.
    Uses thread-safe locking for state transitions.
    """
    with _lock:
        # Remove elf from busy_elves
        if elf_id in busy_elves:
            del busy_elves[elf_id]

        # Add elf back to available_elves
        available_elves.add(elf_id)

        # Assign held presents to newly available elves
        assign_held_presents()
