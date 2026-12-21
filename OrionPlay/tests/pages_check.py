"""Public, read-only smoke test of the deployed Pages application."""
import sys,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
SITE=Path(__file__).resolve().parents[2]/"docs"
out=Path(sys.argv[1])
with sync_playwright() as pl:
    browser=pl.chromium.launch(executable_path="/usr/bin/chromium",headless=True,args=["--no-sandbox"])
    page=browser.new_page(viewport={"width":1440,"height":920})
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    r=page.goto("https://ryzn-eu.github.io/AuraEU/",wait_until="domcontentloaded")
    print("Landing page",r.status)
    page.wait_for_url("https://ryzn-eu.github.io/AuraEU/docs/",timeout=12000)
    page.locator("#signin").wait_for(timeout=10000)
    page.wait_for_load_state("networkidle")
    print(page.locator(".services").inner_text())
    for name in ("app.js","horizon-auth.js","index.html","style.css","horizon.json","publisher.pub","mark.svg","first-test.json"):
        r=urllib.request.urlopen(page.url+name,timeout=12); data=r.read()
        print(name,r.status,len(data))
        assert r.status==200 and data==(SITE/name).read_bytes(),name
    page.screenshot(path=str(out/"Portale.png"),full_page=True)
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=str(out/"Portale-mobile.png"),full_page=True)
    assert not errors,errors
    browser.close()
