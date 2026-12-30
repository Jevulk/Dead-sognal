from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).parent
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for name,options in [('desktop',{'viewport':{'width':1280,'height':800}}),('iPhone-sized',{'viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,'device_scale_factor':1})]:
  page=browser.new_page(**options);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((p/'index.html').as_uri())
  assert page.locator('#objective').inner_text()=='Answer Walter’s radio call'
  for _ in range(20):
   page.locator('#action').click()
   if page.evaluate('m19test.state().stage')=='travel':break
  assert page.evaluate('m19test.state().stage')=='travel'
  x=page.evaluate('m19test.state().pos.x')
  if name=='desktop':
   page.keyboard.down('ArrowRight');page.wait_for_timeout(350);page.keyboard.up('ArrowRight')
  else:
   button=page.locator('[data-key=right]');button.scroll_into_view_if_needed();b=button.bounding_box();x0=b['x']+b['width']/2;y0=b['y']+b['height']/2
   c=page.context.new_cdp_session(page);c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y0}]});page.wait_for_timeout(350);c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  assert page.evaluate('m19test.state().pos.x')>x,(name,page.evaluate('m19test.state().pos'))
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),name
  assert not errors,errors
  print(name,'radio, movement, rendering and responsive width pass')
  page.close()
 browser.close()
