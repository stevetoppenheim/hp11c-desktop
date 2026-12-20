#!/usr/bin/python3.12
"""Runs one page in WebKit (the engine of Safari, iPhone and iPad) and drives it like a person.
    webkit_run.py URL CHARSET UA WIDTH HEIGHT MODEL      -> prints one JSON result
CHARSET is the browser's default character set ('' = WebKit's own default); UA 'iphone', 'ipad',
'mac' or 'linux'. Called by tests/webkit_test.py."""
import json, sys
import gi
gi.require_version('Gtk', '3.0'); gi.require_version('WebKit2', '4.1')
from gi.repository import Gtk, WebKit2, GLib

url, charset, ua, w, h, model = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
UAS = {
    'iphone': 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1',
    'ipad': 'Mozilla/5.0 (iPad; CPU OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1',
    'mac': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15',
}
PRGM_SEQ = [42, 31] if model == '12c' else [43, 31]
LABEL = '.gold[data-fk="31"]' if model == '12c' else '.key[data-k="31"] .blue'

BODY = r"""
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const doc = () => { const f = document.querySelector('iframe'); return f ? f.contentDocument : document; };
const D = () => doc(); const W = () => (document.querySelector('iframe') || {}).contentWindow || window;
const out = { errors: (window.__errs || []).slice() };
for (let i = 0; i < 40 && !(D() && D().querySelector('.key')); i++) await sleep(250);
const d = D();
if (!d || !d.querySelector('.key')) { out.fatal = 'no keys'; return JSON.stringify(out); }
const lcd = () => (d.querySelector('#lcd').getAttribute('aria-label') || '').trim();
const ann = () => Array.from(d.querySelectorAll('#ann span.on')).map(s => s.textContent);
const ev = (el, type) => el.dispatchEvent(new (W().PointerEvent || PointerEvent)(type, { bubbles: true, cancelable: true, pointerId: 1, pointerType: 'touch', isPrimary: true }));
const press = async (sel, wait) => { const el = d.querySelector(sel); if (!el) throw new Error('missing ' + sel); ev(el, 'pointerdown'); await sleep(90); ev(el, 'pointerup'); await sleep(wait || 380); };
const key = (k, wait) => press('.key[data-k="' + k + '"]', wait);
await sleep(1500);
const text = d.body.innerText + ' ' + Array.from(d.querySelectorAll('[aria-label],[title]')).map(e => (e.getAttribute('aria-label') || '') + ' ' + (e.title || '')).join(' ');
out.text = text.slice(0, 20000);
out.legends = Array.from(d.querySelectorAll('.key')).map(k => k.innerText.replace(/\s+/g, ' ').trim()).join(' | ');
out.charset = d.characterSet;
for (const k of [37, 36, 38, 40]) await key(k);
await sleep(500); out.sum = lcd();
await key(42); out.fAnn = ann(); await key(42);
await key(43); out.gAnn = ann(); await key(43);
for (const k of PRGM) await key(k, 700);
out.prgmAnn = ann(); out.prgmLcd = lcd();
for (const k of PRGM) await key(k, 700);
out.afterAnn = ann();
await press(LABEL, 900); out.labelAnn = ann(); out.labelLcd = lcd();
await press(LABEL, 900); out.labelAfter = ann();
out.errors = out.errors.concat(W().__errs || []);
return JSON.stringify(out);
""".replace('PRGM)', json.dumps(PRGM_SEQ) + ')').replace('press(LABEL', 'press(' + json.dumps(LABEL))

win = Gtk.OffscreenWindow(); win.set_default_size(w, h)
ucm = WebKit2.UserContentManager()
ucm.add_script(WebKit2.UserScript.new("window.__errs=[];addEventListener('error',e=>window.__errs.push(String(e.message)));",
               WebKit2.UserContentInjectedFrames.ALL_FRAMES, WebKit2.UserScriptInjectionTime.START, None, None))
view = WebKit2.WebView.new_with_user_content_manager(ucm)
s = view.get_settings()
if charset: s.set_default_charset(charset)
if ua in UAS: s.set_user_agent(UAS[ua])
s.set_allow_file_access_from_file_urls(True); s.set_allow_universal_access_from_file_urls(True)
s.set_enable_write_console_messages_to_stdout(False)
win.add(view); win.show_all()
result = {'error': 'timeout'}


def done(v, res):
    global result
    try:
        r = v.call_async_javascript_function_finish(res)
        result = json.loads(r.to_string())
    except Exception as e:
        result = {'error': str(e)}
    Gtk.main_quit()


def run():
    view.call_async_javascript_function(BODY, -1, None, None, None, None, done)
    return False


def loaded(v, ev):
    if ev == WebKit2.LoadEvent.FINISHED:
        GLib.timeout_add(2500, run)


view.connect('load-changed', loaded)
GLib.timeout_add(120000, Gtk.main_quit)
view.load_uri(url)
Gtk.main()
print(json.dumps(result))
