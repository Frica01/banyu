"""Real two-browser integration test. Uses a temporary SQLite DB, never a live save."""
import os, sys, tempfile, time, subprocess, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'screenshots'/'v26';OUT.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8765'],cwd=ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'test.db')},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:urllib.request.urlopen('http://127.0.0.1:8765/',timeout=.4);break
            except Exception:time.sleep(.1)
        with sync_playwright() as p:
            opts={'args':['--no-sandbox','--disable-dev-shm-usage']}
            if os.environ.get('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
            b=p.chromium.launch(**opts);errors=[]
            contexts=[b.new_context(viewport={'width':1440,'height':900}),b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=1)]
            a,c=[x.new_page() for x in contexts];last={};sockets={}
            for pg in [a,c]:
                pg.on('pageerror',lambda e:errors.append(str(e)))
                def socket_listener(ws,pg=pg):
                    import json
                    def frame(payload):
                        try:
                            msg=json.loads(payload)
                            if msg.get('type')=='state':last[pg]=msg
                        except Exception:pass
                    ws.on('framereceived',frame);sockets[pg]=ws
                pg.on('websocket',socket_listener)
                pg.goto('http://127.0.0.1:8765/',timeout=10000);pg.fill('#name','潮生' if pg==a else '星渡');pg.fill('#room','BROW26');pg.click('#join');expect(pg.locator('#hud')).to_be_visible(timeout=7000)
            expect(a.locator('#online')).to_have_text('2/2');a.locator('[data-home="hug"]').click();expect(c.locator('#inviteDialog')).to_be_visible();c.screenshot(path=str(OUT/'invite-mobile.png'));c.click('#inviteReject');expect(a.locator('#inviteDialog')).not_to_be_visible();print('PASS invite popup & reject')
            a.locator('[data-mode="dungeon"]').click();c.click('#inviteAccept');expect(a.locator('#roleChoice')).to_be_visible();a.select_option('#roleChoice','ranger');c.select_option('#roleChoice','support');a.click('#inviteReady');c.click('#inviteReady');expect(a.locator('#inviteTitle')).to_contain_text('远征即将开始');expect(a.locator('#battle')).to_be_visible(timeout=6500);expect(c.locator('#battleRole')).to_have_text('灵愈师');print('PASS ready & role selection & countdown')
            a.keyboard.down('j');a.keyboard.down('w');a.wait_for_timeout(650);a.keyboard.up('w');a.wait_for_timeout(500);a.keyboard.up('j');assert last[a]['combat']['actors']['0']['attack']>0;assert last[a]['combat']['actors']['0']['y']<440
            c.locator('[data-act="skill2"]').click();a.wait_for_timeout(200);assert last[a]['combat']['actors']['0']['barrier']>0
            c.locator('[data-act="skill3"]').click();a.wait_for_timeout(200);assert 'power' in last[a]['combat']['actors']['0']['buffs'];a.screenshot(path=str(OUT/'battle-desktop.png'));c.screenshot(path=str(OUT/'battle-mobile.png'));print('PASS move/hold attack & shield & buff')
            a.click('#leave');expect(c.locator('#inviteDialog')).to_be_visible();c.click('#inviteReject');expect(a.locator('#battle')).to_be_visible();print('PASS leave requires consent')
            assert not errors,errors
            b.close();print('PASS no uncaught browser page errors')
    finally:proc.terminate();proc.wait(timeout=5)
