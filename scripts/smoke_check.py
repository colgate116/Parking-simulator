from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parent
PARKING_CORE_ROOT = WORKSPACE_ROOT / "parking-core"
PARKING_BACKEND_ROOT = WORKSPACE_ROOT / "parking-backend"
EXAMPLE_SCHEMA = PARKING_CORE_ROOT / "examples" / "demo_parking.json"

for path in (PROJECT_ROOT, PARKING_BACKEND_ROOT, PARKING_CORE_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from parking_simulator import ParkingSimulator, Vehicle  # noqa: E402


def main() -> int:
    with EXAMPLE_SCHEMA.open("r", encoding="utf-8") as file:
        schema = json.load(file)

    simulator = ParkingSimulator()
    parking_lot = simulator.load_schema(schema)
    print(f"schema_loaded={parking_lot.id}")

    vehicles = [
        Vehicle(id="vehicle-1"),
        Vehicle(id="vehicle-2"),
        Vehicle(id="vehicle-3"),
        Vehicle(id="vehicle-4"),
    ]
    result = simulator.run_arrivals(vehicles)

    print(f"assignments={len(result.assignments)}")
    print(f"failed={result.failed_vehicle_ids}")
    print(f"assigned_spots={[assignment.spot_id for assignment in result.assignments]}")
    print(f"final_spots={result.final_state['spots']}")

    if len(result.assignments) != 3:
        print("smoke_check=failed")
        return 1
    if result.failed_vehicle_ids != ["vehicle-4"]:
        print("smoke_check=failed")
        return 1
    if not all(status == "occupied" for status in result.final_state["spots"].values()):
        print("smoke_check=failed")
        return 1

    released_state = simulator.release_spots([result.assignments[0].spot_id])
    released_spot = result.assignments[0].spot_id
    print(f"released_spot={released_spot}")
    print(f"released_status={released_state['spots'][released_spot]}")

    if released_state["spots"][released_spot] != "free":
        print("smoke_check=failed")
        return 1

    print("smoke_check=ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
