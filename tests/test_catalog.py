"""Catalog independence, new-base recommendation, and migration regressions."""
from pathlib import Path
import json, os, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build import render


def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':320,'height':480}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        shim="<script>window.__testStorage={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.__testStorage[k]??null,setItem:(k,v)=>window.__testStorage[k]=String(v)}});</script>"
        html=render().decode().replace('<head>','<head>'+shim)
        page.set_content(html);page.wait_for_selector('article')
        assert page.evaluate('CATALOG.materials.length===68 && CATALOG.materials.filter(x=>x.kind==="装饰").length===48 && CATALOG.materials.filter(x=>x.kind==="酱汁").length===20')
        assert page.evaluate('CATALOG.bases.filter(x=>!x.variant).length===26 && CATALOG.bases.filter(x=>x.variant).length===8 && plateNames.length===10')
        assert page.evaluate('materialNames.length===68 && new Set(materialNames).size===68 && baseNames.length===34 && new Set(baseNames).size===34')
        assert page.evaluate('DB.plates.every(x=>baseNames.includes(keyOf(x.base)) && [x.preSauce,...x.steps].filter(Boolean).every(t=>materialNames.includes(keyOf(t))))')
        assert page.evaluate('DB.plates.filter(x=>x.goal==="进化基底").every(x=>baseNames.includes(targetOf(x)))')
        assert page.evaluate('keyOf("戚风卷")==="瑞士卷" && keyOf("很多水果")==="水果山" && keyOf("树桩年轮蛋糕")==="树干蛋糕" && keyOf("蛋糕卷")==="年轮蛋糕" && keyOf("芝士蛋糕")!==keyOf("蜂蜜奶香蛋糕")')
        assert page.evaluate('validProfile({bases:{"戚风卷":{state:"yes"}},materials:{"很多水果":{state:"yes",level:6}}}).bases["瑞士卷"].state==="yes"')
        assert page.evaluate('validProfile({bases:{"戚风卷":{state:"yes"},"瑞士卷":{state:"no"}}}).bases["瑞士卷"].state==="unknown"')
        assert page.evaluate('validProfile({upgrades:{"普通蛋糕盘":true,"和风盘":false}}).plateUpgrade==="unknown"')
        assert page.evaluate('validProfile({upgrades:Object.fromEntries(plateNames.map(x=>[x,true]))}).plateUpgrade==="yes"')
        page.get_by_role('button',name='助手',exact=True).click();page.get_by_role('button',name='进度档案',exact=True).click();page.get_by_label('启用个人档案').check()
        assert page.locator('.profile-card').count()==68
        page.get_by_role('searchbox',name='搜索名称').fill('金箔');assert page.locator('.profile-card').count()==1
        page.get_by_role('searchbox',name='搜索名称').fill('');page.get_by_role('button',name='标记初始项目',exact=True).click();page.get_by_role('button',name='确认标记',exact=True).click()
        assert page.evaluate('profile.materials["三瓣草莓"].state==="yes" && profile.bases["海绵蛋糕"].state==="yes" && profile.plates["普通蛋糕盘"].state==="yes"')
        page.evaluate('profile.bases["奶油蛋糕"]={state:"no"};profile.bases["巧克力蛋糕"]={state:"no"};for(const n of ["大草莓","白银糖衣丸"])profile.materials[n]={state:"yes"};profile.plates["和风盘"]={state:"yes"};storeProfile()')
        page.get_by_role('button',name='配方推荐',exact=True).click();page.get_by_role('button',name='解锁新基底',exact=True).click()
        assert page.evaluate('recommend().find(o=>targetOf(o.x)==="奶油蛋糕").x.id==="p42" && recommend().find(o=>targetOf(o.x)==="奶油蛋糕").opt.status==="ready"')
        assert page.evaluate('recommend().find(o=>targetOf(o.x)==="巧克力蛋糕").x.id==="p41" && recommend().find(o=>targetOf(o.x)==="巧克力蛋糕").opt.status==="ready"')
        assert page.evaluate('new Set(recommend().map(o=>targetOf(o.x))).size===recommend().length')
        card=page.locator('.recommend-card').filter(has_text='目标：奶油蛋糕（草莓蛋糕） · 未解锁');assert card.count()==1
        card.get_by_role('button',name='开始制作',exact=True).click();page.get_by_role('button',name='游戏中已发现此基底',exact=True).click();page.get_by_role('button',name='确认发现',exact=True).click();assert page.evaluate('profile.bases["奶油蛋糕"].state==="discovered"')
        page.get_by_role('button',name='返回列表',exact=True).click();assert page.evaluate('recommend().every(o=>targetOf(o.x)!=="奶油蛋糕")')
        page.evaluate('profile.bases["巴伐利亚布丁"]={state:"yes"};profile.bases["裱花蛋糕"]={state:"yes"};profile.bases["大巴菲"]={state:"yes"};storeProfile()');assert page.evaluate('recommend().every(o=>!["巴伐利亚布丁","裱花蛋糕","大巴菲","奶油蛋糕"].includes(targetOf(o.x)))')
        page.get_by_role('button',name='全部配方',exact=True).click();assert page.evaluate('recommend().every(o=>o.x.goal!=="进化基底"||!targetKnown(o.x)) && recommend().some(o=>o.x.goal!=="进化基底")')
        assert page.evaluate('findRoute("海绵蛋糕","奶油蛋糕")[0].x.id==="p42"')
        assert not errors,errors
        if os.environ.get('CAKE_SCREENSHOTS'):
            page.get_by_role('button',name='解锁新基底',exact=True).click();page.screenshot(path=str(Path(os.environ['CAKE_SCREENSHOTS'])/'CakeHelper-v0.3.2-unlock.png'))
        browser.close();print('PASS: independent catalog counts, recipe coverage, aliases and migration, initial materials, target exclusion and deduplication, confirmed discovery, feasible early alternatives, global plate upgrade')
if __name__=='__main__': main()
