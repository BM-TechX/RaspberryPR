import uasyncio as asyncio
import ujson as json
import gc
from gpio_helpers import read_all, set_output

INDEX_PATH = "/www/index.html"

async def _serve_index(writer):
    try:
        with open(INDEX_PATH, "rb") as f:
            content = f.read()
    except:
        content = b"<h1>Pico W</h1><p>index.html missing</p>"
    headers = [
        b"HTTP/1.1 200 OK",
        b"Content-Type: text/html; charset=utf-8",
        b"Connection: close",
        b"",
        b""
    ]
    await writer.awrite(b"\r\n".join(headers))
    await writer.awrite(content)

async def _serve_json(writer, obj, status=200):
    body = json.dumps(obj).encode()
    headers = [
        b"HTTP/1.1 %d OK" % status,
        b"Content-Type: application/json",
        b"Cache-Control: no-store",
        b"Connection: close",
        b"",
        b""
    ]
    await writer.awrite(b"\r\n".join(headers))
    await writer.awrite(body)

async def _serve_404(writer):
    await _serve_json(writer, {"error":"not found"}, status=404)

async def _handle_request(reader, writer):
    try:
        line = await reader.readline()
        if not line:
            await writer.aclose(); return
        # Parse: GET /path HTTP/1.1
        parts = line.decode().split()
        method = parts[0]; path = parts[1] if len(parts) > 1 else "/"
        # read & discard headers (and body if tiny)
        content_len = 0
        while True:
            h = await reader.readline()
            if not h or h == b"\r\n":
                break
            if h.lower().startswith(b"content-length:"):
                try:
                    content_len = int(h.split(b":", 1)[1].strip())
                except:
                    content_len = 0

        body = b""
        if method in ("POST", "PUT") and content_len > 0:
            body = await reader.read(content_len)

        # ROUTES
        if method == "GET" and (path == "/" or path == "/index.html"):
            await _serve_index(writer)

        elif method == "GET" and path == "/api/gpio":
            await _serve_json(writer, read_all())

        elif method == "POST" and path == "/api/gpio":
            # expects {"pin": <int>, "value": 0/1}
            try:
                data = json.loads(body or b"{}")
                ok = set_output(int(data.get("pin")), int(data.get("value")))
                await _serve_json(writer, {"ok": ok, "state": read_all()}, status=200 if ok else 400)
            except Exception as e:
                await _serve_json(writer, {"ok": False, "error": str(e)}, status=400)

        else:
            await _serve_404(writer)

    except Exception as e:
        try:
            await _serve_json(writer, {"error": str(e)}, status=500)
        except:
            pass
    finally:
        await writer.aclose()
        gc.collect()

async def run_web(port=80):
    srv = await asyncio.start_server(_handle_request, "0.0.0.0", port)
    print("Web server listening on port", port)
    async with srv:
        await srv.serve_forever()
