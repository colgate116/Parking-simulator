"""Simulation logic for the first end-to-end MVP."""

from __future__ import annotations

from dataclasses import dataclass, field

from parking_backend.models import SpotAssignment
from parking_backend.services import ParkingService
from parking_core.models.occupancy import SpotStatus
from parking_core.models.parking import ParkingLot


@dataclass(frozen=True, slots=True)
class Vehicle:
    id: str
    level_id: str = "level-1"
    entrance_id: str = "entrance-1"
    allowed_spot_types: set[str] | None = None


@dataclass(frozen=True, slots=True)
class SimulationResult:
    parking_lot_id: str
    assignments: list[SpotAssignment] = field(default_factory=list)
    failed_vehicle_ids: list[str] = field(default_factory=list)
    final_state: dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        return {
            "parking_lot_id": self.parking_lot_id,
            "assignments": [assignment.to_dict() for assignment in self.assignments],
            "failed_vehicle_ids": list(self.failed_vehicle_ids),
            "final_state": self.final_state,
        }


class ParkingSimulator:
    """Runs vehicle arrival scenarios against the in-memory backend service."""

    def __init__(self, service: ParkingService | None = None) -> None:
        self._service = service or ParkingService()
        self._parking_lot: ParkingLot | None = None

    def load_schema(self, schema_data: dict[str, object]) -> ParkingLot:
        self._parking_lot = self._service.load_schema(schema_data)
        return self._parking_lot

    def run_arrivals(self, vehicles: list[Vehicle]) -> SimulationResult:
        parking_lot = self._require_parking_lot()
        assignments: list[SpotAssignment] = []
        failed_vehicle_ids: list[str] = []

        for vehicle in vehicles:
            try:
                assignment = self._service.assign_spot(
                    parking_lot_id=parking_lot.id,
                    level_id=vehicle.level_id,
                    entrance_id=vehicle.entrance_id,
                    allowed_spot_types=vehicle.allowed_spot_types,
                )
            except Exception:
                failed_vehicle_ids.append(vehicle.id)
                continue

            assignments.append(assignment)
            camera_id = self._find_camera_for_spot(assignment.level_id, assignment.spot_id)
            self._service.apply_cv_event(
                parking_lot_id=parking_lot.id,
                camera_id=camera_id,
                spot_id=assignment.spot_id,
                status=SpotStatus.OCCUPIED,
                confidence=0.95,
            )

        return SimulationResult(
            parking_lot_id=parking_lot.id,
            assignments=assignments,
            failed_vehicle_ids=failed_vehicle_ids,
            final_state=self._service.get_state(parking_lot.id),
        )

    def release_spots(self, spot_ids: list[str]) -> dict[str, object]:
        parking_lot = self._require_parking_lot()
        for spot_id in spot_ids:
            self._service.set_manual_spot_status(
                parking_lot_id=parking_lot.id,
                spot_id=spot_id,
                status=SpotStatus.FREE,
            )
        return self._service.get_state(parking_lot.id)

    def _find_camera_for_spot(self, level_id: str, spot_id: str) -> str:
        parking_lot = self._require_parking_lot()
        level = parking_lot.level_by_id().get(level_id)
        if level is None:
            raise ValueError(f"Unknown level id: {level_id}")

        for camera in level.cameras:
            if any(observed.spot_id == spot_id for observed in camera.observed_spots):
                return camera.id

        raise ValueError(f"No camera observes spot {spot_id}")

    def _require_parking_lot(self) -> ParkingLot:
        if self._parking_lot is None:
            raise RuntimeError("Parking schema is not loaded")
        return self._parking_lot
