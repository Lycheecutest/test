"""Regression: verified Tart, evidence scope, old alias and changed-step migration."""
import sys, os, json
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build import render
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':320,'height':430}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    old={'cake-v3-profile':json.dumps({'environment':'cn108','tracking':True,'bases':{'奶黄派':{'state':'discovered'}}},ensure_ascii=False),'cake-v2-progress':json.dumps({'p103':['0'],'p90':['0'],'p107':['0'],'p1':['0']})}
    shim="<script>window.__testStorage="+json.dumps(old,ensure_ascii=False)+";Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.__testStorage[k]??null,setItem:(k,v)=>window.__testStorage[k]=String(v)}});</script>"
    page.set_content(render().decode().replace('<head>','<head>'+shim));page.wait_for_selector('article')
    assert page.evaluate('all.length===195&&all.every(x=>["tested","community","rule","review"].includes(x.auditLevel))')
    assert page.evaluate('profile.bases["馅饼"].state==="discovered" && keyOf("奶黄派")==="馅饼" && keyOf("水果挞")==="馅饼"')
    assert page.evaluate('!progressMap.p103 && !progressMap.p90 && !progressMap.p107 && progressMap.p1[0]==="0"')
    assert page.evaluate('DB.plates.every(x=>x.usedSlots===x.steps.length+Number(!!x.preSauce) && x.compatiblePlates.length && x.compatiblePlates.every(n=>PLATES[n].cap+1>=x.usedSlots&&(!x.bigOnly||PLATES[n].size==="大盘")))')
    assert page.evaluate('DB.plates.every(x=>baseNames.includes(keyOf(x.base))&&[x.preSauce,...x.steps].filter(Boolean).every(t=>materialNames.includes(keyOf(t))))')
    page.evaluate('profile.bases["馅饼"]={state:"no"};profile.bases["鲜奶冻"]={state:"yes"};for(const n of ["香草精","星星曲奇","打泡鲜奶"])profile.materials[n]={state:"yes"};profile.plates["蛋糕大盘"]={state:"yes"};plannerGoal="进化基底";storeProfile()')
    assert page.evaluate('recommend().filter(o=>targetOf(o.x)==="馅饼").length===1 && recommend().find(o=>targetOf(o.x)==="馅饼").x.steps.join("/")==="香草精/星星曲奇/打泡鲜奶/打泡鲜奶"')
    assert page.evaluate('recommend().every(o=>auditRank(o.x)<3) && routeEdges().every(e=>e.x.id!=="p137")')
    assert page.evaluate('findRoute("鲜奶冻","奶黄派")[0].x.steps.length===4')
    page.evaluate('auditScope="tested"');assert page.evaluate('recommend().length===1 && recommend().every(o=>auditRank(o.x)===0)')
    page.evaluate('profile.bases["馅饼"]={state:"discovered"}');assert page.evaluate('recommend().length===0')
    page.evaluate('profile.bases["馅饼"]={state:"no"};auditScope="reviewed";profile.materials["香草精"]={state:"absent"}');assert page.evaluate('recommend().every(o=>targetOf(o.x)!=="馅饼")')
    page.evaluate('profile.materials["香草精"]={state:"yes"};showPlanner();plannerGoal="进化基底";drawPlanner()');page.locator('[data-picker="证据范围"]').click();page.locator('.picker-option[data-value="tested"]').click();assert page.locator('.recommend-card').count()==1;assert '本环境用户实测' in page.locator('.recommend-card').inner_text()
    page.set_viewport_size({'width':230,'height':210});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors;browser.close();print('PASS: 195 entries, audited evidence, Tart recipe & aliases, capacity, scope, migrated progress and narrow-window picker')
