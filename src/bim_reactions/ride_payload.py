"""Wire models for rocketbot_bim_common/src/ride_table.rs."""

from datetime import datetime
import re
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, ValidationError


class ProducerModel(BaseModel):
    model_config = ConfigDict(strict=True)


def parse_timestamp(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-5][0-9])",
        value,
    ):
        raise ValueError("Expected an RFC 3339 timestamp with a UTC offset")
    return datetime.fromisoformat(value)


Timestamp = Annotated[datetime, BeforeValidator(parse_timestamp)]
Int64 = Annotated[int, Field(ge=-(2**63), lt=2**63)]
CouplingMode = Literal["ridden", "explicit", "fixed-coupling"]


class PreviousRide(ProducerModel):
    timestamp: Timestamp
    line: str | None = None


class OtherRiderHistory(ProducerModel):
    rider_username: str
    ride: PreviousRide


class Vehicle(ProducerModel):
    vehicle_number: str
    vehicle_type: str | None = None
    my_same_count_streak: Int64 = 0
    my_same_count: Int64 = 0
    my_same_last: PreviousRide | None = None
    my_coupled_count_streak: Int64 = 0
    my_coupled_count: Int64 = 0
    my_coupled_last: PreviousRide | None = None
    other_same_count_streak: Int64 = 0
    other_same_count: Int64 = 0
    other_same_last: OtherRiderHistory | None = None
    other_coupled_count_streak: Int64 = 0
    other_coupled_count: Int64 = 0
    other_coupled_last: OtherRiderHistory | None = None
    highlight_coupled_rides: bool
    coupling_mode: CouplingMode


class RidePayload(ProducerModel):
    ride_id: Int64
    company: str
    line: str | None = None
    rider_username: str
    vehicles: list[Vehicle]
    relative_time: Timestamp | None = None


def parse_ride(payload: object) -> tuple[RidePayload, Vehicle] | None:
    try:
        ride = RidePayload.model_validate(payload)
    except ValidationError:
        return None
    for vehicle in ride.vehicles:
        if vehicle.coupling_mode == "ridden":
            return ride, vehicle
    return None
