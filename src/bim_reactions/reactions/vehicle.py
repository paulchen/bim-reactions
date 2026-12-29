from math import isqrt


def vehicle_reactions(vehicle: str, company: str) -> list[str]:
    reactions = []
    # vehicle: 313, 420, 318-321, 7x7, x2x
    if vehicle == "313":
        reactions.append("duck")  # 24407
        reactions.append("red_car")  # 24407
    if vehicle == "420":
        reactions.append("maple_leaf")  # 21386
    if vehicle in {"318", "319", "320", "321"}:
        reactions.append("airplane")  # 23906
    if vehicle in {
        "707",
        "717",
        "727",
        "737",
        "747",
        "757",
        "767",
        "777",
        "787",
        "797",
    }:
        reactions.append("airplane")  # 22800
    if vehicle in {"121", "222", "323", "424", "525", "626", "727", "828", "929"}:
        reactions.append("red_car")  # 22800

    try:
        number = int(vehicle)
    except (ValueError, TypeError):
        number = None
    if (
        number is not None
        and 2 <= number <= 2**32 - 1
        and all(number % divisor != 0 for divisor in range(2, isqrt(number) + 1))
    ):
        reactions.append("prime")  # 24586

    # wb: 4010*; oebb: 4010*, 4110*, 473*, 703*; 5047
    if company == "wb":
        if vehicle.startswith("4010"):
            reactions.append("kiss")  # 24108
        if vehicle.startswith("4100"):
            reactions.append("panda")  # 20263
        if vehicle.startswith("7100"):
            reactions.append("panda")  # 22989
        if str(vehicle)[1:4] == "501":
            reactions.append("slight_smile")  # 24201
    if company == "oebb":
        if vehicle.startswith("4010"):
            reactions.append("kiss")  # 24556
        if vehicle.startswith("4110"):
            reactions.append("kiss")  # 24412
        if vehicle.startswith("473"):
            reactions.append("kiss")  # 24351
        if vehicle.startswith("703"):
            reactions.append("kiss")  # 24462
        if vehicle.startswith("5047"):
            reactions.append("radioactive")  # 23719
    if company == "wl" and number is not None:
        if 1 <= number <= 51:
            reactions.append("backbox")  # 24624
        if 601 <= number <= 701:
            reactions.append("backbox")  # 24197

    return reactions
