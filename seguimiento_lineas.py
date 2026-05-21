import config

_last_turn = "left"


def decide(sensors):
    """
    Convert (left, center, right) sensor booleans into a motor command.

    Returns one of:
    forward | left | right | search_left | search_right | stop
    """
    global _last_turn

    try:
        left, center, right = sensors
    except (TypeError, ValueError):
        return "stop"

    if config.DEBUG:
        print("Sensors L:{} C:{} R:{}".format(
            int(left), int(center), int(right)))

    if center:
        if config.DEBUG:
            print("-> forward")
        return "forward"

    if left and not right:
        _last_turn = "left"
        if config.DEBUG:
            print("-> left")
        return "left"

    if right and not left:
        _last_turn = "right"
        if config.DEBUG:
            print("-> right")
        return "right"

    if left and right:
        if config.DEBUG:
            print("-> forward")
        return "forward"

    if config.DEBUG:
        print("-> search ({})".format(_last_turn))
    return "search_right" if _last_turn == "right" else "search_left"
