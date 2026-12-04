"""Emulator-only reverse proxy mount fixture; existing absolute asset and WS paths remain real."""
from main import app as game

async def app(scope, receive, send):
    if scope["type"] == "http" and scope["path"] in ("/banyu", "/banyu/", "/banyu/index.html"):
        scope = dict(scope, path="/", raw_path=b"/")
    await game(scope, receive, send)
