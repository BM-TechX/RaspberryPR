from machine import Pin
import config

# Prepare pin objects
INPUTS  = {p: Pin(p, Pin.IN, Pin.PULL_UP) for p in config.INPUT_PINS}
OUTPUTS = {p: Pin(p, Pin.OUT) for p in config.OUTPUT_PINS}

def read_all():
    """Return dict with pin states."""
    data = {
        "inputs":  {str(p): int(pin.value()) for p, pin in INPUTS.items()},
        "outputs": {str(p): int(pin.value()) for p, pin in OUTPUTS.items()},
    }
    return data

def set_output(pin_num: int, val: int):
    """Set an output pin to 0/1; returns True if ok."""
    if pin_num in OUTPUTS:
        OUTPUTS[pin_num].value(1 if val else 0)
        return True
    return False
