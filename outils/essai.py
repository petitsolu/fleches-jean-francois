from playwright.sync_api import sync_playwright
import subprocess,time,pathlib
s=subprocess.Popen(['python3','-m','http.server','8155','-d',str(pathlib.Path(__file__).resolve().parent.parent)],stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as p:
    g=p.chromium.launch(executable_path='/usr/bin/google-chrome').new_page();g.on('pageerror',lambda e:print('ERREUR',e));g.goto('http://localhost:8155/');g.wait_for_timeout(1800)
    g.click('#fch') if not g.locator('#fin.on').count() else (g.click('#nonb'),g.click('#fch'));g.click('#fl [data-f="8"]');g.wait_for_timeout(2500);print('cases',g.locator('#grille .l').count())
s.kill()
