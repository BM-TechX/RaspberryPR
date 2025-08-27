import network, time
from machine import Pin

_led = None
try:
    _led = Pin("LED", Pin.OUT)
except:
    pass

def _blink(ms=80):
    if _led:
        _led.on(); time.sleep_ms(ms); _led.off(); time.sleep_ms(ms)

def connect_sta(ssid, pw, timeout_s=8):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(ssid, pw)
        t0 = time.time()
        while not wlan.isconnected():
            _blink(60)
            if time.time() - t0 > timeout_s:
                break
    return wlan if wlan.isconnected() else None

def start_ap(ssid, password=None):
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    if password and len(password) >= 8:
        ap.config(essid=ssid, password=password, authmode=network.AUTH_WPA2_PSK)
    else:
        ap.config(essid=ssid, authmode=network.AUTH_OPEN)
    # wait a moment for IP
    for _ in range(20):
        if ap.ifconfig()[0] != "0.0.0.0":
            break
        time.sleep_ms(100)
    return ap
