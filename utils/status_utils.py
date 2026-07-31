def get_cell_status(received, expected):
    """
    Returns 'green', 'orange', or 'red' based on payment status.
    green  : received >= expected (and expected > 0)
    orange : 0 < received < expected
    red    : received == 0
    """
    received = float(received or 0)
    expected = float(expected or 0)
    
    if expected <= 0:
        return "green" if received > 0 else "red"
    
    if received >= expected:
        return "green"
    elif received > 0:
        return "orange"
    else:
        return "red"

def calculate_totals(payments):
    """Sum all payment amounts."""
    return sum(float(p.get("amount", 0)) for p in payments)
