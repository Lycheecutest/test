"""Exercise real DOM button taps at mobile/small overlay sizes without focus.
Chromium is not Android WebView; this tests removal of the native popup dependency.
"""
from pathlib import Path
import sys, os, json
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build import render

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':340,'height':410},is_mobile=True,has_touch=True,device_scale_factor=2)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        shim="""<script>window.__testStorage={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.__testStorage[k]??null,setItem:(k,v)=>window.__testStorage[k]=String(v)}});Object.defineProperty(document,'hasFocus',{value:()=>false});HTMLElement.prototype.focus=function(){};</script>"""
        page.set_content(render().decode().replace('<head>','<head>'+shim));page.get_by_role('button',name='助手',exact=True).tap()
        assert page.locator('select').count()==0
        def open_picker(label):
            trigger=page.locator('[data-picker="'+label+'"]');trigger.tap()
            assert trigger.get_attribute('aria-expanded')=='true'
            dialog=page.get_by_role('dialog');assert dialog.is_visible()
            assert dialog.evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=0&&r.left>=0&&r.bottom<=innerHeight+1&&r.right<=innerWidth+1}')
            assert dialog.get_by_role('button',name='取消').is_visible()
            return trigger
        def choose(label,value):
            trigger=open_picker(label);opt=page.locator('.picker-option[data-value="'+value+'"]');opt.tap();assert page.get_by_role('dialog').count()==0;assert trigger.get_attribute('aria-expanded')=='false';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        choose('目标','比赛');assert page.evaluate('plannerGoal')=='比赛'
        choose('盘子','普通蛋糕盘');assert page.evaluate('plannerPlate')=='普通蛋糕盘'
        choose('起始基底','巧克力蛋糕');assert page.evaluate('plannerBase')=='巧克力蛋糕'
        choose('可用状态','ready');assert page.evaluate('plannerStatus')=='ready'
        # Tap cancel must retain previous choice; tap backdrop must close without changing it.
        trigger=open_picker('可用状态');page.get_by_role('button',name='取消',exact=True).tap();assert page.evaluate('plannerStatus')=='ready';assert trigger.get_attribute('aria-expanded')=='false'
        open_picker('目标');page.touchscreen.tap(1,1);assert page.get_by_role('dialog').count()==0;assert page.evaluate('plannerGoal')=='比赛'
        # Native search action must no longer leave the assistant or reset filters.
        page.evaluate('window.showSearch()');assert page.evaluate('mode===5&&plannerPage==="recommend"&&plannerGoal==="比赛"')
        page.get_by_role('button',name='进度档案',exact=True).tap();page.get_by_role('button',name='基底',exact=True).tap();assert page.locator('.profile-card').count()>0;page.evaluate('window.showSearch()');assert page.evaluate('mode===5&&plannerPage==="profile"&&profileSection==="bases"')
        page.get_by_role('button',name='进化路线',exact=True).tap();page.set_viewport_size({'width':230,'height':210});choose('起始基底','海绵蛋糕');choose('目标成品','歪罗蛋糕');assert page.evaluate('routeFrom==="海绵蛋糕"&&routeTo==="歪罗蛋糕"');assert page.locator('.recommend-card').count()==3
        # Long option lists must remain scrollable inside the fixed modal.
        open_picker('目标成品');lst=page.locator('.picker-options');assert lst.evaluate('e=>e.scrollHeight>e.clientHeight&&e.clientHeight>30');page.locator('.picker-option').last.tap();assert page.get_by_role('dialog').count()==0
        page.set_viewport_size({'width':352,'height':430});page.get_by_role('button',name='配方推荐',exact=True).tap();open_picker('起始基底');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');
        if os.environ.get('CAKE_SCREENSHOTS'):page.screenshot(path=str(Path(os.environ['CAKE_SCREENSHOTS'])/'CakeHelper-v0.3.2-picker.png'))
        page.get_by_role('button',name='取消',exact=True).tap();assert not errors,errors;browser.close();print('PASS: all six picker types, touch taps without focus, scrolling at 230×210, cancel/backdrop, selection updates, native search stays on current page, no native select controls')
if __name__=='__main__':main()
