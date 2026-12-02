"""Present Management component."""

import json
import logging
import threading

presents = {}
family_groups = {}
cancelled_families = set()
_lock = threading.Lock()
logger = logging.getLogger(__name__)


def receive_present(present_id: str, family_id: str) -> None:
    """Store a present and associate it with its family.

    Thread-safe: uses locking to protect shared state modifications.
    """
    with _lock:
        presents[present_id] = {
            "present_id": present_id,
            "family_id": family_id,
            "status": "available",
        }

        if family_id not in family_groups:
            family_groups[family_id] = []

        family_groups[family_id].append(present_id)

        logger.info(
            json.dumps(
                {
                    "event": "present_received",
                    "present_id": present_id,
                    "family_id": family_id,
                }
            )
        )


def get_available_presents() -> dict:
    """Return a dictionary of only available presents.

    Excludes presents with status "available" only (not cancelled, assigned, etc.)
    Preserves present IDs as keys and doesn't modify the original inventory.
    """
    return {
        present_id: present_data
        for present_id, present_data in presents.items()
        if present_data["status"] == "available"
    }


def get_family_presents(family_id: str) -> list:
    """Return a list of present IDs for a given family.

    Returns an empty list if the family has no presents.

    Thread-safe: uses locking to ensure consistent read of family_groups.
    """
    with _lock:
        return list(family_groups.get(family_id, []))


def cancel_family_presents(family_id: str) -> None:
    """Cancel all presents for a family.

    Marks all presents for the family as "cancelled", removes them from
    family_groups, and adds the family to cancelled_families.

    Thread-safe: uses locking to ensure atomic state changes.

    Note: Only presents with status "available" are affected. Already-assigned
    presents remain assigned (unresolved design decision per architecture 6.4).
    """
    with _lock:
        cancelled_families.add(family_id)

        # Find all presents for this family and mark them as cancelled
        for present_id, present_data in presents.items():
            if (
                present_data["family_id"] == family_id
                and present_data["status"] == "available"
            ):
                present_data["status"] = "cancelled"
                # Remove from family_groups
                if (
                    family_id in family_groups
                    and present_id in family_groups[family_id]
                ):
                    family_groups[family_id].remove(present_id)
