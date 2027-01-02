"""Generates the platform pages of buildaharness.com from this one file.

Run from anywhere:  python3 tools/platform-pages/generate.py

It WRITES (overwrites) these pages, so edit the text here, not in the HTML:
  index.html,
  studio/about.html, safety.html, telemetry.html, keys.html, start/build.html,
  start/design.html, start/import.html, integrations/*.html
The consent/analytics head block is copied from build.html. Steps in the /start walkthroughs
must be re-run from a fresh clone of the product repo whenever its setup or the Studio changes.
Status labels: Available today / Alpha / In development / Coming (one per capability).
"""
import html, re, json
import os
SITE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')) + '/'
src = open(SITE + 'build.html').read().split('\n')
# klaro consent + analytics block, same lines as the other pages
start = next(i for i,l in enumerate(src) if '<!-- Klaro' in l)
end = next(i for i,l in enumerate(src) if i>start and l.startswith('</script>') and 'googletagmanager' in '\n'.join(src[start:i+1]) and i>start+40)
HEAD_COMMON = '\n'.join(src[start:end+1])
def esc(s): return html.escape(s, quote=True)

COPY_JS = r"""<script>
(function(){
  var btns=document.querySelectorAll('.js-copy-cmd');
  if(!btns.length||!navigator.clipboard)return;
  btns.forEach(function(btn){
    var original=btn.innerHTML;
    btn.addEventListener('click',function(){
      navigator.clipboard.writeText(btn.getAttribute('data-copy')||btn.textContent.trim()).then(function(){
        btn.textContent='copied ✓';
        setTimeout(function(){btn.innerHTML=original;},1600);
      }).catch(function(){});
    });
  });
})();
</script>"""

def st(label):
    cls = {'Available today':'ok','Alpha':'alpha','In development':'dev','Coming':'soon'}[label]
    return f'<span class="st st-{cls}">{label}</span>'

# pages with a translation (scripts/translate.py): they load the language choice and name their other versions
TRANSLATED = tuple('https://buildaharness.com/' + p for p in ('', 'apps', 'keys', 'safety', 'telemetry'))
LANG_SCRIPT = '<script src="/assets/lang.js"></script>\n'

def alternates(canonical):
    if canonical not in TRANSLATED:
        return ''
    german = canonical.replace('https://buildaharness.com/', 'https://buildaharness.com/de/')
    return ''.join(f'<link rel="alternate" hreflang="{code}" href="{url}">\n' for code, url in (('en', canonical), ('de', german), ('es', german.replace('.com/de/', '.com/es/')), ('es', german.replace('.com/de/', '.com/es/')), ('fr', german.replace('.com/de/', '.com/fr/')), ('x-default', canonical)))

def page(path, title, desc, canonical, active, body, jsonld='', extra_js=''):
    out = f"""---
active_nav: {active}
---
<!doctype html>
<html lang="en">
<head>
{HEAD_COMMON}
<meta charset="utf-8">
{LANG_SCRIPT if canonical in TRANSLATED else ''}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
{alternates(canonical)}<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="Build A Harness">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="https://buildaharness.com/og-image.png">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="https://buildaharness.com/og-image.png">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="author" content="3IVIS">
<link rel="alternate" type="text/plain" href="/llms.txt" title="llms.txt — structured summary for LLMs">
<link rel="sitemap" type="application/xml" href="/sitemap.xml">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#4F46E5">
<link rel="stylesheet" href="/assets/fonts/fonts.css">
<link rel="stylesheet" href="/assets/site-base.css?v=20261209">
<link rel="stylesheet" href="/assets/library.css?v=20261221">
<link rel="stylesheet" href="/assets/site-nav.css">
{jsonld}
</head>
<body>

{{% include header.html %}}

{body}

{{% include footer.html %}}

{COPY_JS}
{extra_js}
<script src="/assets/site-nav.js"></script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(SITE + path), exist_ok=True)
    open(SITE + path, 'w').write(out)

def install(cmd):
    return f'<button type="button" class="install-line js-copy-cmd" data-copy="{esc(cmd)}"><span class="prompt">$</span><span>{esc(cmd)}</span></button>'

# ============================================================ front page
JSONLD = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "SoftwareApplication",
      "@id": "https://buildaharness.com/#software",
      "name": "Build A Harness",
      "applicationCategory": "DeveloperApplication",
      "applicationSubCategory": "AI app libraries",
      "operatingSystem": "Node.js, browsers; the canvas runs locally with Docker",
      "releaseNotes": "Public alpha: open-source TypeScript parts on npm, a generator, a flow canvas and five apps built from them. The Studio opens in the browser at buildaharness.com/studio (alpha); the bah command line runs from the repository and is not released; the hosted runtime does not exist yet.",
      "image": "https://buildaharness.com/og-image.png",
      "url": "https://buildaharness.com/",
      "downloadUrl": "https://github.com/3IVIS/buildaharness",
      "programmingLanguage": ["TypeScript"],
      "license": "https://www.apache.org/licenses/LICENSE-2.0",
      "description": "Build AI apps you can trust: describe what you want, decide what it may do, and see how it behaves. Today: open-source parts for approval, undo, spending caps and untrusted-content handling, an app generator, a flow canvas, an alpha Studio that runs in your browser, and the Aielia apps.",
      "offers": { "@type": "Offer", "price": "0", "priceCurrency": "USD" },
      "author": { "@id": "https://buildaharness.com/#org" },
      "isAccessibleForFree": true
    },
    {
      "@type": "SoftwareApplication",
      "@id": "https://buildaharness.com/#assistant",
      "name": "Aielia",
      "applicationCategory": "BusinessApplication",
      "applicationSubCategory": "AI assistant",
      "operatingSystem": "macOS, Linux, Windows, Web",
      "url": "https://myaielia.com",
      "downloadUrl": "https://www.npmjs.com/package/@buildaharness/aielia",
      "license": "https://www.apache.org/licenses/LICENSE-2.0",
      "description": "An open-source AI assistant that asks before it sends email, pays, or runs commands. Built from the Build A Harness parts.",
      "offers": { "@type": "Offer", "price": "0", "priceCurrency": "USD" },
      "author": { "@id": "https://buildaharness.com/#org" },
      "isAccessibleForFree": true
    },
    {
      "@type": "SoftwareSourceCode",
      "@id": "https://buildaharness.com/#sourcecode",
      "name": "Build A Harness",
      "codeRepository": "https://github.com/3IVIS/buildaharness",
      "programmingLanguage": ["TypeScript"],
      "license": "https://www.apache.org/licenses/LICENSE-2.0",
      "url": "https://buildaharness.com/"
    },
    {
      "@type": "Organization",
      "@id": "https://buildaharness.com/#org",
      "name": "3IVIS",
      "url": "https://github.com/3IVIS",
      "sameAs": ["https://github.com/3IVIS/buildaharness"]
    },
    {
      "@type": "WebSite",
      "@id": "https://buildaharness.com/#website",
      "name": "Build A Harness",
      "url": "https://buildaharness.com/",
      "publisher": { "@id": "https://buildaharness.com/#org" },
      "description": "Build AI apps you can trust: describe what you want, decide what it may do, and see how it behaves."
    }
  ]
}
</script>"""

def card(kind_label, title, body_html, foot=''):
    return f"""
      <div class="cell lane">
        <div class="lane-top">{st(kind_label)}</div>
        <h3>{title}</h3>
        {body_html}
        {foot}
      </div>"""


# ---- model-key guides: wording from packages/runtime/src/provider-guides.ts in the product repo (shared with Aielia)
KEY_GUIDES = [
 dict(slug='openrouter', name='OpenRouter', blurb='Best if you’re new to this: one account for many AI models, prepaid credits, and spending limits you control.',
  url='https://openrouter.ai/keys', label='openrouter.ai/keys', prefix='sk-or-',
  steps=['Go to <a class="text-link" href="https://openrouter.ai">openrouter.ai</a> and sign up (Google, GitHub or email all work).',
   'Add a few dollars of credit at <a class="text-link" href="https://openrouter.ai/settings/credits">openrouter.ai/settings/credits</a>. $5 goes a long way. Credits are prepaid, so you can’t spend more than you add. Leave “auto top-up” off unless you want it.',
   'Open <a class="text-link" href="https://openrouter.ai/keys">openrouter.ai/keys</a>, click “+ New key”, name it “Buildaharness”, choose an expiration, and copy the key right away.'],
  safety=dict(title='Set a spending limit (recommended, 2 minutes)', url='https://openrouter.ai/workspaces/default/guardrails', label='openrouter.ai/workspaces/default/guardrails',
   steps=['Open the Guardrails page and click “New Guardrail”.',
    'Set a spending cap in dollars, for example $5 per month. Requests are refused once it is reached, so a runaway task can’t surprise you.',
    'Optional: under model or provider allowlists, pick only the models you’re happy to use (leave empty to allow all).',
    'Save it, then assign it to the key you just created.'])),
 dict(slug='anthropic', name='Anthropic (Claude)', blurb='Direct from the makers of Claude. Pay-as-you-go with prepaid credit.',
  url='https://console.anthropic.com/settings/keys', label='console.anthropic.com/settings/keys', prefix='sk-ant-',
  steps=['Go to <a class="text-link" href="https://console.anthropic.com">console.anthropic.com</a> and sign up or sign in.',
   'Add a few dollars of credit under Billing (the API is billed separately from a Claude chat subscription).',
   'Open <a class="text-link" href="https://console.anthropic.com/settings/keys">console.anthropic.com/settings/keys</a>, click “Create Key”, and copy it right away.']),
 dict(slug='openai', name='OpenAI (ChatGPT models)', blurb='Pay-as-you-go. Needs billing enabled on your OpenAI account.',
  url='https://platform.openai.com/api-keys', label='platform.openai.com/api-keys', prefix='sk-',
  steps=['Go to <a class="text-link" href="https://platform.openai.com">platform.openai.com</a> and sign up or sign in.',
   'Add a few dollars of credit under Billing (the API is billed separately from a ChatGPT subscription).',
   'Open <a class="text-link" href="https://platform.openai.com/api-keys">platform.openai.com/api-keys</a>, click “Create new secret key”, and copy it right away.']),
 dict(slug='deepseek', name='DeepSeek', blurb='DeepSeek’s own API: very low prices and a long context. Pay-as-you-go with prepaid balance.',
  url='https://platform.deepseek.com/api_keys', label='platform.deepseek.com/api_keys', prefix='sk-',
  steps=['Go to <a class="text-link" href="https://platform.deepseek.com">platform.deepseek.com</a> and sign up or sign in.',
   'Top up a few dollars of balance under Top up (usage is deducted from it).',
   'Open <a class="text-link" href="https://platform.deepseek.com/api_keys">platform.deepseek.com/api_keys</a>, click “Create new API key”, and copy it right away.']),
]
KEY_NOTE_ALPHA = 'In the Studio the key is held in memory for the tab only. It is never written to storage or put in the address, and it goes only to the provider you choose.'

home_body = f"""
<section class="hero page-hero">
  <div class="wrap">
    <h1>Build AI apps<br><em>you can trust.</em></h1>
    <p class="hero-sub">Apps that ask before they act, and that you control. Choose how you want to start.</p>
  </div>
</section>

<section class="section" id="why" style="padding-top:0;padding-bottom:8px">
  <div class="wrap">
    <p style="max-width:62ch;margin:0;font-size:17px;line-height:1.55"><b>Why this exists.</b> An app that can act on your files or your mail needs approval before it changes anything, a way to undo, and a spending cap. Build A Harness gives you those as shared, open-source parts, and a Studio where you can try a small app in your browser without an account. It is for people who want to try a small AI app safely, and for developers who want approval, undo and spending limits in their own code. It is an early alpha.</p>
  </div>
</section>

<section class="section" id="what-app" style="padding-top:0;padding-bottom:8px">
  <div class="wrap">
    <p style="max-width:62ch;margin:0;font-size:17px;line-height:1.55"><b>What is an app here?</b> A small set of actions that work on your files with a model. It asks before it changes anything, you can undo, and it stops at your spending limit.</p>
  </div>
</section>

<section class="section" id="keystrip" style="padding-top:0;padding-bottom:8px">
  <div class="wrap">
    <div class="note-box" style="margin:0"><b>Already have a model key?</b> <a class="text-link" href="/studio/#key">Add your key</a>. {KEY_NOTE_ALPHA} No key yet: get one from <a class="text-link" href="/get-a-key/openrouter">OpenRouter</a>, <a class="text-link" href="/get-a-key/anthropic">Anthropic</a>, <a class="text-link" href="/get-a-key/openai">OpenAI</a> or <a class="text-link" href="/get-a-key/deepseek">DeepSeek</a>. Running the ready-made apps’ cases needs no key.</div>
  </div>
</section>

<section class="section" id="options">
  <div class="wrap">
    <div class="cell-grid cols-3 options">
      <div class="cell option clickable">
        <div class="lane-top">{st('Alpha')}</div>
        <h2>Build</h2>
        <p class="opt-sub">Describe what you want.</p>
        <p>Tell us what the app should do in your own words. We show you how it works, you decide what it may do on its own, and you try it before you rely on it.</p>
        <p class="opt-for">No code to write. You need a model key of your own.</p>
        <a class="btn" href="/start/build">Start with Build →</a>
      </div>
      <div class="cell option clickable">
        <div class="lane-top">{st('Available today')}</div>
        <h2>Design</h2>
        <p class="opt-sub">Choose the steps yourself.</p>
        <p>Pick the steps, tools and limits, using a canvas or code. Use ready-made parts for approval, undo and spending limits, and generate a working project.</p>
        <p class="opt-for">For developers.</p>
        <a class="btn" href="/start/design">Start with Design →</a>
      </div>
      <div class="cell option clickable">
        <div class="lane-top">{st('Alpha')}</div>
        <h2>Import</h2>
        <p class="opt-sub">Bring an agent you already have.</p>
        <p>Put approval, a spending limit and a record of every action in front of an agent you built somewhere else.</p>
        <p class="opt-for">For developers. Needs the <code>bah</code> command, which is not released yet and runs from the repository.</p>
        <a class="btn" href="/start/import">Start with Import →</a>
      </div>
    </div>
    <p class="fine opt-note">Build and Design are walkthroughs with the live Studio beside the instructions; Import is set up on your own machine. Build and Import are in alpha. <a class="text-link" href="/studio/about">About the Studio</a></p>
  </div>
</section>

<section class="section alt" id="aielia">
  <div class="wrap">
    <div class="split">
      <div>
        <div class="section-eyebrow">SEE IT WORKING FIRST</div>
        <h2 style="font-size:32px;">Try an app <em>made this way.</em></h2>
      </div>
      <div>
        <p><b>Aielia</b> is an assistant built from these parts. It asks before it sends email, changes files or runs commands. It is free and open source, and you use your own model key. {st('Available today')}</p>
        <div class="cta-row"><a class="btn" href="https://myaielia.com">Try Aielia ↗</a></div>
        <p class="fine" style="margin-top:14px;">Aielia Chat {st('Available today')} · Write {st('Alpha')} · Plan {st('Alpha')} · Routines {st('Alpha')} · Email {st('In development')} · <a class="text-link" href="/apps">About the apps</a></p>
      </div>
    </div>
  </div>
</section>
"""
page('index.html',
     'Build A Harness: build AI apps you can trust',
     'Describe what you want, decide what it may do, and see how it behaves. Open-source parts for approval, undo, spending caps and untrusted-content handling, a generator, a flow canvas and five apps built from them. Public alpha.',
     'https://buildaharness.com/', 'home', home_body, jsonld=JSONLD)

# ============================================================ guided paths (do-it wizards)
import os
os.makedirs(SITE+'start', exist_ok=True)
os.makedirs(SITE+'start', exist_ok=True)
WZ_JS = r"""<script>
(function(){
  var w=document.getElementById('wizard'); if(!w) return;
  var steps=[].slice.call(w.querySelectorAll('.wz-step')), i=0, n=steps.length;
  var bar=document.getElementById('wz-bar'), lab=document.getElementById('wz-label'), back=document.getElementById('wz-back'), next=document.getElementById('wz-next'), fin=document.getElementById('wz-final');
  var frame=document.getElementById('wz-frame'), pS=document.getElementById('pane-studio'), pG=document.getElementById('pane-gw'), layout=document.getElementById('wz-layout');
  w.classList.add('wz-on');
  function doneCount(){ return w.querySelectorAll('.wz-check input:checked').length; }
  function label(){ var c=doneCount(); lab.textContent=(i>=n ? 'All '+n+' steps' : 'Step '+(i+1)+' of '+n)+(c ? ' · '+c+' done' : ''); }
  function pane(s){
    if(!s){ return; }
    var which=s.getAttribute('data-pane')||'studio', h=s.getAttribute('data-studio');
    if(pS) pS.hidden = which!=='studio'; if(pG) pG.hidden = which!=='gw';
    if(which==='studio' && frame && h){
      if(!frame.getAttribute('src')) frame.setAttribute('src','/studio/'+h);
      else { try{ frame.contentWindow.location.hash=h; }catch(e){ frame.setAttribute('src','/studio/'+h); } }
    }
    var cap=document.getElementById('pane-cap'); if(cap) cap.textContent=s.getAttribute('data-cap')||'';
  }
  function show(k){ i=Math.max(0,Math.min(n,k));
    steps.forEach(function(s,j){ s.hidden = j!==i; });
    var done = i>=n;
    fin.hidden = !done; if(layout) layout.hidden = done;
    label();
    bar.style.width = (Math.min(i+1,n)/n*100)+'%';
    back.hidden = i===0; next.hidden = done;
    next.textContent = i===n-1 ? 'Finish →' : 'Next step →';
    if(!done) pane(steps[i]);
    if(history.replaceState) history.replaceState(null,'', '#'+(done?'done':'step'+(i+1)));
    window.scrollTo(0, Math.max(0, w.getBoundingClientRect().top + window.pageYOffset - 70));
  }
  back.addEventListener('click',function(){show(i-1)}); next.addEventListener('click',function(){show(i+1)});
  w.addEventListener('change',function(e){ if(e.target.closest('.wz-check')) label(); });
  var h=location.hash.match(/step(\d+)/); show(h?+h[1]-1:(location.hash==='#done'?n:0));
})();
</script>"""

GW_JS = r"""<script>
(function(){
  var root=document.getElementById('gw'); if(!root) return;
  var TOOLS=['read_file','write_file','send_email','run_shell'];
  var sel={}, log=document.getElementById('gw-log'), totals=document.getElementById('gw-totals'), ask=document.getElementById('gw-ask');
  var spent=0, allowed=0, denied=0, pending=null;
  function $(id){return document.getElementById(id)}
  TOOLS.forEach(function(t){ sel[t]=$('gw-pol-'+t); sel[t].addEventListener('change',function(){say('Rule changed: '+t+' is now “'+sel[t].value+'”.')}); $('gw-call-'+t).addEventListener('click',function(){call(t)}); });
  ['gw-default','gw-cap','gw-cost','gw-max'].forEach(function(id){ $(id).addEventListener('change',function(){say('Rule changed.')}); });
  $('gw-reset').addEventListener('click',function(){ spent=0;allowed=0;denied=0;pending=null;ask.hidden=true;log.textContent='';totals_();say('Counters and the audit list are cleared. Your rules stay.') });
  function say(t){ $('gw-say').textContent=t }
  function num(id){ var v=parseFloat($(id).value); return isFinite(v)&&v>0?v:0 }
  function totals_(){ var cap=num('gw-cap'); totals.textContent='Calls allowed: '+allowed+' · denied: '+denied+' · assumed spend: $'+spent.toFixed(2)+(cap?' of $'+cap.toFixed(2):' (no cap)'); }
  function row(tool,verdict,decision,reason){
    var tr=document.createElement('tr'); var t=new Date().toLocaleTimeString();
    [t,'demo → '+tool,verdict,decision,reason].forEach(function(x,k){var td=document.createElement('td'); td.textContent=x; if(k===3) td.className=decision==='allow'?'gw-ok':'gw-no'; tr.appendChild(td)});
    log.insertBefore(tr,log.firstChild);
  }
  function finish(tool,verdict,decision,reason,cost){
    if(decision==='allow'){ allowed++; spent+=cost; } else denied++;
    row(tool,verdict,decision,reason); totals_();
    say('The gateway said “'+decision+'” to '+tool+': '+reason+'.');
  }
  function call(tool){
    if(pending){ say('Answer the open question first: the gateway is waiting for you.'); return; }
    var verdict=sel[tool].value==='default'?$('gw-default').value:sel[tool].value;
    var max=Math.floor(num('gw-max')), cost=num('gw-cost'), cap=num('gw-cap');
    if(verdict==='deny') return finish(tool,verdict,'deny','the policy denies this tool',0);
    if(max && allowed>=max) return finish(tool,verdict,'deny','the limit of '+max+' calls is reached',0);
    if(cap && spent+cost>cap+1e-9) return finish(tool,verdict,'deny','this call would take the total past the cap of $'+cap.toFixed(2),0);
    if(verdict==='allow') return finish(tool,verdict,'allow','the policy allows this tool',cost);
    pending={tool:tool,verdict:verdict,cost:cost}; ask.hidden=false; $('gw-ask-text').textContent='The agent wants to use “'+tool+'”. The policy says to ask you.'; say('Waiting for your answer.');
  }
  $('gw-yes').addEventListener('click',function(){ if(!pending)return; var p=pending; pending=null; ask.hidden=true; finish(p.tool,p.verdict,'allow','you approved it',p.cost) });
  $('gw-no').addEventListener('click',function(){ if(!pending)return; var p=pending; pending=null; ask.hidden=true; finish(p.tool,p.verdict,'deny','declined by the person',0) });
  totals_();
})();
</script>"""

def render_step(k, d):
    wip = d['status']=='Coming'
    chip = st(d['status'])
    if d.get('key') is True: tag = '<span class="wz-tag wz-tag-key">Uses your model key</span> <a class="wz-keylink" href="/studio/#key" target="_blank" rel="noopener">Add it</a> · <a class="wz-keylink" href="/get-a-key/openrouter" target="_blank" rel="noopener">How to get one</a>'
    elif d.get('key') is False: tag = '<span class="wz-tag">No key needed</span>'
    else: tag = ''
    attrs = f' data-pane="{d.get("pane","studio")}"' + (f' data-studio="{d["studio"]}"' if d.get('studio') else '') + (f' data-cap="{esc(d["cap"])}"' if d.get('cap') else '')
    if wip:
        return f"""
      <div class="wz-step" id="step{k}"{attrs}>
        <div class="wz-chip">{chip}</div>
        <h2><span class="wz-num">{k}</span> {esc(d['title'])}</h2>
        <p class="wz-wip">This step is being built, so there is nothing to do yet. Here is what it will be.</p>
        <div class="wz-do"><p>{d['do']}</p></div>
        <div class="wz-learn"><div class="wz-h">What to know</div><p>{d['learn']}</p></div>
      </div>"""
    items = ''.join(f'<li>{x}</li>' for x in d['do'])
    files = ''.join(f'<a class="btn btn-ghost wz-file" href="{h}" download>{esc(t)} ↓</a>' for t,h in d.get('files',[]))
    dev = ''
    if d.get('dev'):
        parts = ''
        for x in d['dev']:
            if isinstance(x, tuple): parts += f'<li>{x[0]}<div class="wz-cmds">' + ''.join(install(c) for c in x[1]) + '</div></li>'
            else: parts += f'<li>{x}</li>'
        dev = f'<details class="wz-dev"{" open" if d.get("dev_open") else ""}><summary>{d.get("dev_title","On your own machine (for developers)")}</summary><ol class="wz-list">{parts}</ol></details>'
    note = f'<div class="wz-note">{d["note"]}</div>' if d.get('note') else ''
    see = f'<div class="wz-see"><div class="wz-h">You should see</div><p>{d["see"]}</p></div>' if d.get('see') else ''
    return f"""
      <div class="wz-step" id="step{k}"{attrs}>
        <div class="wz-chip">{chip} {tag}</div>
        <h2><span class="wz-num">{k}</span> {esc(d['title'])}</h2>
        {note}
        <div class="wz-do"><div class="wz-h">Do this</div><ol class="wz-list">{items}</ol>{('<div class="wz-files">'+files+'</div>') if files else ''}</div>
        {see}
        <div class="wz-learn"><div class="wz-h">What just happened</div><p>{d['learn']}</p></div>
        {dev}
        <label class="wz-check"><input type="checkbox"> I did this</label>
      </div>"""

GW_PANE = """
<div id="gw" class="gw">
  <div class="gw-head"><b>Practice gateway</b> <span class="fine">Runs in this page. It follows the rules in the <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/docs/platform/gateway.md" target="_blank" rel="noopener">gateway guide</a>. Nothing is sent anywhere.</span></div>
  <div class="gw-grid">
    <div class="gw-col">
      <div class="wz-h">1 · The rules</div>
      <table class="gw-rules">
        <tr><td>read_file</td><td><select id="gw-pol-read_file"><option value="default">use the default</option><option>allow</option><option>ask</option><option>deny</option></select></td></tr>
        <tr><td>write_file</td><td><select id="gw-pol-write_file"><option value="default">use the default</option><option>allow</option><option>ask</option><option>deny</option></select></td></tr>
        <tr><td>send_email</td><td><select id="gw-pol-send_email"><option value="default">use the default</option><option>allow</option><option>ask</option><option>deny</option></select></td></tr>
        <tr><td>run_shell</td><td><select id="gw-pol-run_shell"><option value="default">use the default</option><option>allow</option><option>ask</option><option>deny</option></select></td></tr>
        <tr><td><b>Default</b></td><td><select id="gw-default"><option>deny</option><option>ask</option><option>allow</option></select></td></tr>
      </table>
      <div class="gw-limits">
        <label>Spending cap, $ <input id="gw-cap" type="number" min="0" step="0.1" value="1"></label>
        <label>Assumed cost of each allowed call, $ <input id="gw-cost" type="number" min="0" step="0.05" value="0"></label>
        <label>Most calls allowed (0 = no limit) <input id="gw-max" type="number" min="0" step="1" value="0"></label>
      </div>
    </div>
    <div class="gw-col">
      <div class="wz-h">2 · The agent asks</div>
      <div class="gw-calls">
        <button type="button" class="btn" id="gw-call-read_file">read_file</button>
        <button type="button" class="btn" id="gw-call-write_file">write_file</button>
        <button type="button" class="btn" id="gw-call-send_email">send_email</button>
        <button type="button" class="btn" id="gw-call-run_shell">run_shell</button>
      </div>
      <div id="gw-ask" class="gw-ask" hidden><span id="gw-ask-text"></span> <button type="button" class="btn" id="gw-yes">Allow</button> <button type="button" class="btn btn-ghost" id="gw-no">Deny</button></div>
      <p id="gw-say" class="gw-say" aria-live="polite">Set the rules, then press a button as if you were the agent.</p>
      <div class="wz-h">3 · The record</div>
      <div id="gw-totals" class="gw-totals"></div>
      <div class="gw-table"><table><thead><tr><th>Time</th><th>Call</th><th>Rule</th><th>Decision</th><th>Reason</th></tr></thead><tbody id="gw-log"></tbody></table></div>
      <button type="button" class="btn btn-ghost" id="gw-reset">Clear the record</button>
    </div>
  </div>
</div>"""

def path_page(slug, label, title, intro, before, steps, choices_html, aside, desc, gw=False):
    n = len(steps)
    st_html = ''.join(render_step(k,d) for k,d in enumerate(steps,1))
    pane_studio = """<div id="pane-studio" class="wz-pane-in"><div class="wz-pane-bar"><span>The live Studio</span><a class="text-link" href="/studio/" target="_blank" rel="noopener">Open in its own tab ↗</a></div><iframe id="wz-frame" title="The Build A Harness Studio" loading="lazy"></iframe></div>"""
    pane_gw = f"""<div id="pane-gw" class="wz-pane-in" hidden>{GW_PANE}</div>""" if gw else ''
    body = f"""
<section class="hero page-hero">
  <div class="wrap">
    <div class="eyebrow">{slug.upper()} · {label}</div>
    <h1>{title}</h1>
    <p class="hero-sub">{intro}</p>
    <p class="crumb"><a class="text-link" href="/">← All three options</a></p>
  </div>
</section>
<section class="section" id="wizard">
  <div class="wrap wz-wide">
    {before}
    <div class="wz-top"><span id="wz-label">{n} steps</span><div class="wz-track"><div id="wz-bar" class="wz-fill" style="width:0"></div></div></div>
    <p class="wz-phone-note">On a narrow screen the Studio opens below the steps. Where a step says "on the right", scroll down to it.</p>
    <div class="wz-layout" id="wz-layout">
      <div class="wz-left">
        <div class="wz-steps">{st_html}
        </div>
        <div class="wz-nav"><button type="button" id="wz-back" class="btn btn-ghost" hidden>← Back</button><button type="button" id="wz-next" class="btn">Next step →</button></div>
        <noscript><p class="fine">This walkthrough needs JavaScript. You can still <a class="text-link" href="/studio/">open the Studio</a> and read the steps above.</p></noscript>
      </div>
      <div class="wz-pane"><div id="pane-cap" class="wz-cap"></div>{pane_studio}{pane_gw}</div>
    </div>
    <div id="wz-final" class="wz-final">
      <div class="section-eyebrow">YOUR NEXT STEP</div>
      {choices_html}
      {aside}
    </div>
  </div>
</section>
"""
    page(f'start/{slug}.html', f'{title.replace("<em>","").replace("</em>","")} | Build A Harness', desc, f'https://buildaharness.com/start/{slug}', 'home', body, extra_js=WZ_JS+(GW_JS if gw else ''))

def choice(title, text, href, btn, lab=None):
    l = f'<div class="lane-top">{st(lab)}</div>' if lab else ''
    return f'<div class="cell option clickable">{l}<h3>{title}</h3><p>{text}</p><a class="btn" href="{href}">{btn}</a></div>'

REPO='https://github.com/3IVIS/buildaharness'
GET = ['git clone https://github.com/3IVIS/buildaharness', 'cd buildaharness', 'npm install']
BUILD = 'npm run build -w spec && npm run build:harness && npm run build:runtime && npm run build:app-node && npm run build -w packages/nodes && npm run build -w packages/app-generator && npm run build -w packages/project && npm run build -w packages/bah'
ALIAS = 'alias bah="node $(pwd)/packages/bah/dist/src/cli.js"'

def before_box(extra=''):
    return f"""<div class="note-box wz-before"><b>How this works.</b> The real Studio opens beside the steps and runs in your browser. There is nothing to install and no account. It is an early alpha. Steps marked <span class="wz-tag">No key needed</span> cost nothing; steps marked <span class="wz-tag wz-tag-key">Uses your model key</span> need your own key from Anthropic, OpenAI, OpenRouter or DeepSeek (you pay that provider; the key stays in the tab).{extra}</div>"""

# ----------------------------------------------------------------------------- BUILD
build_steps = [
 dict(title='Meet a finished app first', status='Alpha', key=False, studio='#run/doc-triage', cap='Set up and run · Document Intelligence',
  do=['In the Studio on the right, the <b>Set up and run Document Intelligence</b> window is open (to pick another app, use the app name at the top, then <b>Sample apps…</b>).', 'Read <b>What this app does</b>. Find the lists called <b>It can</b>, <b>It asks you first</b>, <b>What leaves this machine</b> and <b>It never</b>.'],
  see='Under <b>It asks you first</b>: <b>move</b> and <b>undo</b>, the two actions that change your files. Under <b>It never</b>: change a file without showing you first, and spend more than the cap you set.',
  learn='Before an app does anything, it tells you what it can do, what it will ask you about, and what leaves your machine. The things it asks about are exactly the things that change something. Reading is free; changing waits for your yes.'),
 dict(title='Run its tests, with no key', status='Alpha', key=False, studio='#run/support-triage', cap='Set up and run · Support Triage',
  do=['The <b>Set up and run Support Triage</b> window is open on the right.', 'Scroll down to <b>Cases</b> and click <b>Run all cases (5)</b>.'],
  see='<b>All 5 cases pass</b>, with a line for each case, such as <i>passes: 02-empty-folder.json</i>.',
  learn='A case is a short, scripted run of the app with a <b>pretend model</b>, so it costs nothing and needs no key. It checks that the app does what its design says. It cannot tell you whether a real model gives good answers. That comes later.'),
 dict(title='Say what you want', status='Alpha', key=True, studio='#build', cap='Build · Describe an app',
  note='<b>This step calls a model with your key</b>, up to three calls for one draft. Your key is held in memory for the Studio tab, not stored, and is sent only to the provider you pick. <a class="text-link" href="/keys">How keys are handled</a>.',
  do=['In the Studio, choose your provider, paste your key and click <b>Use for this tab</b>.', 'Under <b>What should it do?</b> type something concrete, for example: <i>Read the support emails in a folder and tell me which are urgent, with a one-line reason.</i>', 'Click <b>Draft a design</b>.'],
  see='A draft design with a plain-language summary: what the app can do, what it asks you first, and what leaves your machine. If the model had to leave a part out, it lists it. Nothing has been applied or run.',
  learn='A model drafts the design from ready-made parts, then a checker tests it and a repair loop fixes what it can. You review the result before anything is kept. The more concrete you are about what the app reads and what it may change, the better the draft.'),
 dict(title='Decide how careful it is', status='Alpha', key=True, studio='#build', cap='Describe an app · Safety level',
  do=['Under the draft, open the <b>Safety level</b> menu and try each of the three levels.', 'Pick <b>Ask only when it’s risky</b> and read what it shows.'],
  see='For each level, a line that says <b>This level changes the draft like this:</b> and the changes. The risky level lists what you give up and will not go on until you tick <b>I understand and choose this</b>.',
  learn='“Ask me first”, “Ask for big things” (the default) and “Ask only when it’s risky” move limits the app already has: its spending cap, whether small changes happen without asking, how long what it sends is held. <a class="text-link" href="/safety">The exact values</a>.'),
 dict(title='Open it and read the parts', status='Alpha', key=True, studio='#build', cap='Build → Design',
  do=['Click <b>Open in the design view to review and edit</b>. The window closes and your design is drawn on the canvas behind it.', 'Click <b>Settings</b> at the top and read the parts and settings.', 'Close it, click <b>Check</b> and open the <b>Export check</b> tab. Optional: click <b>Suggest 3 cases</b> to have a model propose test scenarios. You keep or drop each one.'],
  see='Your design drawn as one lane for each action, with a <b>Check</b> button at the top (it says <b>Check (N)</b> when the checker finds N problems) (or its messages if not). In <b>Settings</b>, the design as parts and settings. The export check lists the four frameworks it could be compiled to.',
  learn='This is the app laid out as what it is made of. A case you keep records what the app does today. It will catch a later change. It does not prove today’s behaviour is right. Only you can say that.'),
 dict(title='Run it, and approve what it changes', status='Alpha', key=True, studio='#run/support-triage', cap='Set up and run · Support Triage',
  note='<b>This step uses your key.</b> The Studio stops at the spending cap you set (the default is $0.50). The app changes only the Studio’s copy of your files, never a folder on your computer.',
  do=['The <b>Set up and run Support Triage</b> window is open on the right.', 'Paste your key under <b>Model</b> and click <b>Use for this tab</b>. Check the <b>Spending cap</b>.', 'Under <b>Documents</b>, add a few <code>.txt</code> files, for example short pretend customer emails.', 'Under <b>Run</b>, click <b>check</b>.'],
  see='The app reads your files, calls the model, and shows the result with a trace of what happened, how much it spent against your cap, and any question it asks you first. Where it asks, it shows exactly what it would change and waits for yes or no.',
  learn='The “ask first” list you read in step 1 is not a promise on a web page. It is how the app behaves. The Studio also keeps the trace, so you can check afterwards what happened and what it cost.'),
 dict(title='Keep it', status='Alpha', key=False, studio='#run/support-triage', cap='Set up and run · Project',
  do=['Scroll to <b>Project</b> and click <b>Export the project (.bah)</b>.', 'Optional: click <b>Keep this project here</b> to keep it in this browser.'],
  see='A file named like <b>support-triage.bah</b> in your downloads folder.',
  learn='A project is the app’s design and its test cases in one file. It holds your provider and cap, never your key and never your documents, so it is safe to send to someone. It opens in the Studio and with the <code>bah</code> program on a computer.'),
 dict(title='See your app as a map', status='Alpha', key=False, studio='#run/support-triage', cap='Set up and run → The app on the canvas',
  do=['In the <b>Set up and run Support Triage</b> window, scroll to <b>Project</b> and click <b>Open the design</b>.', 'Close the window if it is still open. The canvas behind it is your app. Click one of the boxes, for example <b>Judge</b>.'],
  see='One row for each thing the app can do, drawn as boxes: <b>Start</b>, the steps, <b>Finish</b>. Marks on the boxes say <b>Reads folder</b>, <b>Asks a model</b> or <b>Waits for your approval</b>, and above the rows: the <b>Spending cap</b> and the <b>Model providers</b>. Clicking a box opens a <b>Step</b> window with <b>About this step</b>, the controls that act there.',
  learn='This is the app as a map: where it reads, where it asks a model, and where it stops to ask you, with the safety controls drawn where they act. It is a first version in the design view. Pick an action and the flow canvas can open on that action’s flow, and put your edit back.'),
]
path_page('build','Alpha','Build an app <em>by describing it.</em>',
 'Describe what you want, decide what the app may do on its own, and try it. You click through a real Studio beside these steps, and each step shows you something about how a trustworthy AI app works.',
 before_box(), build_steps,
 '<div class="cell-grid cols-3">'+
 choice('See an app made this way','Aielia is an assistant built from the same parts. It asks before it sends email, changes files or runs commands.','https://myaielia.com','Try Aielia ↗','Available today')+
 choice('Use the Studio on its own','Open it full size and keep going.','/studio/','Open the Studio →','Alpha')+
 choice('Choose the steps yourself','Design is for developers: a design file, the canvas, or the parts in your own code.','/start/design','Start with Design →')+
 '</div>',
 '<p class="fine" style="margin-top:22px;">What it can and cannot do yet: <a class="text-link" href="/studio/about">About the Studio</a>. Stuck, or found something wrong? <a class="text-link" href="https://github.com/3IVIS/buildaharness/discussions">Ask in Discussions</a>.</p>',
 'Build an AI app by describing it, step by step, in a live Studio beside the instructions: draft an app from your words, choose a safety level, run it and approve what it changes. Alpha.')

# ----------------------------------------------------------------------------- DESIGN
design_steps = [
 dict(title='Read an app’s promises', status='Alpha', key=False, studio='#run/doc-triage', cap='Set up and run · Document Intelligence',
  do=['In the Studio, the <b>Set up and run Document Intelligence</b> window is open.', 'Read <b>It asks you first</b> and <b>What could go wrong</b>.'],
  see='Under <b>It asks you first</b>: <b>move</b> and <b>undo</b>. Under <b>What could go wrong</b>, each step: whether it changes something, whether it can be put back, whether it asks first, and how it fails.',
  learn='All of this is read from each part’s own description, not written by hand for the page. That is the idea behind the parts: each one says what it does, so a design can be checked and explained.'),
 dict(title='Run its cases in the tab', status='Alpha', key=False, studio='#run/support-triage', cap='Set up and run · Support Triage',
  do=['The <b>Set up and run Support Triage</b> window is open on the right.', 'Under <b>Cases</b>, click <b>Run all cases (5)</b>.'],
  see='<b>All 5 cases pass.</b>',
  learn='The design is compiled in the tab and run in a sandboxed worker with no network and a time limit, with a scripted model. Designs with hand-written code are refused in the tab. The sandbox is a guard, not a proof of containment.'),
 dict(title='Export it, then open it in the design view', status='Alpha', key=False, studio='#run/support-triage', cap='Set up and run · Project',
  do=['Click <b>Export the project (.bah)</b>.', 'Next to <b>Open a project</b>, choose the file you just downloaded.', 'Click <b>Open the design</b>. The window closes and the design is drawn on the canvas.', 'Click <b>Check</b> at the top, then <b>Run the cases on this design (5)</b>. Then open the <b>Export check</b> tab.'],
  see='The design drawn on the canvas, one lane for each action, and a <b>Check</b> button at the top. In <b>Check</b>: <b>All 5 cases pass</b> again, and in <b>Export check</b> the frameworks <b>langgraph, crewai, mastra and microsoft_agent_framework</b>.',
  learn='A <code>.bah</code> is one file holding the design, the cases and the settings. It never holds a key: every text file in it is scanned for key shapes, and a match refuses the whole project. <a class="text-link" href="'+REPO+'/blob/main/docs/platform/project-format.md">The format</a>.'),
 dict(title='Look through the parts', status='Alpha', key=False, studio='#design', cap='Design',
  do=['In the <b>Parts</b> list on the left, type <i>judge</i> in <b>Find a part</b>. Then try <i>list</i> and <i>report</i>.', 'Click <b>What each part does</b> under the list. It opens the <a class="text-link" href="/parts">Parts page</a> in a new tab, where you can search every part, for example <i>approval</i>, <i>undo</i> or <i>spend</i>.', 'Click <b>Settings</b> at the top and look at the design’s identity, model and settings.'],
  see='Only the matching parts stay in the list. The Parts page says, for each part, how many model calls it makes, whether it waits for approval and what it changes. The checker keeps showing <b>No problems</b> while the design holds together.',
  learn='The design is made of these parts, and the checker tells you at once if it no longer holds together. The canvas, in the next step, opens as a panel over this design and can edit one action of it at a time.'),
 dict(title='Change the app on the canvas', status='Alpha', key=False, studio='#start', cap='The app on the canvas',
  do=['Under <b>Action</b> at the top, choose <b>list</b>.', 'In the <b>Parts</b> list on the left, press <b>judgeBatch</b>. (You can also drag a part onto a lane.)', 'Read the line under the canvas, then click <b>Check</b> at the top.', 'On the problem click <b>Open this step</b>. Under <b>Setting: judgement</b> choose <b>needs_action</b>.'],
  see='A new step at the end of the <b>list</b> action, and a line such as <i>Added judge_batch (judgeBatch) to the end of “list”</i>. The <b>Check</b> button now reads <b>Check (1)</b>, and the <b>Check</b> window says in plain words what is missing: a judgement. After you choose it, the button goes back to plain <b>Check</b>, which means no problems. In the step window, <b>It takes</b> shows where the step gets its input; the part you added was connected for you.',
  learn='The design is a line of steps for each action. Adding a step changes the design, and the checker runs again at once, so you see straight away when a change breaks something. Nothing here is saved until you save it from the app menu.'),
 dict(title='Open a flow in the flow editor', status='Alpha', key=False, studio='#canvas', cap='Design · Flow editor',
  do=['Download the sample flow below. It is a content-moderation flow that sends high-risk items to a person.', 'In the Studio, click <b>Open a flow file</b>, choose the file and click <b>Load flow</b>.', 'Click <b>Check</b>. Then drag a box to move it, or drag a box from the list on the left onto the canvas.', 'Click <b>Save as a file</b> to keep your version.'],
  files=[('Sample flow','/start/sample-flow.json')],
  see='A map of six boxes joined by arrows: incoming content, classify severity, route by severity, a <b>Human review</b> box for high severity, a generated response for low and medium, and the result. After <b>Check</b>: <b>No problems</b>.',
  learn='The flow editor is the visual way to design one flow: one box for each step, arrows for the order. The <b>Human review</b> box is where the flow stops to ask a person. It edits flows in the browser and keeps your work here; running a flow needs a server and is not part of the Studio. A flow opened this way does not change a design. To edit a design’s action, pick the action in Settings and choose <b>Edit this action’s flow in the flow editor</b>.'),
 dict(title='Generate real code from a design', status='Available today', key=False, pane='studio', studio='#design', cap='Design',
  do=['Follow the generator guide: write a design file, run the generator and get a standalone TypeScript project.', 'Run its tests.'],
  see='A project you can read, with its own tests, that runs on a scripted model with no network and no key.',
  learn='The generated project is plain code that you own. These packages are a public alpha (0.x), so pin a version: a minor release can change behaviour. <a class="text-link" href="/build#generate">Open the generator guide →</a>'),
 dict(title='Take it to your own machine with bah', status='Alpha', key=False, studio='#run/support-triage', cap='Set up and run · Project',
  do=['The same project runs from a terminal with the <code>bah</code> program: inspect it, run its cases, change its safety level, compare versions, and measure it with a real model.', 'It is not published yet, so for now it is built from the repository (<a class="text-link" href="/install-bah">an installer is coming</a>). Open the box below for the commands, and run them in a terminal.'],
  dev_title='Show the commands', 
  dev=[('Get the code and build it.', GET+[BUILD]), ('Make a shortcut called <code>bah</code> for this terminal and check your machine. You should see a list of <b>ok</b> lines.', [ALIAS, 'bah doctor']), ('Look inside the project you exported, then run its cases. You should see <b>Cases: 5</b> and <b>All 5 cases pass.</b>', ['bah inspect ~/Downloads/support-triage.bah', 'bah test ~/Downloads/support-triage.bah']), ('Unpack it, change <code>"safetyLevel": "ask_big"</code> to <code>"ask_first"</code> in <code>my-triage/project.json</code>, pack it and compare. You should see <b>5 cases: 0 newly failing, 0 newly passing, 5 unchanged</b>.', ['bah unpack ~/Downloads/support-triage.bah my-triage', 'bah pack my-triage --out stricter.bah', 'bah compare ~/Downloads/support-triage.bah stricter.bah']), ('Optional, uses a real model and costs money (stops at your limit): run the cases several times and see how often it agrees with the recorded answers, with its uncertainty. Our first measurement was 15 runs and cost about two cents; it is a small sample, not a reliability figure.', ['bah measure ~/Downloads/support-triage.bah --runs 3 --max-cost 0.50'])],
  see='', 
  learn='This is the same code the Studio ran: the place that runs the project changes, the behaviour does not. A safety level is only data in the project, and compare shows what a change does to the cases. <a class="text-link" href="'+REPO+'/blob/main/docs/platform/bah.md">The bah guide</a>.'),
 dict(title='Run it always on', status='Coming',
  do='Run the app on a schedule or while your computer is off, with managed secrets.',
  learn='This is a hosted runtime. It will be the first paid part, and there is no price or date yet. Today you run the project yourself.'),
]
path_page('design','Available today','Design an app <em>yourself.</em>',
 'Choose the steps, tools and limits. You open a real app in the live Studio, run its tests, export it and read how it is built. Developers get the command-line path at the end.',
 before_box(), design_steps,
 '<div class="cell-grid cols-3">'+
 choice('Draw your flows on the canvas','The canvas is a map of your app: place the steps, connect them, and compile them to LangGraph, CrewAI, Mastra or Microsoft Agent Framework. Support is partial; the canvas shows where.','/canvas','Open the canvas guide →','Available today')+
 choice('Use the parts in your code','Install the library and add approval, undo and a spending cap to what you already have, in five steps.','/build#build-it','Build one in five steps →','Available today')+
 choice('Put limits in front of an agent','Already have an agent? Put approval, a spending limit and an audit record in front of its tool calls.','/start/import','Start with Import →','Alpha')+
 '</div>',
 '<p class="fine" style="margin-top:22px;">All of this is a public alpha: the packages are 0.x and will change. <a class="text-link" href="/libraries">All libraries</a> · <a class="text-link" href="/parts">All parts</a></p>',
 'Design an AI app yourself in a live Studio beside the instructions: run its tests, export a project, open it in the design view and read how it is built. For developers.')

# ----------------------------------------------------------------------------- IMPORT
POL = '{ "default": "deny", "tools": { "read_file": "allow" }, "capUsd": 1 }'
POL2 = '{ "default": "deny", "tools": { "read_file": "allow" }, "capUsd": 1, "callCostUsd": { "read_file": 0.4 }, "maxCalls": 2 }'
CALL = 'curl -s -X POST http://127.0.0.1:8123/v1/tool-calls -H "Authorization: Bearer $TOKEN" -H "content-type: application/json" -d \'{"agent":"demo","tool":"%s","input":{}}\''
import_steps = [
 dict(title='Write the rules', status='Alpha', key=False, pane='gw', cap='Practice gateway',
  do=['In the practice gateway on the right, set <b>read_file</b> to <b>allow</b> and <b>run_shell</b> to <b>deny</b>.', 'Leave the <b>Default</b> on <b>deny</b>.'],
  see='Two rules and a default. Nothing has run yet.',
  learn='The policy is plain data. <b>Default: deny</b> means anything you did not list is refused. A tool can be <b>allow</b>, <b>deny</b> or <b>ask</b>; with <b>ask</b> the gateway waits for you. Starting from deny is the safe way round.'),
 dict(title='Let an agent try', status='Alpha', key=False, pane='gw', cap='Practice gateway',
  do=['Press <b>read_file</b>, then <b>run_shell</b>, then <b>write_file</b>, as if you were the agent.', 'Read the record at the bottom after each press.'],
  see='<b>read_file</b> is allowed (<i>the policy allows this tool</i>). <b>run_shell</b> is denied (<i>the policy denies this tool</i>). <b>write_file</b> is denied too, because you did not list it and the default is deny.',
  learn='An agent, or a thin wrapper around its tools, asks before each tool call and does what the answer says. Nothing here depends on how the agent was built. The gateway only knows the question and the rules.'),
 dict(title='Make it ask you', status='Alpha', key=False, pane='gw', cap='Practice gateway',
  do=['Set <b>write_file</b> to <b>ask</b>.', 'Press <b>write_file</b>. A question appears.', 'Press <b>Deny</b>. Then press <b>write_file</b> again and press <b>Allow</b>.'],
  see='The first time the record says <b>deny</b> with <i>declined by the person</i>. The second time <b>allow</b> with <i>you approved it</i>.',
  learn='Approval is the middle path between always and never. The real gateway asks at your terminal. If it cannot ask (no terminal to ask on), the call is denied, never allowed by default.'),
 dict(title='Add a limit, and hit it', status='Alpha', key=False, pane='gw', cap='Practice gateway',
  do=['Set <b>Most calls allowed</b> to <b>2</b>.', 'Press <b>read_file</b> three times.'],
  see='The first two are <b>allow</b>. The third is <b>deny</b> with <i>the limit of 2 calls is reached</i>. Try the cap too: set <b>Assumed cost</b> to 0.4 and watch the spend counter against the $1 cap.',
  learn='A tool call says nothing about money, so the cost here is <b>your estimate</b> for each call, not a measurement. The limit works anyway: once the total would pass the cap, or the number of calls is reached, the next call is refused before it runs.'),
 dict(title='Read a real audit file', status='Alpha', key=False, studio='#audit', cap='Gateway audit',
  do=['Download the sample audit file below. It was written by the real gateway.', 'In the Studio, click <b>Open an audit file</b> and choose it.'],
  files=[('Sample audit file','/start/sample-audit.jsonl')],
  see='<b>3 calls: 2 allowed, 1 denied.</b> A table for each tool, and every call with its reason, ending in <i>the limit of 2 calls is reached</i>.',
  learn='A record is what lets you trust an agent over time, not just on the first day. The file is read in your tab and sent nowhere. An input that looks like it holds a secret is left out of the record entirely.'),
 dict(title='Run the real gateway', status='Alpha', key=False, pane='gw', cap='Practice gateway',
  note='<b>This step needs a terminal, and for the last part an agent and a tool server of your own.</b> We tried it with Claude Code and a small MCP server, set up by its author. Whether a stranger can do it in under an hour is not yet measured.',
  do=['Everything you just did runs as a small program on your own computer, <code>bah gateway</code>. In front of an agent it puts the same rules, limits and record. It is not published yet, so it is built from the repository.', 'Open the box below for the commands.'],
  dev_title='Show the commands',
  dev=[('Get the code, build it and check your machine (see step 8 of the Design walkthrough for what you should see).', GET+[BUILD, ALIAS, 'bah doctor']), ('Write a policy and start the gateway. It prints a bearer token.', ["echo '"+POL+"' > policy.json", 'bah gateway --policy policy.json --audit audit.jsonl --port 8123']), ('In a second terminal, ask it like an agent: one allow, one deny.', ['export TOKEN=paste-your-token-here', CALL % 'read_file', CALL % 'run_shell']), ('Add the call limit from step 4. The running gateway does not reload the file: in the first terminal press Ctrl+C, then start it again. It prints a new token.', ["echo '"+POL2+"' > policy.json", 'bah gateway --policy policy.json --audit audit.jsonl --port 8123']), ('In the second terminal, set the new token, ask three times and read the record. The third answer is <b>deny</b>: the limit of 2 calls is reached.', ['export TOKEN=paste-the-new-token-here', CALL % 'read_file', CALL % 'read_file', CALL % 'read_file', 'cat audit.jsonl']), ('In front of an MCP server, so a real agent’s tool calls pass through. Put the full path to <code>bah</code> in the agent’s MCP configuration. A call the policy denies never reaches your server, and with no terminal to ask on, an “ask” is a deny.', ['node /full/path/to/buildaharness/packages/bah/dist/src/cli.js gateway mcp --policy policy.json --audit audit.jsonl -- npx your-mcp-server'])],
  learn='<b>What this is not:</b> it governs only the calls routed through it. It cannot see what the agent does some other way, and it cannot undo anything. A gateway that cannot be reached denies the call, because here the gateway is the control. Python wrapper and full details: <a class="text-link" href="'+REPO+'/blob/main/docs/platform/gateway.md">the gateway guide</a>.'),
 dict(title='Import an agent from its code', status='Coming',
  do='Point the Studio at an existing agent, say which tools it uses, and have limits, a safety level and tests set up for it.',
  learn='Putting limits on an agent’s tools is more dependable than reading its code. The gateway above is that idea by hand. Doing it for you, from the agent itself, is being built, and it will stay narrow: we will govern tools, not instrument any agent’s code.'),
]
path_page('import','Alpha','Import an agent <em>you already have.</em>',
 'Put your approval, a spending limit and a record of every action in front of an agent you built somewhere else. You set the rules, play the agent, and read the record, right on this page.',
 '<div class="note-box wz-before"><b>How this works.</b> A practice gateway sits beside the steps and follows the same rules as the real one, so you can try it without installing anything. It sends nothing anywhere. The last steps show the real thing, which runs on your own computer.</div>', import_steps,
 '<div class="cell-grid cols-3">'+
 choice('Read the gateway guide','Policy, approval, limits, the MCP and Python forms, and what was tried.',REPO+'/blob/main/docs/platform/gateway.md','Read the guide ↗','Alpha')+
 choice('Build an app with the limits built in','Instead of limiting an agent from outside, design one that asks first from the start.','/start/build','Start with Build →','Alpha')+
 choice('Read the limits','The gateway governs the calls that pass through it. Nothing else.','https://github.com/3IVIS/buildaharness/blob/main/docs/threat-model.md','Read the threat model ↗')+
 '</div>',
 '',
 'Put approval, a spending limit and an audit record in front of an existing AI agent: set the rules, play the agent in a practice gateway on the page, and read the record. Alpha.', gw=True)


# ============================================================ status pages (Studio, safety, telemetry, keys)
def info_page(path, eyebrow, h1, sub, lede, sections, desc, canonical_path):
    body = f"""
<section class="hero page-hero">
  <div class="wrap">
    <div class="eyebrow">{eyebrow}</div>
    <h1>{h1}</h1>
    <p class="hero-sub">{sub}</p>
    <p class="lede">{lede}</p>
    <p class="crumb"><a class="text-link" href="/studio/about">About the Studio</a> · <a class="text-link" href="/safety">Safety levels</a> · <a class="text-link" href="/keys">Keys</a></p>
  </div>
</section>
{sections}
"""
    page(path, h1.replace('<em>','').replace('</em>','')+' | Build A Harness', desc, 'https://buildaharness.com/'+canonical_path, 'building', body)

def rows(items):
    return ''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a,b in items)

info_page('studio/about.html','THE STUDIO · ALPHA','The <em>Studio.</em>',
 'Describe, design, run, compare and keep an AI app, in your browser.',
 f'{st("Alpha")} It opens in your browser, with no account and nothing to install. It is early and rough, and it is not a finished product. <a class="btn" style="margin-left:10px" href="/studio/">Open the Studio →</a>',
 f"""
<section class="section" id="today">
  <div class="wrap">
    <div class="section-eyebrow">WHAT YOU CAN DO TODAY</div>
    <h2>Build, run, <em>improve.</em></h2>
    <div class="table-wrap"><table class="plain-table">
      <thead><tr><th>You want to</th><th>What happens</th></tr></thead>
      <tbody>{rows([
       ('Describe an app in words','A model drafts a design from ready-made parts. A checker and a repair loop vet it. A plain summary says what it can do, what it asks first and what leaves your machine, and lists any part the model had to leave out. Nothing is applied or run until you say so. Uses your own key.'),
       ('Choose how careful it is','Three <a class="text-link" href="/safety">safety levels</a>. “Ask for big things” is the default. The least careful level needs an explicit tick.'),
       ('Read or edit a design','The design as parts and settings, with the checker’s messages.'),
       ('Start from a template','Three ship: Document Intelligence, Note Check and Support Triage.'),
       ('Run an app in the tab','With your own key. You approve every change it wants to make. It changes the tab’s copy of your files, never your folder. You see the trace and the spend against your cap.'),
       ('See what could go wrong','Step by step, read from each part’s own description: what it changes, whether it asks first, how it fails.'),
       ('Run its cases','Scripted runs with a pretend model, in a sandboxed worker with no network. No key.'),
       ('Compare two versions','The first version’s cases run on both. You see which a change breaks or fixes.'),
       ('Get more cases','A model proposes scenarios. You keep or drop each one.'),
       ('Keep and share a project','Keep it in this browser, export it as one <code>.bah</code> file, open it again, or open one from a link. It never holds a key or your documents.'),
       ('Read a gateway’s audit file','The <a class="text-link" href="/start/import">gateway</a> writes it; the Studio reads it from your disk and sends it nowhere.'),
      ])}</tbody>
    </table></div>
    <div class="cta-row"><a class="btn" href="/start/build">Try it: the Build walkthrough →</a><a class="btn btn-ghost" href="/start/design">The developer walkthrough →</a></div>
  </div>
</section>

<section class="section" id="canvases">
  <div class="wrap">
    <div class="section-eyebrow">TWO CANVASES</div>
    <h2>Two canvases, and <em>which one to use.</em></h2>
    <p class="lede">The Studio has two views that draw boxes, and there is a third, bigger canvas app that is not on this site. They do different jobs.</p>
    <div class="table-wrap"><table class="plain-table">
      <thead><tr><th>View</th><th>What it is</th></tr></thead>
      <tbody>{rows([
       ('The app view {st("Alpha")}','The Studio’s home screen. One app with several actions, each drawn as a lane of steps. Steps come from parts, and an action is a line of steps that can branch (if / else). It has limits, approvals and test cases, and it runs in your browser tab. It edits an app design file.'),
       ('The flow editor {st("Alpha")}','Open it from the app menu with “Open the flow editor…”. It edits one flow at a time, as a file. It cannot run or deploy here, because that needs a server. It is joined to the app view one action at a time: in Settings choose “Edit this action’s flow in the flow editor”, then “Put it back in the design”.'),
       ('The full canvas app {st("Available today")}','Has Run, Deploy and the rest, and needs a server. It is not on this website: it runs from the repository on your machine with Docker. <a class="text-link" href="/canvas">About the canvas</a>.'),
      ])}</tbody>
    </table></div>
    <h3 style="margin-top:28px">Which one do I use?</h3>
    <div class="table-wrap"><table class="plain-table">
      <thead><tr><th>You want to</th><th>Use</th></tr></thead>
      <tbody>{rows([
       ('Build or run a small app, with limits, approvals and cases','The app view'),
       ('Draw or edit one flow as a file','The flow editor'),
       ('Run or deploy a flow','The full canvas app'),
      ])}</tbody>
    </table></div>
  </div>
</section>

<section class="section" id="for-developers">
  <div class="wrap">
    <div class="section-eyebrow">FOR DEVELOPERS</div>
    <h2>The same parts, <em>in your own code.</em></h2>
    <p class="lede" style="max-width:62ch">The Studio is built from open-source parts for approval, undo and spending limits. Use them directly in your own project.</p>
    <div class="cta-row"><a class="btn" href="/build">Developer guide →</a><a class="btn btn-ghost" href="/libraries">Libraries</a><a class="btn btn-ghost" href="/parts">All parts</a><a class="btn btn-ghost" href="https://github.com/3IVIS/buildaharness/tree/main/docs">Documentation ↗</a></div>
  </div>
</section>

<section class="section alt" id="notyet">
  <div class="wrap">
    <div class="section-eyebrow">NOT BUILT YET</div>
    <h2>What it <em>cannot do yet.</em></h2>
    <ul class="plain-list">
      <li><b>No accounts, sharing or sync.</b> Projects live in your browser and in <code>.bah</code> files.</li>
      <li><b>The flow editor is joined to a design one action at a time.</b> You can open one action’s flow in the flow editor and put the edit back; a flow opened any other way does not change a design. Running a flow needs a server and is not part of the Studio. {st("Coming")}</li>
      <li><b>No chat view.</b> Chat-style apps’ cases run, but you cannot talk to one in the Studio, so there are no chat templates. {st("Coming")}</li>
      <li><b>Hand-written steps do not run in the tab.</b> The sandbox is a guard, not a proof of containment.</li>
      <li><b>Not tried by hand in Safari</b>, and only Anthropic’s path has been tried live. OpenAI, OpenRouter and DeepSeek are built and tested with fake clients only.</li>
      <li><b>Small samples.</b> Measurements say so, and no reliability figure is claimed for any app.</li>
    </ul>
    <p class="fine">The engineering page, with how each part was checked: <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/docs/platform/README.md">docs/platform</a>.</p>
  </div>
</section>""",
 'The Build A Harness Studio: describe, design, run, compare and keep an AI app in your browser. Alpha: opens in your browser, no account.','studio/about')

info_page('safety.html','SAFETY LEVELS · ALPHA','Three safety <em>levels.</em>',
 'Choose how much the app may do without asking.',
 f'{st("Alpha")} You choose a level in the Studio’s “Describe an app” view, and it is saved in the project. A level only moves limits the app already has. It does not add a new mechanism.',
 f"""
<section class="section" id="levels">
  <div class="wrap">
    <div class="table-wrap"><table class="plain-table">
      <thead><tr><th>Level</th><th>In plain words</th><th>The values</th></tr></thead>
      <tbody>
        <tr><td><b>Ask me first</b></td><td>The app asks before it changes anything, holds anything it sends for a short moment, handles only a few things at once, and stops early if it is spending money.</td><td>Switches that let a single change happen without asking: off. Spending cap: no higher than $0.25. What it sends is held at least 30 seconds. At most 20 messages in one request.</td></tr>
        <tr><td><b>Ask for big things</b> (default)</td><td>The app asks before anything big or hard to undo, and stops when it has spent the amount you set. The standard way to use an app.</td><td>Everything as the app was made. Spending cap: the one you set, or $1 if there is none.</td></tr>
        <tr><td><b>Ask only when it’s risky</b></td><td>The app does small, easy-to-undo things on its own and asks only when something could cause real trouble. You turn this on yourself.</td><td>Single changes happen without asking, only where a person may switch that on. Spending cap: at least $2. Shown with the risks below, and needs a tick.</td></tr>
      </tbody>
    </table></div>
    <div class="note-box"><b>What you give up at “Ask only when it’s risky”.</b> Small changes happen without asking you first; each is still written down and can be put back, but you see it afterwards. The app may spend more before it stops. A mistake in one small step can repeat many times before you notice. Big or hard-to-undo things, such as sending messages, deleting or running commands, still ask you, but this level does not make that check stricter.</div>
    <p>Try it: step 4 of the <a class="text-link" href="/start/build#step4">Build walkthrough</a>, or change <code class="inline-code">safetyLevel</code> in a project’s <code class="inline-code">project.json</code> in step 8 of the <a class="text-link" href="/start/design#step8">Design walkthrough</a>. The building blocks underneath are separate <a class="text-link" href="/libraries">parts you can use</a>. {st('Available today')}</p>
    <div class="note-box"><b>Cost.</b> You always pay your own model provider. We do not sell model calls.</div>
  </div>
</section>""",
 'The three safety levels in the Build A Harness Studio: Ask me first, Ask for big things and Ask only when it is risky, with the exact values each one sets. Alpha.','safety')

info_page('telemetry.html','USAGE COUNTS · ALPHA','Usage counts: <em>off unless you say so.</em>',
 'What the Studio can count, and what it never does.',
 f'{st("Alpha")} Counting is off. If you tick a box in the Studio it keeps simple counts on your own device. Nothing is sent to us or anyone else.',
 f"""
<section class="section" id="rules">
  <div class="wrap">
    <ul class="plain-list">
      <li><b>Off by default.</b> The Studio counts nothing until you tick <b>Keep simple counts on this device</b> on the Run page.</li>
      <li><b>Counters only.</b> A count is a name, such as “run finished” or “project exported”, with the name of the template. Never a document, a key, an answer or the text of a prompt.</li>
      <li><b>Kept on your device.</b> Clearing your browser’s site data removes them.</li>
      <li><b>Nothing is sent anywhere today.</b> There is no server for it.</li>
    </ul>
    <div class="note-box"><b>Not built yet.</b> {st('Coming')} Sending counts to us so we can see what people use. If we build it, it will be opt-in, counters only, and every counter will be listed on this page with what it is for.</div>
    <p class="fine">This website’s own cookies are covered in the <a class="text-link" href="/privacy.html">privacy policy</a>.</p>
  </div>
</section>""",
 'How usage counts work in the Build A Harness Studio: off by default, counters only, kept on your device, nothing sent. Alpha.','telemetry')

info_page('keys.html','SECURITY AND KEYS · ALPHA','Your model key, <em>and where it lives.</em>',
 'Where a key goes in the Studio and in bah, and where it never goes.',
 f'{st("Alpha")} This describes what the Studio and <code class="inline-code">bah</code> do today when you use the Studio in your browser or run bah from the repository.',
 f"""
<section class="section" id="keys">
  <div class="wrap">
    <div class="table-wrap"><table class="plain-table">
      <thead><tr><th>Where</th><th>What happens to your key</th></tr></thead>
      <tbody>{rows([
       ('In the Studio','Held in memory for the tab until you close it, and sent only to the model provider you chose. It is not stored, and it is never put in the address. The Studio’s “Model key” link opens a window to add it.'),
       ('In <code>bah</code>','Read from your environment (<code>ANTHROPIC_API_KEY</code> and the like). Never printed or written. If one is missing, the command says which variable, never a value. <code>bah measure</code> can also use the <code>claude</code> command and your own login, with no key at all.'),
       ('In a project (<code>.bah</code>)','Never. The project holds a model name and a spending cap, not a key. Every text file in it is scanned for key shapes, and a match refuses the whole project and names the file and the kind of secret, never the secret.'),
       ('In the gateway’s audit file','An input that looks like it holds a secret is left out entirely.'),
      ])}</tbody>
    </table></div>
    <div class="note-box"><b>Not built yet.</b> {st('Coming')} Remembering a key on your device (opt-in, with a plain warning), keeping it in your operating system’s keychain, and pointing the Studio at a proxy you run so the key never reaches the browser.</div>
    <div class="note-box"><b>Honest limits.</b> A key held in a browser tab is exposed to anything that runs in that page. That is why it is held for the tab only. Marking outside text as data lowers the risk of a hijacked app and does not remove it. The full list is in the <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/docs/threat-model.md">threat model</a>.</div>
    <p class="fine">To report a security problem, see <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/SECURITY.md">SECURITY.md</a>. Your prompts go to the model provider whose key you use, under their terms.</p>
  </div>
</section>
<section class="section alt" id="get-a-key">
  <div class="wrap">
    <div class="section-eyebrow">GET A KEY</div>
    <h2>Step-by-step guides, <em>by provider.</em></h2>
    <div class="cell-grid cols-2">{''.join(f'<div class="cell"><h3><a href="/get-a-key/{g["slug"]}">{g["name"]}</a></h3><p>{g["blurb"]}</p></div>' for g in KEY_GUIDES)}</div>
    <p class="fine">Already have one? <a class="text-link" href="/studio/#key">Add your key in the Studio</a>.</p>
  </div>
</section>
""",
 'How the Build A Harness Studio and bah handle your model key today: held for the tab only in the Studio, read from the environment in bah, never inside a project. Alpha.','keys')

for g in KEY_GUIDES:
    li=''.join(f'<li>{x}</li>' for x in g['steps'])
    safe=''
    if g.get('safety'):
        sf=g['safety']; safe=f'<h3 style="margin-top:28px">{sf["title"]}</h3><ol class="plain-list">'+''.join(f'<li>{x}</li>' for x in sf['steps'])+f'</ol><p class="fine"><a class="text-link" href="{sf["url"]}" rel="noopener">{sf["label"]} ↗</a></p>'
    else:
        safe='<h3 style="margin-top:28px">Keep spending in check</h3><p>Add only a few dollars of credit at a time: usage comes out of what you added. The Studio also stops at the spending cap you set in its model window (the default is $0.50).</p>'
    others=' · '.join(f'<a class="text-link" href="/get-a-key/{o["slug"]}">{o["name"]}</a>' for o in KEY_GUIDES if o['slug']!=g['slug'])
    info_page(f'get-a-key/{g["slug"]}.html','GET A KEY · '+g['name'].upper(),f'Get {"an" if g["name"][0] in "AEIO" else "a"} {g["name"]} <em>key.</em>',g['blurb'],
     'Four short steps, from no account to a key you can paste into the Studio.',
     f"""
<section class="section" id="steps">
  <div class="wrap">
    <h3>Steps</h3>
    <ol class="plain-list">{li}<li>Open the Studio’s <a class="text-link" href="/studio/#key">Model key</a> window, choose {g["name"]}, paste the key and click <b>Use for this tab</b>. A {g["name"]} key starts with <code>{g["prefix"]}</code>.</li></ol>
    <p class="fine"><a class="btn" href="{g["url"]}" rel="noopener">Open {g["label"]} ↗</a> <a class="btn btn-ghost" href="/studio/#key">Add your key in the Studio →</a></p>
    {safe}
    <div class="note-box"><b>Where your key goes.</b> {KEY_NOTE_ALPHA} <a class="text-link" href="/keys">The full story</a>.</div>
    <p class="fine">Other providers: {others}</p>
  </div>
</section>""",
     f'How to get a {g["name"]} API key and paste it into the Build A Harness Studio, step by step, with spending limits.',f'get-a-key/{g["slug"]}')

# ============================================================ install bah (coming soon until a release exists)
# Flip to True only when the Buildaharness session says the first release is out (bah/install.sh and bah/latest.json exist).
# Those two files are published by the product repo's workflows: do not create or edit them here.
BAH_RELEASED = False
_cmd_block = install('curl -fsSL https://buildaharness.com/bah/install.sh | sh') if BAH_RELEASED else '<p class="fine"><b>The install command will appear here when the first release is out.</b> Until then there is nothing to install: <code class="inline-code">bah</code> can only be built from the repository (see the Design walkthrough).</p>'
info_page('install-bah.html','BAH · '+('INSTALL ON A MAC' if BAH_RELEASED else 'COMING SOON'),'Install <em>bah</em> on a Mac.',
 'The program that runs your projects on your own computer.',
 (st('Alpha') if BAH_RELEASED else st('Coming'))+(' It installs with one command.' if BAH_RELEASED else ' There is no installer yet. This page says what it will be, so you know what to expect.'),
 f"""
<section class="section" id="install">
  <div class="wrap">
    <div class="section-eyebrow">ONE COMMAND</div>
    <h2>What the install <em>will do.</em></h2>
    {_cmd_block}
    <ul class="plain-list">
      <li><b>Where it goes.</b> It puts <code class="inline-code">bah</code> in <code class="inline-code">~/.local/bin/bah</code>.</li>
      <li><b>Checked before it runs.</b> The script reads a small file that says which version is current, and checks the download against its published sha256 fingerprint. It never overwrites a file that is not <code class="inline-code">bah</code> unless you add <code class="inline-code">--force</code>.</li>
      <li><b>Afterwards.</b> <code class="inline-code">bah doctor</code> checks your machine. <code class="inline-code">bah update</code> updates it.</li>
    </ul>
    <div class="note-box"><b>Macs only for now.</b> Apple silicon and Intel. There is no Linux or Windows program yet. The program is not signed, so macOS will warn the first time you open it. Right-click it and choose Open, or run <code class="inline-code">xattr -d com.apple.quarantine ~/.local/bin/bah</code>. We will say here when it is signed.</div>
  </div>
</section>
<section class="section alt" id="commands">
  <div class="wrap">
    <div class="section-eyebrow">WHAT IT DOES</div>
    <h2>The commands, <em>in plain words.</em></h2>
    <div class="table-wrap"><table class="plain-table">
      <thead><tr><th>Command</th><th>What it does</th></tr></thead>
      <tbody>{rows([
       ('<code>bah inspect</code>','Says what a project is, what it asks first and where it can run. Runs nothing.'),
       ('<code>bah test</code>','Runs a project’s cases with a pretend model: no key, no network.'),
       ('<code>bah run</code>','Runs the app on your own folders. Your key comes from your environment and approvals are asked in the terminal.'),
       ('<code>bah compare</code>','Runs the first project’s cases on two versions and says which a change breaks or fixes.'),
       ('<code>bah measure</code>','Runs the cases several times with a real model and reports how often it agrees with the recorded answers, with its uncertainty.'),
       ('<code>bah pack</code> and <code>bah unpack</code>','Turn a project folder into one <code>.bah</code> file, and back.'),
       ('<code>bah gateway</code>','Puts approval, a spending limit and an audit record in front of an agent you already have.'),
       ('<code>bah doctor</code> and <code>bah update</code>','Check the machine, and update <code>bah</code>.'),
      ])}</tbody>
    </table></div>
    <p>The full guide: <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/docs/platform/bah.md">docs/platform/bah.md</a>. To try the same project without installing anything, <a class="text-link" href="/studio/">open the Studio</a>.</p>
  </div>
</section>""",
 'How to install bah, the Build A Harness command-line program for your own machine, on a Mac. Coming soon: there is no release yet.','install-bah')

# ============================================================ integration guides (/integrations/*)
# The commands and code come from examples/approval in the product repo: run them again when a version changes.
def code(title, text):
    return f'<div class="code-card" style="min-width:0;margin-top:14px"><div class="code-bar">{esc(title)}</div><pre><code>{{% raw %}}{html.escape(text.strip(chr(10)), quote=False)}{{% endraw %}}</code></pre></div>'

GUIDES = [('ai-sdk','Vercel AI SDK'),('langgraph','LangGraph.js'),('mastra','Mastra'),('mcp','MCP servers')]

def guide(slug, name, folder, sub, alone, what, blocks, output, limits, lab='Available today'):
    others = ' · '.join(f'<a class="text-link" href="/integrations/{s}">{n}</a>' for s,n in GUIDES if s != slug)
    body = f"""
<section class="hero page-hero">
  <div class="wrap">
    <div class="eyebrow">INTEGRATION GUIDE</div>
    <h1>Approval for <em>{name}.</em></h1>
    <p class="hero-sub">{sub}</p>
    <p class="lede">{st(lab)} Public alpha, Apache 2.0. The example runs without an API key.</p>
    <p class="crumb">Other guides: {others}</p>
  </div>
</section>
<section class="section" id="why">
  <div class="wrap">
    <h2>What it <em>adds.</em></h2>
    <p>{alone}</p>
    <p>{what}</p>
  </div>
</section>
<section class="section alt" id="use">
  <div class="wrap">
    <h2>How to <em>use it.</em></h2>
    {blocks}
    {code('what it prints', output)}
    <p class="fine">{'The same steps without the adapter' if slug == 'ai-sdk' else 'Full source'}: <a class="text-link" href="{REPO}/tree/main/examples/approval/{folder}">examples/approval/{folder}</a>.</p>
  </div>
</section>
<section class="section" id="limits">
  <div class="wrap">
    <h2>What it does not <em>protect against.</em></h2>
    <ul class="plain-list">{''.join(f'<li>{x}</li>' for x in limits)}
      <li>Nothing checks who is approving. Authentication and authorisation are yours.</li>
      <li>There is a gap between the last check and the write. If others can write too, make the write itself conditional, for example on a version column.</li>
      <li>The examples keep everything in memory, so held actions are gone after a restart.</li>
    </ul>
    <p>Questions or a problem: <a class="text-link" href="{REPO}/issues">open an issue</a>.</p>
  </div>
</section>"""
    page(f'integrations/{slug}.html', f'Approval for {name}: refuse when the facts change | Build A Harness',
         f'Add human approval to {name} that is refused if the state behind the request changed while the person was deciding. Open-source TypeScript, runnable example, no API key.',
         f'https://buildaharness.com/integrations/{slug}', 'libraries', body)

def run_it(folder):
    return code('run the example', f"""git clone https://github.com/3IVIS/buildaharness
cd buildaharness/examples/approval/{folder}
npm install && npm start""")

guide('ai-sdk','the Vercel AI SDK','ai-sdk',
 'Keep the SDK’s own approval flow, and refuse a yes that no longer fits the facts.',
 'AI SDK 7 can pause a tool with <code class="inline-code">toolApproval</code>, and can sign the request so that the tool name, call id and input cannot be swapped. It cannot know which of your data the answer depended on. If an order is refunded elsewhere while the person decides, the approved refund still runs.',
 'This adapter holds the action when the request is shown, together with the state it was shown against, and runs it once only if that state still holds. A tool inside a subagent that nobody was asked about is refused too. A second middleware starts no model call once a spending cap is reached, for <code class="inline-code">generateText</code> and <code class="inline-code">streamText</code>.',
 code('install', 'npm install @buildaharness/runtime ai zod') + code('approval.mjs', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ai-sdk-example.mjs')).read())
 + '<p>To cap spending, wrap your model:</p>' + code('spending cap', """
import { wrapLanguageModel } from 'ai'
import { createCapMeter, createMemorySettingsStore } from '@buildaharness/runtime'
import { spendCap } from '@buildaharness/runtime/ai-sdk'

const meter = await createCapMeter(createMemorySettingsStore(), { backend: 'anthropic', model: 'claude-sonnet-5-6' })
const capped = wrapLanguageModel({ model, middleware: spendCap({ meter, getCapUsd: () => 1 }) })"""),
 """Asked: Refund 10 (already refunded: 0)
Meanwhile 85 was refunded elsewhere.
Answer: {"status":"refused","reason":"changed"}
Refunded: 85""",
 ['Whoever can send the approval response can approve. Do not accept it from a client you have not authenticated.',
  'The spending cap is checked before a call starts, so calls already running can pass it. The figure is an estimate from a price table, and a stream abandoned before its end is not counted.',
  'Needs <code class="inline-code">@buildaharness/runtime</code> 0.6.2 or later and AI SDK 7.'])

guide('langgraph','LangGraph.js','langgraph',
 'Pause with interrupt(), and apply the change only if the record is still the one that was shown.',
 'LangGraph.js can pause a graph with <code class="inline-code">interrupt()</code> and resume it with an answer. What the record looked like at the time is up to you: if it changes while the graph waits, the approved write still runs.',
 'Here one node holds the action and its preview, and the next waits. On a yes, the action runs once if nothing behind it changed. If something did, the graph pauses again with a new preview. The change also goes through a log, so it can be undone.',
 run_it('langgraph'),
 """1. Action held
   shown: c1: email old@example.com -> new@example.com
   email still: old@example.com
2. Approval applies it once
   result: applied | email now: new@example.com
   same approval again: refused unknown
3. Undo the applied change
   restored: c1 | email now: old@example.com | plan kept: free
4. A changed state is refused
   shown: c2: email second@example.com -> third@example.com
   meanwhile plan -> enterprise (the summary would read the same)
   result: refused changed | email still: second@example.com
   the graph is paused again with a new fingerprint: true
   person says no: rejected""",
 ['Whoever can resume the thread can approve. Do not let a model build the resume value.',
  'With a durable checkpointer you also need a durable approval store, or a resumed thread finds nothing and is refused.',
  'Undo does not overwrite an item that changed after the action: it reports a conflict and leaves it.'])

guide('mastra','Mastra','mastra',
 'Suspend the tool with a preview, and resume it only for what was shown.',
 'Mastra’s own approval can be bound to the tool name and its arguments, as its guide shows. The data those arguments point at can still change: a project’s files can be replaced before an approved delete.',
 'Here the tool holds the action and calls <code class="inline-code">suspend()</code> with the preview. Resuming runs it once, and only if the state it was previewed against is the same. It uses <code class="inline-code">suspend()</code> rather than <code class="inline-code">requireApproval</code>, because the preview has to exist before the person decides.',
 run_it('mastra'),
 """1. Action held
   shown: Delete p1 (1 file(s))
   p1 exists: true
2. Approval applies it once
   result: applied | p1 exists: false
   same approval again: refused unknown
3. A changed state is refused
   shown: Delete p2 (1 file(s))
   meanwhile draft.md -> final.md
   result: refused changed | p2 exists: true""",
 ['Do not enable <code class="inline-code">autoResumeSuspendedTools</code>, or anything else that lets the model fill in the resume data. It would be approving its own action.',
  'Whoever can resume the run can approve it, including through Mastra server routes if you expose them.'])

guide('mcp','MCP servers','mcp-server',
 'Ask the person through the host, then run only what they were shown.',
 'An MCP tool can ask the person through the host before it acts. The answer says yes to the question, and says nothing about whether the data behind it is still the same.',
 'Here the tool holds the change and returns <code class="inline-code">inputRequired</code>, so the host asks the person. The held action travels in signed request state, and runs once if nothing behind it changed. There is no approve tool for a model to call.',
 run_it('mcp-server'),
 """1. Action held
   person is asked: Price of mug: 12 -> 15
   price meanwhile still: 12
2. Approval applies it once
   result: applied | price now: 15
   same approval again: refused unknown
3. A changed state is refused
   person is asked: Price of mug: 15 -> 18
   price meanwhile still: 15
   meanwhile currency -> USD
   result: refused: changed | price still: 15""",
 ['The host is trusted to ask a real person. One that accepts on its own approves everything.',
  'A host that cannot ask gets an error, and nothing changes.'])
