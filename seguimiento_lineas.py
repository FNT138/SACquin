"""
Deterministic line-follow state machine.
Input : (L, C, R) sensor booleans
Output: motor command string consumed by main loop
"""

# Internal state for lost-line search direction memory
_last_turn = "left"

def decide(sensors):
    """
    Returns one of: 'forward' | 'left' | 'right' | 'search'
    Priority: center > left > right > none
    """
    global _last_turn

    try:
        L, C, R = sensors
    except (TypeError, ValueError):
        return "stop"
    
    print("Sensors L:{} C:{} R:{}".format(int(L), int(C), int(R)))


    if C:                       # on line → go straight
        _last_turn = "center"
        print("-> adelante")
        return "forward"
    if L and not R:             # drifted right → correct left
        _last_turn = "left"
        print("-> izquierda")
        return "left"
    if R and not L:             # drifted left → correct right
        _last_turn = "right"
        print("-> derecha")
        return "right"
    if L and R:                 # wide line or junction → go straight
        print("-> delante")
        return "forward"
    # No sensor detects line → search in last known direction
    print("-> buscando (last:{})".format(_last_turn))
    return "search"