from playwright.sync_api import sync_playwright
from pathlib import Path
p=Path(__file__).parent
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for width,height in [(390,844),(1280,900)]:
  page=b.new_page(viewport={'width':width,'height':height})
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((p/'index.html').as_uri())
  assert page.locator('[data-find]').count()==9
  assert page.locator('[data-slot]').count()==9
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  page.locator('#plaques').click()
  page.locator('#switch').click()
  assert page.locator('#red').evaluate("x=>x.classList.contains('on')")
  page.locator('#switch').click()
  for id in 'ABCDEFGHI':page.locator(f'[data-find="{id}"]').click()
  for i,(id,r) in enumerate(zip('HCFAIDGBE',[1,0,3,2,1,0,3,2,1])):
   page.locator(f'[data-select="{id}"]').click()
   page.locator(f'[data-slot="{i}"]').click()
   for _ in range(r):page.locator('#rot').click()
  assert not page.locator('#green').evaluate("x=>x.classList.contains('on')")
  page.locator('#switch').click()
  assert page.locator('#green').evaluate("x=>x.classList.contains('on')")
  page.locator('#panel').screenshot(path=str(p/f'panel-{width}.png'))
  page.locator('#ack').click()
  assert 'BOTH BANKS CONFIRMED' in page.locator('#status').inner_text()
  assert not errors, errors
  print(f'{width}x{height}: search, placement, rotation, red retry, green, acknowledgement, no overflow or page errors PASS')
  page.close()
 b.close()
