"""Release gate: only published complete recipes, no evidence toggles or experimental fallback."""
import sys, os, json
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build import render, merged_guide
expected={'p1','p2','p4','p7','p30','p31','p32','p33','p34','p35','p36','p37','p38','p39','p40','p41','p42','p61','p84','p85','p86','p138','p139','p140'}
d=merged_guide(); assert {x['id'] for x in d['plates']}==expected
assert all(x['auditLevel'] in ('tested','community') and x['auditSource'].startswith('https://www.taptap.cn/moment/') and x['publishedEnvironments']==['cn108','cnother'] and x['originalPlate'] and x['compatiblePlates']==[x['originalPlate']] for x in d['plates'])
assert all('食材示例' not in x['body'] and not x.get('steps') for x in d['recipes'])
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':320,'height':430}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    old={'cake-v3-profile':json.dumps({'environment':'cn108','tracking':True,'bases':{'奶黄派':{'state':'discovered'}}},ensure_ascii=False),'cake-recipe-revision':'3','cake-v2-progress':json.dumps({'p103':['0'],'p30':['1'],'p1':['0']}),'cake-favorites':json.dumps(['p103','p3','p1']),'cake-v3-catalog-scope':json.dumps('all')}
    shim="<script>window.__testStorage="+json.dumps(old,ensure_ascii=False)+";Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.__testStorage[k]??null,setItem:(k,v)=>window.__testStorage[k]=String(v)}});</script>"
    page.set_content(render().decode().replace('<head>','<head>'+shim));page.wait_for_selector('article')
    assert page.evaluate('DB.plates.length===24 && !CATALOG.unlockExamples && CATALOG.unconfirmed.length===0')
    assert page.evaluate('profile.bases["馅饼"].state==="discovered" && keyOf("奶黄派")==="馅饼" && keyOf("水果挞")==="馅饼"')
    assert page.evaluate('!progressMap.p103 && progressMap.p30.includes("0") && progressMap.p30.includes("1") && favorites.has("p30") && !favorites.has("p103") && favorites.has("p3")')
    assert page.evaluate('DB.plates.every(x=>x.usedSlots===x.steps.length+Number(!!x.preSauce) && x.compatiblePlates.length===1 && PLATES[x.originalPlate].cap+1>=x.usedSlots)')
    assert page.evaluate('DB.plates.every(x=>baseNames.includes(keyOf(x.base))&&[x.preSauce,...x.steps].filter(Boolean).every(t=>materialNames.includes(keyOf(t))))')
    page.evaluate('profile.bases["馅饼"]={state:"no"};profile.bases["鲜奶冻"]={state:"yes"};for(const n of ["香草精","星星曲奇","打泡鲜奶"])profile.materials[n]={state:"yes"};profile.plates["蛋糕大盘"]={state:"yes"};plannerGoal="进化基底";storeProfile()')
    assert page.evaluate('recommend().filter(o=>targetOf(o.x)==="馅饼").length===1 && recommend().find(o=>targetOf(o.x)==="馅饼").x.steps.join("/")==="香草精/星星曲奇/打泡鲜奶/打泡鲜奶"')
    assert page.evaluate('recommend().every(o=>auditRank(o.x)<2 && o.opt.plate===o.x.originalPlate) && routeEdges().every(e=>e.x.id!=="p137")')
    assert page.evaluate('findRoute("鲜奶冻","奶黄派")[0].x.steps.length===4')
    page.evaluate('profile.bases["馅饼"]={state:"discovered"}');assert page.evaluate('recommend().every(o=>targetOf(o.x)!=="馅饼")')
    page.evaluate('profile.bases["馅饼"]={state:"no"};profile.materials["香草精"]={state:"absent"}');assert page.evaluate('recommend().every(o=>targetOf(o.x)!=="馅饼")')
    page.evaluate('profile.materials["香草精"]={state:"yes"};profile.plates["蛋糕大盘"]={state:"absent"};mode=4;views[4].tag="全部"');assert page.evaluate('source().every(x=>x.originalPlate!=="蛋糕大盘")&&recommend().every(o=>targetOf(o.x)!=="馅饼")')
    page.evaluate('profile.plates["蛋糕大盘"]={state:"yes"};showPlanner();plannerGoal="进化基底";drawPlanner()');assert page.locator('[data-picker="证据范围"]').count()==0
    card=page.locator('.recommend-card').filter(has_text='目标：馅饼');assert card.count()==1;assert '网络农场2级；李耕夫收尾' in card.inner_text();assert '证据' not in card.inner_text()
    card.get_by_role('button',name='开始制作').click();assert '网络农场2级；李耕夫收尾' in page.locator('.planner-block').inner_text();assert '打泡鲜奶' in page.locator('.focus-step').inner_text();page.get_by_role('button',name='返回列表').click()
    page.get_by_role('button',name='收藏',exact=True).click();assert page.evaluate('source().every(x=>x.id!=="p3") && source().some(x=>x.id==="p30")')
    page.get_by_role('button',name='助手',exact=True).click();page.locator('[data-picker="游戏版本"]').click();page.locator('.picker-option[data-value="intl"]').click();assert page.evaluate('recommend().length===0 && routeEdges().length===0');page.get_by_role('button',name='按盘',exact=True).click();assert page.evaluate('source().length===0');page.get_by_role('button',name='收藏',exact=True).click();assert page.evaluate('source().length===0');page.get_by_role('button',name='配方',exact=True).click();assert page.evaluate('source().length>0&&source().every(x=>!x.steps)')
    page.set_viewport_size({'width':230,'height':210});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors;browser.close();print('PASS: strict release corpus, no speculative recipe or evidence override, exact original plate, Tart migration, known/absent filtering, conditions shown, version isolation')
