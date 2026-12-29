from datetime import timedelta

from ..ride_payload import RidePayload, Vehicle, parse_ride
from .vehicle import vehicle_reactions


def ownership_reaction(
    ride: RidePayload, vehicle: Vehicle, my_username, rider_reactions
):
    my_last = vehicle.my_same_last.timestamp if vehicle.my_same_last else None
    other = vehicle.other_same_last
    if other is not None and (my_last is None or other.ride.timestamp > my_last):
        old_owner = other.rider_username
    elif my_last is not None:
        old_owner = ride.rider_username
    else:
        return "tada"

    if old_owner == ride.rider_username:
        if ride.relative_time is None or my_last is None:
            return None
        elapsed = ride.relative_time - my_last
        if timedelta(0) < elapsed < timedelta(hours=24):
            return "repeat_one"
        return "recycle"
    if old_owner == my_username:
        return "rage"
    if old_owner in rider_reactions:
        return rider_reactions[old_owner]
    if ride.rider_username == my_username:
        return "heart_eyes"
    return "thumbsup"


def reactions_for(keyword, payload, my_username, rider_reactions):
    if keyword != "bimride":
        return []
    parsed = parse_ride(payload)
    if parsed is None:
        return []
    ride, vehicle = parsed
    ownership = ownership_reaction(ride, vehicle, my_username, rider_reactions)
    if ownership is None:
        return []
    return [ownership, *vehicle_reactions(vehicle.vehicle_number, ride.company)]
