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
    L, C, R = sensors

    if C:                       # on line → go straight
        _last_turn = "center"
        return "forward"
    if L and not R:             # drifted right → correct left
        _last_turn = "left"
        return "left"
    if R and not L:             # drifted left → correct right
        _last_turn = "right"
        return "right"
    if L and R:                 # wide line or junction → go straight
        return "forward"
    # No sensor detects line → search in last known direction
    return "search"