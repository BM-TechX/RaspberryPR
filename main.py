import uasyncio as asyncio
import machine
import network
import config
import wifi_manager
from webserver import run_web

# Optional: onboard LED feedback
try:
    from machine import Pin
    LED = Pin("LED", Pin.OUT)
except:
    LED = None

def led_flash(n=2, ms=60):
    if not LED: return
    for _ in range(n):
        LED.on(); machine.sleep_ms(ms)
        LED.off(); machine.sleep_ms(ms)

def do_ota_if_available():
    if not config.OTA_ENABLED:
        return
    try:
        # === Adapt this section to match kevinmcaleer/ota API ===
        # Two common patterns you might see:
        #
        # from ota import OTAUpdater
        # updater = OTAUpdater(config.OTA_REPO_URL)
        # updater.update()  # or updater.download_and_install_update_if_available()
        #
        # OR a simple function like:
        # import ota
        # ota.update()
        #
        # Keep it inside try/except so networking/OTA failure won't block your app.
        import ota  # assuming ota.py or package is present on the device
        if hasattr(ota, "update"):
            ota.update()
        elif hasattr(ota, "download_and_install_update_if_available"):
            ota.download_and_install_update_if_available()
        # else: adapt as needed to the module’s README.
        led_flash(3, 50)
    except Exception as e:
        # OTA failed—continue running
        pass

async def main():
    # 1) Try STA
    sta = wifi_manager.connect_sta(config.WIFI_SSID, config.WIFI_PASSWORD, timeout_s=8)
    mode = "AP"
    ip = "192.168.4.1"

    if sta:
        mode = "STA"
        ip = sta.ifconfig()[0]
        # 2) Run OTA once at boot (non-blocking for the rest of app)
        do_ota_if_available()
    else:
        # 3) Start AP fallback
        ap = wifi_manager.start_ap(config.AP_SSID, config.AP_PASSWORD)
        ip = ap.ifconfig()[0]

    print("Mode:", mode, "IP:", ip)
    led_flash(2, 80)

    # 4) Start web server
    await run_web(port=80)

# Entry
try:
    asyncio.run(main())
finally:
    asyncio.new_event_loop()
