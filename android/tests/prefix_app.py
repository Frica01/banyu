"""Emulator-only reverse proxy mount fixture; existing absolute asset and WS paths remain real."""
import hashlib
from pathlib import Path
from fastapi.responses import FileResponse, JSONResponse
from main import app as game

# Emulator-only: existing CI builds v1 and v2 with the same debug key.
# The production game continues serving only its original signed downloads.
EVIDENCE = Path("android-evidence")

async def app(scope, receive, send):
    if scope["type"] == "http" and scope["path"] in ("/banyu", "/banyu/", "/banyu/index.html"):
        scope = dict(scope, path="/", raw_path=b"/")
    if scope["type"] == "http":
        path = scope["path"]
        if path == "/banyu/downloads/android-update.json":
            apk = EVIDENCE / "BANYU-test.apk"
            data = apk.read_bytes()
            response = JSONResponse({"packageName": "com.frica.banyu.android.test",
                                     "versionCode": 2, "size": len(data),
                                     "sha256": hashlib.sha256(data).hexdigest()},
                                    headers={"Cache-Control": "no-store"})
            print("HTTP updater metadata from /banyu/downloads/", flush=True)
            return await response(scope, receive, send)
        if path == "/banyu/downloads/BANYU.apk":
            print("HTTP updater APK from /banyu/downloads/", flush=True)
            return await FileResponse(EVIDENCE / "BANYU-test.apk", media_type="application/vnd.android.package-archive")(scope, receive, send)
        if path == "/__android-test/previous.apk":
            return await FileResponse(EVIDENCE / "previous.apk", media_type="application/vnd.android.package-archive")(scope, receive, send)
    await game(scope, receive, send)
