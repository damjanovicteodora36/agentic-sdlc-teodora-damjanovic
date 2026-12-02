"""Sleigh Management component.

Implementation assumptions:
- ``loaded_presents`` stores present IDs, matching the
  ``load_present(present_id, elf_id)`` interface and the existing
  ``held_presents`` convention.
- Recording a load is idempotent so each present is recorded exactly once.
- Recording a load does not change elf availability or present status.
- Completion notification delegates to Delivery Scheduling and does not change
  the loaded record or introduce a new present status.
"""

import threading

from src import scheduling

loaded_presents = []
_lock = threading.Lock()


def load_present(present_id: str, elf_id: str) -> None:
    """Record a present as loaded onto Santa's sleigh by an elf.

    ``elf_id`` is accepted for the proposed architecture interface. The loaded
    record stores the present ID only; completion remains a separate step.
    """
    with _lock:
        if present_id not in loaded_presents:
            loaded_presents.append(present_id)


def elf_assignment_completed(elf_id: str) -> None:
    """Notify Delivery Scheduling that an elf completed loading.

    Delegates to Delivery Scheduling's existing completion handling so elf
    availability and held-present release are not duplicated here.
    """
    scheduling.elf_assignment_completed(elf_id)
