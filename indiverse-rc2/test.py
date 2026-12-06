from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess,sys,time
root=Path(__file__).parent
server=subprocess.Popen([sys.executable,str(root/'launch.py'),'--port','18765'],stdout=subprocess.DEVNULL)
try:
 time.sleep(.4)
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
  page=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
  page.goto('about:blank'); page.evaluate("Object.defineProperty(window,'localStorage',{value:{getItem:k=>window._store?.[k]??null,setItem:(k,v)=>(window._store??={})[k]=v}})"); page.set_content((root/'index.html').read_text())
  for name,value in dict(goal='Build a portfolio',strengths='Design',needs='Clients',work='Samples').items():page.locator(f'#intake [name={name}]').fill(value)
  page.locator('#intake button').click(); assert page.locator('#steps li').count()==4
  page.locator('#steps input').first.check()
  for name,value in dict(title='Actual lead',source='My contact',next='Send sample').items():page.locator(f'#opportunity-form [name={name}]').fill(value)
  page.locator('#opportunity-form button').click(); assert 'Actual lead' in page.locator('#opportunity-list').inner_text()
  page.locator('#offer [name=offer]').fill('Design sample');page.locator('#offer [name=ask]').fill('Agreed fee');page.locator('#offer button').click()
  page.locator('#log [name=result]').fill('Sent sample');page.locator('#log button').click()
  page.locator('#opportunity-list textarea').nth(0).fill('Unsaved next action')
  page.locator('#opportunity-list textarea').nth(1).fill('Unsaved outreach')
  page.locator('#log [name=result]').fill('Another actual result');page.locator('#log button').click()
  assert page.locator('#opportunity-list textarea').nth(0).input_value()=='Unsaved next action'
  assert page.locator('#opportunity-list textarea').nth(1).input_value()=='Unsaved outreach'
  page.get_by_role('button',name='Save next action').click()
  page.get_by_role('button',name='Record outreach').click()
  assert page.locator('#opportunity-list textarea').nth(1).input_value()==''
  assert 'Unsaved outreach' in page.locator('#opportunity-list').inner_text()
  print('PASS opportunity drafts survive unrelated save and can be committed')
  saved=page.evaluate('window._store');page.goto('about:blank');page.evaluate("s=>{window._store=s;Object.defineProperty(window,'localStorage',{value:{getItem:k=>window._store?.[k]??null,setItem:(k,v)=>(window._store??={})[k]=v}})}",saved);page.set_content((root/'index.html').read_text());assert 'Sent sample' in page.locator('#results').inner_text();assert 'Design sample' in page.locator('#preview').inner_text();assert page.locator('#steps input').first.is_checked()
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  print('PASS mobile viewport journey, reload persistence, no horizontal overflow')
  b.close()
finally:server.terminate();server.wait()