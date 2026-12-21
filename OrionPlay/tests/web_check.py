"""Portal integration test. No real account, production writes, or developer credentials."""
from pathlib import Path
import json, sys, tempfile, subprocess, threading, functools, secrets
from playwright.sync_api import sync_playwright,expect
from unittest.mock import patch
from check_emulator import pub, p, start, NS, DB, ID, PROJECT
import urllib.request


def check(keys,source,payload,out):
    import base64
    legit,_=start()
    # The browser uses a disposable, verified account on the official emulator.
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        repository=d/"packages.git"
        subprocess.run(["git","clone","-q","--bare","--single-branch","-b",p.BRANCH,source,repository],check=True)
        a=pub.Publisher(d,remote=str(repository),raw="git://fixture/",db=DB,namespace=NS)
        for f in ("games.key","publisher.pem"):(d/f).write_bytes((keys/f).read_bytes())
        real=pub.request
        def read(url,*args,**kwargs):
            if url.startswith("git://fixture/"):
                commit,path=url[14:].split("/",1)
                return pub.git(repository,"show",commit+":"+path),{}
            return real(url,*args,**kwargs)
        auth=lambda token:pub.identity(token,ID+"accounts:lookup?key=fake",PROJECT)
        code=secrets.token_hex(8)
        server=pub.ThreadingHTTPServer(("127.0.0.1",pub.PORT),pub.handler(a,code,auth))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        with patch.object(pub,"request",read),sync_playwright() as pl:
            br=pl.chromium.launch(executable_path="/usr/bin/chromium",headless=True,args=["--no-sandbox"])
            page=br.new_page(viewport={"width":1440,"height":920})
            page.set_default_timeout(12000)
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.on("console",lambda msg:print(msg.text[:150]) if msg.type=="error" and "key=" not in msg.text else None)
            def google(route):
                url=route.request.url
                headers={"Access-Control-Allow-Origin":"*","Access-Control-Allow-Headers":"Content-Type"}
                if route.request.method=="OPTIONS":return route.fulfill(status=204,headers=headers)
                if "projects?" in url:return route.fulfill(json={"projectId":PROJECT},headers=headers)
                if "signInWithPassword" in url:return route.fulfill(json={"idToken":legit},headers=headers)
                body=json.loads(real(ID+"accounts:lookup?key=fake",p.canonical({"idToken":legit}),{"Content-Type":"application/json"})[0])
                route.fulfill(json=body,headers=headers)
            page.route("https://identitytoolkit.googleapis.com/**",google)
            def raw(route):
                url=route.request.url
                name=url.rsplit("/",1)[1]
                category="channels" if name.endswith(".json") else "blobs"
                data=pub.git(repository,"show",p.BRANCH+":"+category+"/"+name)
                route.fulfill(body=data,headers={"Access-Control-Allow-Origin":"*"})
            def database(route):
                headers={"Access-Control-Allow-Origin":"*","Access-Control-Allow-Headers":"content-type,if-match","Access-Control-Allow-Methods":"GET,PUT,OPTIONS"}
                if route.request.method=="OPTIONS":return route.fulfill(status=204,headers=headers)
                if route.request.method=="PUT":
                    assert route.request.headers.get("if-match")=="null_etag"
                    a.pointer("test",legit,route.request.post_data_json,"null_etag")
                data,_=a.pointer("test")
                route.fulfill(body=p.canonical(data),headers=headers)
            page.route("https://raw.githubusercontent.com/**",raw)
            page.route("https://horizon-id-core-default-rtdb.europe-west1.firebasedatabase.app/**",database)
            page.goto(pub.LOCAL)
            page.locator("#email").fill(p.ADMIN)
            page.locator("#password").fill("demo-only")
            page.locator("#signin button").click()
            page.on("dialog",lambda dialog:dialog.accept("PUBBLICA STABILE") if dialog.type=="prompt" else dialog.accept())
            page.locator("#activate").click()
            expect(page.locator("#notice")).to_contain_text("attivo e riletto")
            page.locator("#code").fill(code)
            page.locator("#connect button").click()
            page.locator("#board").wait_for()

            page.locator("#sync").click()
            expect(page.locator("#live")).to_have_text("r1")
            page.locator("#slug").fill("sample-game")
            page.locator("#version").fill("1.2.3")
            page.locator("#title").fill("Prova in laboratorio")
            page.locator("#file").set_input_files(payload)
            page.locator("#upload button").click()
            expect(page.locator("#live")).to_have_text("r2")
            page.screenshot(path=str(out/'Portale-test.png'),full_page=True)
            page.locator("#stable").click()
            page.locator("#tested").check()
            page.locator("#release button").click()
            expect(page.locator("#live")).to_have_text("r2")
            page.locator("#number").fill("1");page.locator("#restore button").click()
            expect(page.locator("#live")).to_have_text("r3")
            page.set_viewport_size({"width":390,"height":844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.locator("#logout").click()
            page.locator("#signin").wait_for()
            assert not errors,errors
            br.close()
        server.shutdown()
        server.server_close()
        print("PASS portal, emulator, encrypted upload, test, promote, rollback, mobile, logout")


if __name__=="__main__":check(Path(sys.argv[1]),sys.argv[2],sys.argv[3],Path(sys.argv[4]))
