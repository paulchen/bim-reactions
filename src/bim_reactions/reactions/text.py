import re


def text_reactions_for(text, my_username):
    if re.fullmatch(r"so+", text.strip(), re.IGNORECASE | re.ASCII):
        return ["turbowhitedrops"]

    # achievement
    if "unlocked *" in text:
        return ["tada"]

    # new fixed coupling: coupling owner my_username or other user
    match = re.fullmatch(
        r"All vehicles in the fixed coupling now belong to (.+)!", text
    )
    username = match.group(1) if match else None
    if username:
        if username == my_username:
            return ["heart_eyes"]
        return ["rage"]

    # keep fixed coupling: coupling owner my_username or other user
    match = re.fullmatch(
        r"(.+) is holding on to their monopoly over this fixed coupling!", text
    )
    username = match.group(1) if match else None
    if username:
        if username == my_username:
            return ["recycle"]
        return ["rage"]

    # break fixed coupling: coupling owner my_username or other user
    match = re.fullmatch(
        r"The monopoly of (.+) in the fixed coupling has been broken!", text
    )
    username = match.group(1) if match else None
    if username:
        if username == my_username:
            return ["rage"]
        return ["heart_eyes"]

    return []
