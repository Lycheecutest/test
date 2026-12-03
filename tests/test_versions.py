"""Explicit version evidence, scope and separate progress, discovery ≠ selectable."""
from pathlib import Path
import os, sys, json
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build import render

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':320,'height':430});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        shim="<script>window.__testStorage={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.__testStorage[k]??null,setItem:(k,v)=>window.__testStorage[k]=String(v)}});</script>"
        html=render().decode().replace('<head>','<head>'+shim);page.set_content(html);page.wait_for_selector('article')
        assert page.evaluate('profile.environment')=='cn108'
        assert page.evaluate('CATALOG.materials.every(x=>x.versionEvidence && x.sourceScopes.length) && CATALOG.bases.every(x=>x.versionEvidence && x.sourceScopes.length) && Object.values(PLATES).every(x=>x.versionEvidence && x.unlockRef)')
        assert page.evaluate('profileNames("bases").length===26 && profileNames("materials").length===68')
        page.get_by_role('button',name='助手',exact=True).click();page.get_by_role('button',name='进度档案',exact=True).click();page.get_by_role('button',name='基底',exact=True).click();assert page.locator('.profile-card').count()==26
        page.get_by_role('button',name='全部版本资料',exact=True).click();assert page.locator('.profile-card').count()==34
        assert '2020' in page.locator('.profile-card').filter(has=page.get_by_text('熔岩蛋糕',exact=True)).inner_text()
        page.get_by_role('button',name='当前环境参考',exact=True).click();assert page.locator('.profile-card').count()==26
        page.get_by_label('启用个人档案').check();page.evaluate('profile.bases["海绵蛋糕"]={state:"yes"};profile.bases["奶油蛋糕"]={state:"discovered"};profile.materials["巧克力"]={state:"absent"};storeProfile()')
        page.get_by_role('button',name='配方推荐',exact=True).click();page.get_by_role('button',name='解锁新基底',exact=True).click()
        assert page.evaluate('recommend().every(o=>targetOf(o.x)!=="奶油蛋糕" && !o.x.steps.map(keyOf).includes("巧克力"))')
        assert page.evaluate('needsFor({base:"奶油蛋糕",steps:[]},null).missing.includes("基底：奶油蛋糕（已发现，尚不可选）")')
        assert page.locator('.recommend-card .note').first.count()>0
        # Switch through the actual in-WebView picker, not direct state mutation.
        def choose_env(key):
            page.locator('[data-picker="游戏版本"]').click();page.locator('.picker-option[data-value="'+key+'"]').click()
        choose_env('intl');assert page.evaluate('profile.environment==="intl" && !profile.tracking && !profile.bases["奶油蛋糕"]')
        page.evaluate('profile.bases["奶油蛋糕"]={state:"yes"};storeProfile()')
        choose_env('legacycn');assert page.evaluate('profileNames("bases").length===34')
        choose_env('cn108');assert page.evaluate('profile.bases["奶油蛋糕"].state==="discovered" && profile.materials["巧克力"].state==="absent"')
        page.evaluate('profile.bases["奶油蛋糕"]={state:"yes"};storeProfile()');assert page.evaluate('recommend().every(o=>targetOf(o.x)!=="奶油蛋糕")')
        page.get_by_role('button',name='备份',exact=True).click();backup=json.loads(page.get_by_label('备份 JSON').input_value());assert backup['profile']['environment']=='cn108';assert backup['environmentProfiles']['intl']['bases']['奶油蛋糕']['state']=='yes';assert backup['environmentProfiles']['cn108']['materials']['巧克力']['state']=='absent'
        storage=page.evaluate('JSON.stringify(window.__testStorage)');page.goto('about:blank');page.set_content(html.replace('window.__testStorage={};','window.__testStorage='+storage+';'));assert page.evaluate('profile.environment==="cn108" && profile.materials["巧克力"].state==="absent"')
        page.set_viewport_size({'width':230,'height':210});page.get_by_role('button',name='助手',exact=True).click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors;browser.close();print('PASS: version-tagged catalog and recipes, historical scope, unavailable exclusion, discovered targets excluded, selectable bases, separate environment profiles, persistence and backup')
if __name__=='__main__':main()
