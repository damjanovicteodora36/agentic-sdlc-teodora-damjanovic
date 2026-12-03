"""Runnable entry point for the Christmas Delivery modular monolith.

Runs a deterministic end-to-end simulation using the existing components:
receive a present, assign it to an available elf, record loading, and notify
completion. No network service, persistence, or additional business rules are
introduced.
"""

import sys

from src import loading, present_management, scheduling

PRESENT_ID = "P001"
FAMILY_ID = "F001"
ELF_ID = "E001"


def _reset_state() -> None:
    """Start the in-memory monolith from a clean state."""
    present_management.presents.clear()
    present_management.family_groups.clear()
    present_management.cancelled_families.clear()
    scheduling.available_elves.clear()
    scheduling.busy_elves.clear()
    scheduling.held_presents.clear()
    loading.loaded_presents.clear()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def run_application() -> int:
    """Run the local end-to-end simulation and return the process exit code."""
    _reset_state()
    scheduling.available_elves.add(ELF_ID)

    print("Christmas Delivery application starting")
    print(f"Available elves: {sorted(scheduling.available_elves)}")

    present_management.receive_present(present_id=PRESENT_ID, family_id=FAMILY_ID)
    print(f"Received present {PRESENT_ID} for family {FAMILY_ID}")

    assignment = scheduling.assign_present_to_elf(present_id=PRESENT_ID, elf_id=ELF_ID)
    _require(
        assignment is not None,
        f"Elf {ELF_ID} was not available for assignment",
    )
    print(f"Assigned present {PRESENT_ID} to elf {ELF_ID}")

    loading.load_present(present_id=PRESENT_ID, elf_id=ELF_ID)
    print(f"Recorded present {PRESENT_ID} loaded by elf {ELF_ID}")

    loading.elf_assignment_completed(elf_id=ELF_ID)
    print(f"Processed completion for elf {ELF_ID}")

    _require(
        present_management.presents[PRESENT_ID]["status"] == "assigned",
        f"Present {PRESENT_ID} is not assigned",
    )
    _require(
        loading.loaded_presents == [PRESENT_ID],
        f"Loaded presents are inconsistent: {loading.loaded_presents}",
    )
    _require(
        ELF_ID in scheduling.available_elves,
        f"Elf {ELF_ID} is not available after completion",
    )
    _require(
        ELF_ID not in scheduling.busy_elves,
        f"Elf {ELF_ID} is still busy after completion",
    )
    _require(
        scheduling.held_presents == [],
        f"Held presents remain: {scheduling.held_presents}",
    )

    print(
        "Final state: "
        f"presents={{{PRESENT_ID}: assigned}}, "
        f"loaded_presents={loading.loaded_presents}, "
        f"available_elves={sorted(scheduling.available_elves)}, "
        f"busy_elves={scheduling.busy_elves}"
    )
    print("Christmas Delivery application finished successfully")
    return 0


def main() -> int:
    """Application entry point."""
    return run_application()


if __name__ == "__main__":
    sys.exit(main())
