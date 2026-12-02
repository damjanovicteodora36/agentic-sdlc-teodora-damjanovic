"""Optional interactive demonstrations of the existing Christmas Delivery components.

Run ``python -m demo`` for the menu or ``python -m demo --scenario 4``.
No production implementation is modified or duplicated here.
"""

import argparse
import subprocess  # nosec B404 - fixed pytest command
import sys

from src import loading
from src import present_management as pm
from src import scheduling as sc


def check(condition):
    if not condition:
        raise RuntimeError("Demo state verification failed")


def reset_state():
    """Start each demonstration with independent in-memory state."""
    pm.presents.clear()
    pm.family_groups.clear()
    pm.cancelled_families.clear()
    sc.available_elves.clear()
    sc.busy_elves.clear()
    sc.held_presents.clear()
    loading.loaded_presents.clear()


def show_state():
    print("\nCURRENT STATE")
    print("  Presents:")
    for present_id, data in sorted(pm.presents.items()):
        print(f"    {present_id}: family={data['family_id']}, status={data['status']}")
    if not pm.presents:
        print("    (none)")
    print(f"  Family groups: {dict(sorted(pm.family_groups.items()))}")
    print(f"  Cancelled families: {sorted(pm.cancelled_families)}")
    print(f"  Available elves: {sorted(sc.get_available_elves())}")
    print(f"  Busy elves: {dict(sorted(sc.busy_elves.items()))}")
    print(f"  Held presents: {list(sc.held_presents)}")
    print(f"  Loaded presents: {list(loading.loaded_presents)}")


def receive(present_id, family_id):
    pm.receive_present(present_id, family_id)
    print(f"  RECEIVED  {present_id} for family {family_id}")


def assign(present_id, elf_id):
    result = sc.assign_present_to_elf(present_id, elf_id)
    if result is None:
        raise RuntimeError(f"Assignment failed: elf {elf_id} is unavailable")
    print(f"  ASSIGNED  {present_id} to elf {elf_id}")


def finish(present_id, elf_id):
    loading.load_present(present_id, elf_id)
    print(f"  LOADED    {present_id} by elf {elf_id}")
    loading.elf_assignment_completed(elf_id)
    print(f"  COMPLETED assignment for elf {elf_id}")


def normal_delivery():
    sc.available_elves.add("E001")
    receive("P001", "F001")
    assign("P001", "E001")
    finish("P001", "E001")
    check(loading.loaded_presents == ["P001"])
    check(sc.get_available_elves() == {"E001"})


def family_grouping():
    sc.available_elves.update({"E001", "E002"})
    receive("P001", "F001")
    receive("P002", "F001")
    print(f"  FAMILY F001 contains: {pm.get_family_presents('F001')}")
    check(pm.get_family_presents("F001") == ["P001", "P002"])
    assign("P001", "E001")
    assign("P002", "E002")
    finish("P001", "E001")
    finish("P002", "E002")
    check(set(loading.loaded_presents) == {"P001", "P002"})


def cancel_family():
    receive("P001", "F001")
    receive("P002", "F001")
    receive("P003", "F002")
    pm.cancel_family_presents("F001")
    print("  CANCELLED all available presents of family F001")
    print(f"  Still available: {sorted(pm.get_available_presents())}")
    check(pm.presents["P001"]["status"] == "cancelled")
    check(pm.presents["P002"]["status"] == "cancelled")
    check(pm.presents["P003"]["status"] == "available")
    check(list(pm.get_available_presents()) == ["P003"])


def hold_and_release():
    sc.available_elves.add("E001")
    receive("P000", "F000")
    assign("P000", "E001")
    receive("P001", "F001")
    check(not sc.get_available_elves())
    sc.hold_present("P001")
    print("  HELD      P001 (no available elves)")
    check(sc.held_presents == ["P001"])
    print("  COMPLETING P000 automatically triggers held-present assignment")
    finish("P000", "E001")
    check(sc.held_presents == [])
    check(sc.busy_elves == {"E001": "P001"})
    print("  AUTO-ASSIGNED P001 to E001 from the held queue")
    finish("P001", "E001")
    check(sc.get_available_elves() == {"E001"})
    check(loading.loaded_presents == ["P000", "P001"])


def multiple_elves():
    sc.available_elves.update({"E001", "E002"})
    receive("P001", "F001")
    receive("P002", "F002")
    receive("P003", "F003")
    assign("P001", "E001")
    assign("P002", "E002")
    sc.hold_present("P003")
    print("  HELD      P003 (both elves busy)")
    check(sc.held_presents == ["P003"])
    finish("P001", "E001")
    print("  AUTO-ASSIGNED P003 to E001 after completion")
    check(sc.busy_elves["E001"] == "P003")
    check(sc.held_presents == [])
    finish("P003", "E001")
    finish("P002", "E002")
    check(sc.get_available_elves() == {"E001", "E002"})
    check(set(loading.loaded_presents) == {"P001", "P002", "P003"})


SCENARIOS = {
    "1": ("Normal present delivery", normal_delivery),
    "2": ("Multiple presents for one family", family_grouping),
    "3": ("Cancel a family's available presents", cancel_family),
    "4": ("No free elves: hold and automatic release", hold_and_release),
    "5": ("Multiple elves and a waiting present", multiple_elves),
}


def run_scenario(choice):
    title, scenario = SCENARIOS[choice]
    reset_state()
    print(f"\n{'=' * 55}\nSCENARIO {choice}: {title}\n{'=' * 55}")
    scenario()
    show_state()
    print("\nSCENARIO COMPLETED SUCCESSFULLY\n")


def run_tests():
    print("\nRunning the repository's automated pytest suite...\n", flush=True)
    return subprocess.call(  # nosec B603 - fixed args, no shell
        [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"]
    )


def main():
    parser = argparse.ArgumentParser(description="Christmas Delivery terminal demo")
    parser.add_argument(
        "--scenario",
        choices=[*SCENARIOS, "all", "tests"],
        help="Run without the interactive menu",
    )
    args = parser.parse_args()

    if args.scenario:
        try:
            if args.scenario == "tests":
                return run_tests()
            if args.scenario == "all":
                for choice in SCENARIOS:
                    run_scenario(choice)
            else:
                run_scenario(args.scenario)
            return 0
        except (AssertionError, RuntimeError) as exc:
            print(f"DEMO FAILED: {exc}", file=sys.stderr)
            return 1

    while True:
        print("\nCHRISTMAS DELIVERY — TERMINAL DEMO")
        for number, (title, _) in SCENARIOS.items():
            print(f"  {number}. {title}")
        print("  6. Run automated tests")
        print("  0. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "0":
            return 0
        if choice == "6":
            if run_tests() != 0:
                print("Automated tests failed.")
            continue
        if choice in SCENARIOS:
            try:
                run_scenario(choice)
            except (AssertionError, RuntimeError) as exc:
                print(f"DEMO FAILED: {exc}")
            continue
        print("Invalid choice. Enter 0–6.")


if __name__ == "__main__":
    sys.exit(main())
