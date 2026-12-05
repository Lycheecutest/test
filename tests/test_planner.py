"""Browser regression tests for v0.3.0. No device / game simulation claims."""
from pathlib import Path
import sys,json,os
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build import render

def choose(page,label,value):
    page.locator('[data-picker="'+label+'"]').click()
    assert page.get_by_role('dialog').is_visible()
    page.locator('.picker-option[data-value="'+value+'"]').click()
    assert page.get_by_role('dialog').count()==0

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':320,'height':420});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
        shim="<script>window.__testStorage={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.__testStorage[k]??null,setItem:(k,v)=>window.__testStorage[k]=String(v)}});</script>"
        html=render().decode().replace('<head>','<head>'+shim)
        page.set_content(html);page.wait_for_selector('article')
        assert page.evaluate('DB.plates.length')==24
        assert page.evaluate('routeEdges().length')>=10
        assert page.evaluate('keyOf("三重草莓")')=='三瓣草莓'
        assert page.evaluate('keyOf("蓝莓酱")!==keyOf("蓝莓（固体装饰）")')
        assert page.evaluate('keyOf("constructor")')=='constructor'
        assert page.evaluate('findRoute("海绵蛋糕","歪罗蛋糕").length')==2
        assert page.evaluate('findRoute("果冻","馅饼").length')==2
        assert page.evaluate('findRoute("歪罗蛋糕","果冻")===null')
        assert page.evaluate('findRoute("果冻","果冻").length')==0
        assert page.evaluate('capFor("普通蛋糕盘")===3&&capFor("和风盘")===4')
        page.get_by_role('button',name='助手',exact=True).click();page.get_by_role('button',name='进度档案',exact=True).click();page.get_by_label('启用个人档案').check()
        page.get_by_role('button',name='盘子',exact=True).click();card=page.locator('.profile-card').filter(has=page.get_by_text('普通蛋糕盘',exact=True));card.get_by_role('button',name='已解锁',exact=True).click();page.get_by_role('button',name='全盘已升级',exact=True).click();assert page.evaluate('capFor("普通蛋糕盘")===4&&capFor("和风盘")===5')
        page.locator('.planner-block').get_by_role('button',name='食材',exact=True).click();page.get_by_role('searchbox',name='搜索名称').fill('超级巧克力');card=page.locator('.profile-card').first;card.get_by_role('button',name='已解锁',exact=True).click();card.get_by_label('超级巧克力等级').fill('12');card.get_by_label('超级巧克力等级').press('Tab');assert page.evaluate('profile.materials["超级巧克力"].level')==12
        page.evaluate('profile.bases["巧克力蛋糕"]={state:"yes"};profile.materials["杏仁"]={state:"no"};storeProfile()');assert page.evaluate('needsFor(DB.plates[0],"普通蛋糕盘").status')=='blocked';assert page.evaluate('needsFor(DB.plates[0],"普通蛋糕盘").missing')==['食材：杏仁']
        page.evaluate('profile.materials["杏仁"]={state:"yes"};storeProfile()');assert page.evaluate('needsFor(DB.plates[0],"普通蛋糕盘").status')=='ready'
        page.get_by_role('button',name='配方推荐',exact=True).click();choose(page,'可用状态','ready');page.get_by_role('searchbox',name='查找配方 / 食材 / 成品').fill('巧克力蛋糕·杏仁');assert page.locator('.recommend-card').count()==1;assert '材料齐全' in page.locator('.recommend-card').inner_text()
        page.locator('.recommend-card').get_by_role('button',name='开始制作').click();assert '超级巧克力' in page.locator('.focus-step').inner_text();assert '普通蛋糕盘' in page.locator('.planner-block').inner_text();page.get_by_role('button',name='完成，继续下一步').click();assert page.evaluate('progressMap.p1')==['0'];page.get_by_role('button',name='撤销最后完成步骤').click();assert page.evaluate('progressMap.p1')==[];page.get_by_role('button',name='完成，继续下一步').click();page.get_by_role('button',name='返回列表').click()
        page.get_by_role('button',name='进化路线',exact=True).click();choose(page,'起始基底','海绵蛋糕');choose(page,'目标成品','歪罗蛋糕');assert page.locator('.recommend-card').count()==2
        page.get_by_role('button',name='备份',exact=True).click();backup=json.loads(page.get_by_label('备份 JSON').input_value());assert backup['profile']['materials']['超级巧克力']['level']==12;assert backup['progress']['p1']==['0'];page.get_by_label('备份 JSON').fill('{bad');page.get_by_role('button',name='导入并替换').click();assert '导入失败' in page.locator('.planner-block').inner_text();assert page.evaluate('profile.materials["超级巧克力"].level')==12;backup['profile']['materials']['超级巧克力']['level']=14;page.get_by_label('备份 JSON').fill(json.dumps(backup,ensure_ascii=False));page.get_by_role('button',name='导入并替换').click();page.get_by_role('button',name='确认替换').click();assert page.evaluate('profile.materials["超级巧克力"].level')==14
        page.get_by_role('button',name='按盘',exact=True).click();page.locator('#reset').click();page.locator('#filterBtn').click();page.get_by_role('searchbox',name='筛选食材').fill('超级巧克力');page.get_by_role('button',name='超级巧克力',exact=True).click();page.get_by_role('searchbox',name='筛选食材').fill('杏仁');page.get_by_role('button',name='杏仁',exact=True).click();assert page.evaluate('v().include.length===2');assert page.evaluate('filtered().length>0&&filtered().every(x=>recipeIngredients(x).includes("超级巧克力")&&recipeIngredients(x).includes("杏仁"))');page.get_by_role('button',name='＋ 杏仁',exact=True).click();assert page.evaluate('v().exclude.includes("杏仁")&&filtered().every(x=>!recipeIngredients(x).includes("杏仁"))');page.get_by_role('button',name='完成',exact=True).click()
        storage=page.evaluate('JSON.stringify(window.__testStorage)');page.goto('about:blank');page.set_content(html.replace('window.__testStorage={};','window.__testStorage='+storage+';'));assert page.evaluate('profile.materials["超级巧克力"].level')==14;assert page.evaluate('capFor("普通蛋糕盘")')==4;assert page.evaluate('v().include.includes("超级巧克力")&&v().exclude.includes("杏仁")');assert page.evaluate('progressMap.p1')==['0']
        page.set_viewport_size({'width':230,'height':260});page.get_by_role('button',name='助手',exact=True).click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.set_viewport_size({'width':360,'height':640});page.get_by_role('button',name='进化路线',exact=True).click();choose(page,'目标成品','歪罗蛋糕');(page.screenshot(path=str(Path(os.environ['CAKE_SCREENSHOTS'])/'CakeHelper-v0.3.2-route.png')) if os.environ.get('CAKE_SCREENSHOTS') else None);page.get_by_role('button',name='配方推荐',exact=True).click();(page.screenshot(path=str(Path(os.environ['CAKE_SCREENSHOTS'])/'CakeHelper-v0.3.2-preview.png')) if os.environ.get('CAKE_SCREENSHOTS') else None);assert not errors,errors
        # Legacy v2 global upgrade migrates as global.
        legacy={'cake-v2-state':json.dumps({'mode':4,'upgraded':True,'views':[{}, {}, {}, {}, {'tag':'和风盘','ingredient':'三重草莓'}]},ensure_ascii=False)}
        page.goto('about:blank');page.set_content(html.replace('window.__testStorage={};','window.__testStorage='+json.dumps(legacy,ensure_ascii=False)+';'));assert page.evaluate('capFor("和风盘")===5&&capFor("普通蛋糕盘")===4');assert page.evaluate('v().include.includes("三瓣草莓")');assert not errors,errors
        browser.close();print('PASS: full data entries, route edges, alias isolation, global plate upgrade, three-state profile, material levels, ready/blocked recommendations, focus progress, routes, backup, multi-filter, persistence, narrow layout and legacy migration')
if __name__=='__main__':main()
