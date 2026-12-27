"""Optional browser smoke test: start server, pip install playwright and install Chromium.
CHROMIUM_PATH may point to an installed system Chromium."""
import os,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
url=os.getenv('TEST_URL','http://127.0.0.1:8000')
with sync_playwright() as p:
 kw={'headless':True,'args':['--no-sandbox']}
 if os.getenv('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
 browser=p.chromium.launch(**kw)
 context=browser.new_context(viewport={'width':1440,'height':1000})
 page=context.new_page();errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
 page.goto(url);page.wait_for_function("document.getElementById('connection').textContent.includes('Connected')")
 page.wait_for_selector('.score-number');page.wait_for_selector('.field-card');page.wait_for_selector('.player-sticker');page.wait_for_selector('#hero-over .ball');page.wait_for_selector('[data-seq][data-delivery]');seq=page.locator('[data-seq][data-delivery]').get_attribute('data-seq');page.wait_for_function("s=>document.querySelector('[data-delivery]').dataset.seq!==s",arg=seq)
 page.wait_for_selector('.channel-card[data-channel="arena-2"]')
 page.locator('.channel-card[data-channel="arena-2"]').click()
 page.wait_for_function("document.getElementById('match-meta').textContent.includes('England') && document.getElementById('connection').textContent.includes('Connected')")
 page.wait_for_function("document.querySelector('[data-delivery][data-seq]')!==null")
 page.locator('#pin-match').click()
 page.locator('.channel-card[data-channel="demo"]').click()
 page.wait_for_function("document.getElementById('match-meta').textContent.includes('India') && document.getElementById('connection').textContent.includes('Connected')")
 page.wait_for_selector('#pinned-score:not([hidden])')
 with page.expect_download() as pdf:
  page.locator('#live-pdf').click()
 assert pdf.value.suggested_filename.endswith('.pdf')
 page.screenshot(path=str(Path(tempfile.gettempdir())/'krikbuzz-desktop.png'))
 page.locator('[data-tab=scorecard]').click();page.wait_for_selector('.score-table')
 page.locator('[data-tab=stats]').click();page.wait_for_selector('#progress-chart')
 page.locator('[data-tab=lab]').click();page.wait_for_selector('#lab-pitch');page.wait_for_selector('#lab-wagon');page.wait_for_selector('#manhattan');page.wait_for_selector('#lab-sample');page.locator('#rain-form button').click();page.wait_for_function("document.querySelector('#rain-output').textContent.includes('113')")
 page.locator('[data-tab=squads]').click();page.wait_for_selector('.player-line')
 page.locator('.top-nav [data-view=players]').click();page.wait_for_selector('#player-list .profile-card')
 page.locator('#player-search').fill('Kohli');page.wait_for_selector('#player-list .profile-card');assert page.locator('#player-list .profile-card').count()==1
 page.locator('.top-nav [data-view=tournament]').click();page.wait_for_selector('#tournament-content .score-table');page.locator('.top-nav [data-view=live]').click();page.locator('[data-tab=live]').click()
 page.locator('#account').click();page.locator('#signup-tab').click();page.locator('#auth-name').fill('Browser Fan')
 import time
 page.locator('#auth-email').fill(f'browser-{time.time_ns()}@example.com');page.locator('#auth-password').fill('test-password');page.locator('#submit-auth').click();page.wait_for_function("document.getElementById('account').textContent==='Browser Fan'")
 page.locator('[data-bucket="6-10"]').click();page.wait_for_function("document.getElementById('predict-status').textContent.includes('Prediction saved')")
 page.locator('.top-nav [data-view=fan]').click();page.wait_for_selector('.poll-choice');page.locator('.poll-choice').first.click();page.wait_for_function("document.querySelector('.poll-choice')?.textContent.includes('1 vote')");page.wait_for_selector('#fantasy-form');page.locator('#fantasy-form button').click();page.wait_for_function("document.querySelector('#fan-content').textContent.includes('Pending')");page.locator('#pref-form input').first.check();page.locator('#pref-form button').click();page.locator('.top-nav [data-view=live]').click();page.locator('[data-tab=live]').click()
 page.locator('#chat-input').fill('Great game!');page.locator('#chat-form button').click();page.wait_for_selector('.chat-msg')
 page.get_by_role('button',name='Top scorer').click();page.wait_for_function("document.querySelector('#ask-history .bubble.ai:last-child').textContent.includes('runs')")
 mobile=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=1);mp=mobile.new_page();mp.goto(url);mp.wait_for_selector('.field-card');mp.screenshot(path=str(Path(tempfile.gettempdir())/'krikbuzz-mobile.png'))
 assert mp.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"),'Mobile page overflow'
 page.wait_for_function("navigator.serviceWorker.controller !== null",timeout=15000)
 context.set_offline(True);page.reload();page.wait_for_selector('.field-card');assert page.locator('.score-number').count()==2
 assert not errors,errors
 print('PASS: desktop and 390px mobile UI, scorecard/stats/lab/squads/player search, signup, prediction, fantasy, poll, preferences, chat, Q&A, offline cached scorecard; no page JS errors.')
 browser.close()
