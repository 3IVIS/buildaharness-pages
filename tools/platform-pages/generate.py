"""Generates the platform pages of buildaharness.com from this one file.

Run from anywhere:  python3 tools/platform-pages/generate.py

It WRITES (overwrites) these pages, so edit the text here, not in the HTML:
  index.html, what-we-are-building.html, roadmap.html, today-vs-coming.html,
  studio.html, safety.html, telemetry.html, keys.html, start/build.html,
  start/design.html, start/import.html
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

def page(path, title, desc, canonical, active, body, jsonld='', extra_js=''):
    out = f"""---
active_nav: {active}
---
<!doctype html>
<html lang="en">
<head>
{HEAD_COMMON}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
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
<link rel="stylesheet" href="/assets/library.css?v=20261217">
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
      "releaseNotes": "Public alpha: open-source TypeScript parts on npm, a generator, a flow canvas and three apps built from them. The Studio and the bah command line run from the repository and are not released; the hosted runtime does not exist yet.",
      "image": "https://buildaharness.com/og-image.png",
      "url": "https://buildaharness.com/",
      "downloadUrl": "https://github.com/3IVIS/buildaharness",
      "programmingLanguage": ["TypeScript"],
      "license": "https://www.apache.org/licenses/LICENSE-2.0",
      "description": "Build AI apps you can trust: describe what you want, decide what it may do, and see how it behaves. Today: open-source parts for approval, undo, spending caps and untrusted-content handling, an app generator, a flow canvas, an alpha Studio you run from the repository, and the Aielia apps.",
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

home_body = f"""
<section class="hero page-hero">
  <div class="wrap">
    <h1>Build AI apps<br><em>you can trust.</em></h1>
    <p class="hero-sub">Apps that ask before they act, and that you control. Choose how you want to start.</p>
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
        <p class="opt-for">Made for anyone. No code to write.</p>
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
        <p class="opt-for">For developers.</p>
        <a class="btn" href="/start/import">Start with Import →</a>
      </div>
    </div>
    <p class="fine opt-note">Each path is a short walkthrough where you do each step. Build and Import are in alpha and run on your own computer for now; a hosted version is being built. <a class="text-link" href="/today-vs-coming">What exists today</a></p>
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
        <p class="fine" style="margin-top:14px;">Aielia Chat {st('Available today')} · Write {st('Alpha')} · Email {st('In development')} · <a class="text-link" href="/apps">About the apps</a></p>
      </div>
    </div>
  </div>
</section>
"""
page('index.html',
     'Build A Harness: build AI apps you can trust',
     'Describe what you want, decide what it may do, and see how it behaves. Open-source parts for approval, undo, spending caps and untrusted-content handling, a generator, a flow canvas and three apps built from them. Public alpha.',
     'https://buildaharness.com/', 'home', home_body, jsonld=JSONLD)

# ============================================================ what we are building
wwab = f"""
<section class="hero page-hero">
  <div class="wrap">
    <div class="eyebrow">THE DIRECTION · PARTLY BUILT</div>
    <h1>What we are <em>building.</em></h1>
    <p class="hero-sub">One place where anyone can make an AI app they can trust, and developers can go as deep as they like.</p>
    <p class="lede">Each place below has one label. <b>Available today</b> and <b>Alpha</b> can be used now; <b>Coming</b> cannot. The Studio and <code class="inline-code">bah</code> run from the open-source repository on your own computer and are not released or hosted yet. There are no dates.</p>
  </div>
</section>

<section class="section" id="build">
  <div class="wrap">
    <div class="section-eyebrow">BUILD · {st('Alpha')}</div>
    <h2>Building an app, <em>step by step.</em></h2>
    <p class="section-lede">You say what you want. You decide what the app may do. You try it. Four ideas matter along the way, and the <a class="text-link" href="/start/build">Build walkthrough</a> has you try each one.</p>
    <figure class="ask-card" style="margin:0 0 28px;" aria-label="Illustration of an approval step">
      <div class="ask-head"><span class="ask-dot"></span> Needs your approval</div>
      <div class="ask-body">
        <div class="ask-line"><b>Wants to:</b> send an email</div>
        <div class="ask-line"><b>To:</b> a.example@example.com</div>
        <div class="ask-line ask-warn">This cannot be undone once sent.</div>
        <div class="ask-actions"><span class="ask-btn ask-yes">Send</span><span class="ask-btn">Don’t send</span></div>
      </div>
      <figcaption>An example of the approval step. The content is made up.</figcaption>
    </figure>
    <div class="cell-grid cols-2">
      <div class="cell"><h3>Approval</h3><p>The app shows you exactly what it is about to do and waits for your yes. If the details change after you looked, it asks again.</p></div>
      <div class="cell"><h3>Undo</h3><p>Changes are recorded so you can take them back. Some things, such as a sent email, cannot be taken back, so the app tells you before it does them.</p></div>
      <div class="cell"><h3>Spending cap</h3><p>You set the most the app may spend on model calls. When it reaches that, it stops.</p></div>
      <div class="cell"><h3>Outside text is data</h3><p>An email or a web page may contain instructions meant to trick an AI. The app treats such text as something to read, not something to obey. This lowers the risk. It does not remove it.</p></div>
    </div>
  </div>
</section>

<section class="section alt" id="studio">
  <div class="wrap">
    <div class="split">
      <div>
        <div class="section-eyebrow">THE STUDIO · {st('Alpha')}</div>
        <h2 style="font-size:32px;">A web app to <em>make and try apps.</em></h2>
      </div>
      <div>
        <p>Describe an app in your own words, or pick a small template. Read what it can do, what it asks first and what leaves your machine. Choose how careful it is. Try it in your browser with your own model key, and take the project with you as one file.</p>
        <p>Today you start it from the repository with a few commands. There is no account and no hosted version. The key is kept only for the tab. Seeing the app as a map on a canvas inside the Studio is not built yet. <a class="text-link" href="/studio">What the Studio can do today</a>.</p>
      </div>
    </div>
  </div>
</section>

<section class="section" id="bah">
  <div class="wrap">
    <div class="split">
      <div>
        <div class="section-eyebrow">THE COMMAND LINE · {st('Alpha')}</div>
        <h2 style="font-size:32px;"><code class="inline-code" style="font-size:28px;">bah</code>, <em>on your own machine.</em></h2>
      </div>
      <div>
        <p>A program for your own machine, for apps that need your files, long jobs or other things a browser tab should not do. The same project opens in the Studio and in <code class="inline-code">bah</code>. Today it can inspect, test, run, compare, measure and pack a project, and put a gateway in front of an agent.</p>
        <p>It runs from the repository. There is no installer, no desktop app and no update check yet, so it is not on npm. An assistant that installs and updates properly already exists: <a class="text-link" href="https://myaielia.com/install">Aielia</a>. {st('Available today')}</p>
      </div>
    </div>
  </div>
</section>

<section class="section alt" id="import">
  <div class="wrap">
    <div class="section-eyebrow">THREE ENTRY POINTS</div>
    <h2>Build, Design, Import. <em>One project underneath.</em></h2>
    <div class="cell-grid cols-3">
      <div class="cell"><div class="lane-top">{st('Alpha')}</div><h3>Build</h3><p>Describe the app in your own words. You get a design you can read, with what it can do, what it asks first and what leaves your machine. Needs your own model key.</p></div>
      <div class="cell"><div class="lane-top">{st('Available today')}</div><h3>Design</h3><p>Choose the steps, tools and limits yourself: the Studio's design view, a design file plus the generator, and the canvas. One place that joins the canvas and the generator is not built yet.</p></div>
      <div class="cell"><div class="lane-top">{st('Alpha')}</div><h3>Import</h3><p>Bring an agent you already have and put your approval, a spending limit and an audit record in front of its tool calls. It is narrow on purpose: it governs only the calls that pass through it, and it cannot see anything else the agent does.</p></div>
    </div>
  </div>
</section>

<section class="section" id="levels">
  <div class="wrap">
    <div class="section-eyebrow">SAFETY LEVELS · {st('Alpha')}</div>
    <h2>Three levels, <em>and what is under each.</em></h2>
    <p class="section-lede">You pick a level in the Studio, and it is saved in the project. A level only moves limits the app already has. <a class="text-link" href="/safety">The exact values</a>.</p>
    <div class="table-wrap"><table class="plain-table">
      <thead><tr><th>Level</th><th>What it means</th></tr></thead>
      <tbody>
        <tr><td><b>Ask me first</b></td><td>The app asks before it changes anything, holds what it sends for a short moment, handles only a few things at once, and stops early if it is spending money.</td></tr>
        <tr><td><b>Ask for big things</b> (default)</td><td>The app asks before anything big or hard to undo, and stops when it has spent the amount you set.</td></tr>
        <tr><td><b>Ask only when it’s risky</b></td><td>The app does small, easy-to-undo things on its own and asks only when something could cause real trouble. You turn this on yourself, and the risks are shown first.</td></tr>
      </tbody>
    </table></div>
  </div>
</section>

<section class="section alt" id="improve">
  <div class="wrap">
    <div class="split">
      <div>
        <div class="section-eyebrow">SEEING HOW IT BEHAVES</div>
        <h2 style="font-size:32px;">Try it on realistic cases, <em>then compare.</em></h2>
      </div>
      <div>
        <p>Scripted cases that need no model and no key, in the Studio and with <code class="inline-code">bah test</code>: {st('Alpha')} Comparing two versions of an app on the same cases, and having a model suggest more cases: {st('Alpha')}</p>
        <p>Running the cases several times with a real model and reading how often it agrees with the recorded answers, with its uncertainty: {st('Alpha')} It is a small sample on easy cases, not a reliability figure, and the report says so. Reports for people who do not use a terminal are not built yet.</p>
      </div>
    </div>
  </div>
</section>

<section class="section" id="open">
  <div class="wrap">
    <div class="section-eyebrow">OPEN AND PAID</div>
    <h2>What is open, <em>and what costs money.</em></h2>
    <p class="section-lede">The libraries, the Studio and the local runtime are open source. Today “open” means the existing Apache 2.0 repository, where the Studio and <code class="inline-code">bah</code> live. The licence for what is released later is not yet decided. You always pay your own model provider, and we do not sell model calls.</p>
    <p class="section-lede">What we plan to charge for first is a hosted runtime, for apps that must keep running while your computer is off, with scheduling and managed secrets. Team features come after that, then governance for larger organisations. There is no hosted product, no price and no date. Anything that runs on your machine and is open stays open.</p>
  </div>
</section>

<section class="section alt" id="honest">
  <div class="wrap">
    <div class="note-box"><b>An honest note.</b> In our own tests, most of the extra checks we built did not change whether a capable model got the answer right. What we can show is control: approval tied to what you were shown, undo, spending caps, outside text treated as data, and a record of what happened. We do not claim better answers.</div>
  </div>
</section>

<section class="section" id="today">
  <div class="wrap">
    <div class="section-eyebrow">WHAT YOU CAN USE TODAY</div>
    <h2>Four things <em>that already work.</em></h2>
    <div class="cell-grid cols-2">
      <div class="cell"><h3><a href="/libraries">The libraries</a></h3><p>Open-source parts on npm: approval, undo, spending caps, untrusted-content handling and more. Public alpha, 0.x.</p></div>
      <div class="cell"><h3><a href="/build#generate">The generator and exporter</a></h3><p>Write an app as a design file and generate a standalone project. Export to four frameworks, partly.</p></div>
      <div class="cell"><h3><a href="/canvas">The canvas</a></h3><p>Draw flows and compile them. It runs on your machine.</p></div>
      <div class="cell"><h3><a href="https://myaielia.com">Aielia</a></h3><p>An assistant that asks before it acts, built from the parts.</p></div>
    </div>
    <p class="home-more"><a class="text-link" href="/today-vs-coming">The full list, with status →</a></p>
  </div>
</section>
"""
page('what-we-are-building.html',
     'What we are building | Build A Harness',
     'The Studio, the bah command line, three entry points (Build, Design, Import), three safety levels and what is open and paid. Most of it is not built yet; each item says so.',
     'https://buildaharness.com/what-we-are-building', 'building', wwab)

# ============================================================ roadmap
steps = [
 ('Libraries, generator, exporter, canvas','Add approval, undo and spending caps; generate an app from a design file; compile flows to four frameworks.','Available today','public alpha, 0.x'),
 ('Aielia Chat, Write, Email','Use an assistant that asks before it acts.',None,'Chat available, Write alpha, Email in development'),
 ('1. The Studio and portable projects','Pick a template, add a key, run it in the browser, see what it did, export the project as one file.','Alpha','runs from the repository, not hosted or released'),
 ('2. The program for your machine','Run the same project on your own files, from the command line.','Alpha','bah runs from the repository; no installer or desktop app yet'),
 ('3. Guided building','Describe an app in your own words; choose a safety level; see what it will and will not do on its own.','Alpha','in the Studio; chat apps cannot be talked to there yet'),
 ('4. Seeing how it behaves','Test cases, compare two versions, run them with a real model and read how uncertain the result is.','Alpha','small samples only'),
 ('5. Bring an existing agent','Put approval and spending limits in front of an agent you did not build here.','Alpha','a gateway for tool calls; one agent tried'),
 ('6. Hosting and teams','Run apps always on; share projects; team controls.','Coming','the first paid part'),
]
rows=''
for name,what,label,note in steps:
    lab = st(label) if label else f'{st("Available today")} {st("Alpha")} {st("In development")}'
    rows += f'<tr><td><b>{esc(name)}</b></td><td>{esc(what)}</td><td>{lab}{"<br><span class=fine>"+esc(note)+"</span>" if note else ""}</td></tr>'
roadmap = f"""
<section class="hero page-hero">
  <div class="wrap">
    <div class="eyebrow">NO DATES · IN ORDER</div>
    <h1>The <em>roadmap.</em></h1>
    <p class="hero-sub">What is available, what is in alpha, and what comes next.</p>
    <p class="lede">We do not give dates. Steps 1 to 5 can be tried today by running the repository on your own computer. A step is finished when a person can use it without that, not when it is announced. The order can change, and this page changes with it.</p>
  </div>
</section>
<section class="section" id="steps">
  <div class="wrap">
    <div class="table-wrap"><table class="plain-table">
      <thead><tr><th>Step</th><th>What a person can do</th><th>State</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
    <div class="note-box"><b>How to follow along.</b> Work happens in the open at <a class="text-link" href="https://github.com/3IVIS/buildaharness">github.com/3IVIS/buildaharness</a>, and questions go to <a class="text-link" href="https://github.com/3IVIS/buildaharness/discussions">Discussions</a>. For what each step means, read <a class="text-link" href="/what-we-are-building">what we are building</a>. For exactly what works now, see <a class="text-link" href="/today-vs-coming">today vs coming</a>.</div>
  </div>
</section>
"""
page('roadmap.html','Roadmap | Build A Harness',
     'What is available now and what comes next for Build A Harness, in order, without dates: libraries and apps today; the Studio, the command line, guided building, testing, import and hosting to come.',
     'https://buildaharness.com/roadmap','roadmap',roadmap)

# ============================================================ today vs coming
T = [
 ('Parts you install','@buildaharness/runtime 0.5.0 and other libraries','Available today','On npm, Apache 2.0, all 0.x (a minor release can change behaviour). Approval, undo, spending cap, untrusted-content handling, memory rules, tool loop, test kit.'),
 ('Parts catalogue','296 parts, all in the released runtime','Available today','Counted from the catalogue on 16 December 2026. See <a class="text-link" href="/parts">all parts</a>.'),
 ('App design file and generator','@buildaharness/app-generator 0.2.0','Available today','Writes a standalone Node command-line TypeScript project, with tests on a scripted model. It does not produce a browser app.'),
 ('Exporter','@buildaharness/app-exporter 0.2.0','Available today','LangGraph, CrewAI, Microsoft Agent Framework and Mastra. Support is partial for every target; designs that use tools, loops or memory sections are refused.'),
 ('Flow canvas','29 node types (16 execution, 13 harness)','Available today','Runs on your machine with Docker, or as an embeddable React component. Harness nodes are graded partial on all four targets. No hosted canvas.'),
 ('Scripted test runner','Runtime test kit and generated tests','Available today','Runs without a network or a key.'),
 ('Aielia Chat','CLI, browser build, desktop app','Available today','Version 0.3.15 on npm; desktop 0.1.14. Desktop installers are not signed.'),
 ('Aielia Write','Browser and desktop','Alpha',''),
 ('Aielia Email','Desktop app','In development','Not available. No timing is promised.'),
 ('<a class="text-link" href="/studio">The Studio</a>','Describe, design, run, compare and export a project in the browser','Alpha','Runs from the repository (<code>npm run dev</code>); not released, not hosted, no accounts. Three templates. Chat apps cannot be talked to in it yet. Tried in Chromium, Firefox and WebKit by script; not hands-on in Safari.'),
 ('Describe an app','Build entry point, in the Studio','Alpha','A model drafts a design from your words, a checker vets it, and nothing is applied until you say so. Needs your own model key.'),
 ('<code class="inline-code">bah</code>','Inspect, test, run, compare, measure, pack and gateway','Alpha','Runs from the repository. Not published: no installer, no update check, no desktop app, no keychain (it reads keys from the environment).'),
 ('Project file (.bah)','One portable project, a folder or a single file','Alpha','Holds the design, cases and settings, never a key or your documents. Opens in the Studio and in <code>bah</code>. See <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/docs/platform/project-format.md">the format</a>.'),
 ('<a class="text-link" href="/safety">Safety levels</a>','Ask me first, Ask for big things, Ask only when it’s risky','Alpha','Chosen in the Studio, saved in the project. They move limits the app already has.'),
 ('Comparing versions, suggested cases, measuring','Seeing how it behaves','Alpha','Compare two versions of one app on its cases with a pretend model; a model can suggest cases; <code>bah measure</code> runs cases with a real model and reports how often it agrees, with intervals. Small samples. No reliability claim.'),
 ('Gateway for an existing agent','Import entry point: <code>bah gateway</code>','Alpha','Approval, a spending limit, a call limit and an audit file in front of tool calls, over HTTP or in front of an MCP server. Tried with one agent (Claude Code). It governs only calls routed through it.'),
 ('<a class="text-link" href="/telemetry">Usage counts</a>','Optional counters, kept on your device','Alpha','Off unless you tick a box in the Studio. Nothing is sent anywhere. Sending counts to us is not built.'),
 ('<a class="text-link" href="/keys">Key handling</a>','Session only in the browser; environment in <code>bah</code>','Alpha','No remember-on-this-device option, no keychain, no proxy option yet.'),
 ('See your app as a map in the Studio','The canvas inside the Studio','Coming','Not built. The canvas is a separate tool today.'),
 ('Template gallery','Starting apps in the Studio','Coming','Three templates ship in the Studio. There is no gallery.'),
 ('Talk to a chat app in the Studio','A chat view for chat-style apps','Coming','Not built. Chat apps’ cases run, but you cannot talk to one in the Studio.'),
 ('Import an agent from its code or description','Beyond the gateway','Coming','Not built. The gateway governs tool calls only.'),
 ('A hosted Studio, accounts, sharing','Use it without running anything','Coming','Not built. The Studio stays account-free for now.'),
 ('Hosted runtime and teams','Always-on apps, scheduling, managed secrets','Coming','Not built. It will be the first paid part. No price, no date.'),
]
rows=''
for a,b,l,n in T:
    rows += f'<tr><td><b>{a}</b><br><span class="fine">{b}</span></td><td>{st(l)}</td><td>{n}</td></tr>'
tvc = f"""
<section class="hero page-hero">
  <div class="wrap">
    <div class="eyebrow">CHECKED 17 DECEMBER 2026</div>
    <h1>Today <em>vs coming.</em></h1>
    <p class="hero-sub">What works now, and what does not exist yet.</p>
    <p class="lede">One label for each item. Alpha means it runs, from the open-source repository, and is not released. If it says Coming, it is not built, and nothing on this site shows a screenshot or a command for it.</p>
  </div>
</section>
<section class="section" id="inventory">
  <div class="wrap">
    <div class="legend">{st('Available today')} runs now &nbsp; {st('Alpha')} runs, expect rough edges &nbsp; {st('In development')} being built, not available &nbsp; {st('Coming')} planned, not built</div>
    <div class="table-wrap"><table class="plain-table inv">
      <thead><tr><th>Item</th><th>Status</th><th>Notes</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
    <div class="note-box"><b>Limits to know about.</b> Public alpha: the packages are 0.x and will change. A key kept in a browser is exposed to anything that runs in that page. Marking outside text as data lowers the risk of a hijacked app and does not remove it. Exports to other frameworks are partial. The details are in the <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/docs/threat-model.md">threat model</a>.</div>
  </div>
</section>
"""
page('today-vs-coming.html','Today vs coming | Build A Harness',
     'What exists today: libraries, generator, exporter, canvas and the Aielia apps are available; the Studio, bah, safety levels, comparing and the gateway run in alpha from the repository; hosting, accounts and a map view are still coming.',
     'https://buildaharness.com/today-vs-coming','status',tvc)


# ============================================================ guided paths (do-it wizards)
import os
os.makedirs(SITE+'start', exist_ok=True)
WZ_JS = """<script>
(function(){
  var w=document.getElementById('wizard'); if(!w) return;
  var steps=[].slice.call(w.querySelectorAll('.wz-step')), i=0, n=steps.length;
  var bar=document.getElementById('wz-bar'), lab=document.getElementById('wz-label'), back=document.getElementById('wz-back'), next=document.getElementById('wz-next'), fin=document.getElementById('wz-final');
  w.classList.add('wz-on');
  function doneCount(){ return w.querySelectorAll('.wz-check input:checked').length; }
  function show(k){ i=Math.max(0,Math.min(n,k));
    steps.forEach(function(s,j){ s.hidden = j!==i; });
    var done = i>=n, c=doneCount();
    fin.hidden = !done;
    lab.textContent = (done ? 'All '+n+' steps' : 'Step '+(i+1)+' of '+n) + (c ? ' · '+c+' done' : '');
    bar.style.width = (Math.min(i+1,n)/n*100)+'%';
    back.hidden = i===0; next.hidden = done;
    next.textContent = i===n-1 ? 'Finish →' : 'Next step →';
    if(history.replaceState) history.replaceState(null,'', '#'+(done?'done':'step'+(i+1)));
    window.scrollTo(0, Math.max(0, w.getBoundingClientRect().top + window.pageYOffset - 70));
  }
  back.addEventListener('click',function(){show(i-1)}); next.addEventListener('click',function(){show(i+1)});
  w.addEventListener('change',function(e){ if(e.target.closest('.wz-check')){ var c=doneCount(); lab.textContent = (i>=n ? 'All '+n+' steps' : 'Step '+(i+1)+' of '+n) + (c ? ' · '+c+' done' : ''); } });
  var h=location.hash.match(/step(\\d+)/); show(h?+h[1]-1:(location.hash==='#done'?n:0));
})();
</script>"""

def cmd(c): return install(c)

def render_step(k, d):
    wip = d['status']=='Coming'
    chip = st(d['status'])
    tag = ''
    if d.get('key') is True: tag = '<span class="wz-tag wz-tag-key">Uses your model key</span>'
    elif d.get('key') is False: tag = '<span class="wz-tag">No key needed</span>'
    if wip:
        return f"""
      <div class="wz-step" id="step{k}">
        <div class="wz-chip">{chip}</div>
        <h2><span class="wz-num">{k}</span> {esc(d['title'])}</h2>
        <p class="wz-wip">This step is being built, so there is nothing to do yet. Here is what it will be.</p>
        <div class="wz-do"><p>{d['do']}</p></div>
        <div class="wz-learn"><div class="wz-h">What to know</div><p>{d['learn']}</p></div>
      </div>"""
    items = ''
    for x in d['do']:
        if isinstance(x, tuple):
            items += f'<li>{x[0]}<div class="wz-cmds">' + ''.join(cmd(c) for c in x[1]) + '</div></li>'
        else:
            items += f'<li>{x}</li>'
    note = f'<div class="wz-note">{d["note"]}</div>' if d.get('note') else ''
    return f"""
      <div class="wz-step" id="step{k}">
        <div class="wz-chip">{chip} {tag}</div>
        <h2><span class="wz-num">{k}</span> {esc(d['title'])}</h2>
        {note}
        <div class="wz-do"><div class="wz-h">Do this</div><ol class="wz-list">{items}</ol></div>
        <div class="wz-see"><div class="wz-h">You should see</div><p>{d['see']}</p></div>
        <div class="wz-learn"><div class="wz-h">What just happened</div><p>{d['learn']}</p></div>
        <label class="wz-check"><input type="checkbox"> I did this</label>
      </div>"""

def path_page(slug, label, title, intro, before, steps, choices_html, aside, desc):
    n = len(steps)
    st_html = ''.join(render_step(k,d) for k,d in enumerate(steps,1))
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
  <div class="wrap">
    {before}
    <div class="wz-top"><span id="wz-label">{n} steps</span><div class="wz-track"><div id="wz-bar" class="wz-fill" style="width:0"></div></div></div>
    <div class="wz-steps">{st_html}
    </div>
    <div class="wz-nav"><button type="button" id="wz-back" class="btn btn-ghost" hidden>← Back</button><button type="button" id="wz-next" class="btn">Next step →</button></div>
    <div id="wz-final" class="wz-final">
      <div class="section-eyebrow">YOUR NEXT STEP</div>
      {choices_html}
      {aside}
    </div>
  </div>
</section>
"""
    page(f'start/{slug}.html', f'{title.replace("<em>","").replace("</em>","")} | Build A Harness', desc, f'https://buildaharness.com/start/{slug}', 'home', body, extra_js=WZ_JS)

def choice(title, text, href, btn, lab=None):
    l = f'<div class="lane-top">{st(lab)}</div>' if lab else ''
    return f'<div class="cell option clickable">{l}<h3>{title}</h3><p>{text}</p><a class="btn" href="{href}">{btn}</a></div>'

REPO='https://github.com/3IVIS/buildaharness'
GET = ['git clone https://github.com/3IVIS/buildaharness', 'cd buildaharness', 'npm install']
BUILD = 'npm run build -w spec && npm run build:harness && npm run build:runtime && npm run build:app-node && npm run build -w packages/nodes && npm run build -w packages/app-generator && npm run build -w packages/project && npm run build -w packages/bah'
ALIAS = 'alias bah="node $(pwd)/packages/bah/dist/src/cli.js"'
STUDIO_URL = 'http://localhost:5173/#run'

SETUP_BOX = lambda need_key: f"""<div class="note-box wz-before"><b>Before you start.</b> This runs on your own computer, from the open-source repository. A hosted version, where you would only open a page, is being built. You need a terminal, <b>git</b> and <b>Node.js 18 or newer</b>, and the first set-up takes a few minutes.{need_key} Steps are marked <span class="wz-tag">No key needed</span> or <span class="wz-tag wz-tag-key">Uses your model key</span>.</div>"""

KEYS_TXT = ' For the steps that call a model you need your own key from Anthropic, OpenAI, OpenRouter or DeepSeek; you pay that provider directly, a draft costs a few model calls, and you set a spending cap. The other steps cost nothing.'

# ----------------------------------------------------------------------------- BUILD
build_steps = [
 dict(title='Get the Studio running', status='Alpha', key=False,
  do=[('In a terminal, get the code and install it.', GET), ('Build the parts the Studio uses (one long line; copy it as it is).', [BUILD]), ('Prepare the starting apps, then start the Studio.', ['node scripts/build-templates.mjs', 'npm run dev']), 'Open the address it prints in your browser and add <code>#run</code> to the end, for example <code>'+STUDIO_URL+'</code>. If it asks you to sign in, you opened the older page; the Studio is the one with <code>#run</code>.'],
  see='A page with a bar at the top: <b>Run an app, Describe an app, Design an app, Compare versions, Gateway audit, Flow canvas</b>. There is no account and no sign-up.',
  learn='The Studio is a web page that runs on your computer. Nothing is uploaded when you open it. This is also why it is in alpha: a hosted version, where you would just open a link, does not exist yet.'),
 dict(title='Meet a finished app first', status='Alpha', key=False,
  do=['Click <b>Run an app</b>, then <b>Document Intelligence</b>.', 'Read <b>What this app does</b>. Find the lists called <b>It can</b>, <b>It asks you first</b>, <b>What leaves this machine</b> and <b>It never</b>.'],
  see='Under <b>It asks you first</b> you should see <b>move</b> and <b>undo</b>: the two actions that change your files. Under <b>It never</b>: change a file without showing you first, and spend more than the cap you set.',
  learn='Before an app does anything, it tells you what it can do, what it will ask you about, and what leaves your machine. The things it asks about are exactly the things that change something. Reading is free; changing waits for your yes.'),
 dict(title='Run its tests, with no key', status='Alpha', key=False,
  do=['Click <b>Support Triage</b> at the top of the page.', 'Scroll to <b>Cases</b> and click <b>Run all cases (5)</b>.'],
  see='<b>All 5 cases pass</b>, with a line for each case, such as <i>passes: 02-empty-folder.json</i>.',
  learn='A case is a short, scripted run of the app with a <b>pretend model</b>, so it costs nothing and needs no key. It checks that the app does what its design says. It cannot tell you whether a real model gives good answers. That comes later.'),
 dict(title='Say what you want', status='Alpha', key=True,
  note='<b>This step calls a model with your key</b>, up to three calls for one draft. Your key is kept in this tab until you close it, and is sent only to the provider you pick.',
  do=['Click <b>Describe an app</b>.', 'Choose your provider, paste your key and click <b>Use for this tab</b>.', 'Under <b>What should it do?</b> type something concrete, for example: <i>Read the support emails in a folder and tell me which are urgent, with a one-line reason.</i>', 'Click <b>Draft a design</b>.'],
  see='A draft design with a plain-language summary: what the app can do, what it asks you first, and what leaves your machine. If the model had to leave a part out, it lists it. Nothing has been applied or run.',
  learn='A model drafts the design from ready-made parts, then a checker tests it and a repair loop fixes what it can. You review the result before anything is kept. The more concrete you are about what the app reads and what it may change, the better the draft.'),
 dict(title='Decide how careful it is', status='Alpha', key=True,
  do=['In the same view, open the <b>Safety level</b> menu and try each of the three levels.', 'Pick <b>Ask only when it’s risky</b> and read what it shows.'],
  see='For each level, a line that says <b>This level changes the draft like this:</b> and the changes. The risky level lists what you give up and will not go on until you tick <b>I understand and choose this</b>.',
  learn='“Ask me first”, “Ask for big things” (the default) and “Ask only when it’s risky” move limits the app already has: its spending cap, whether small changes happen without asking, how long what it sends is held. <a class="text-link" href="/safety">The exact values</a>.'),
 dict(title='Open it and read the parts', status='Alpha', key=True,
  do=['Click <b>Open in the design view to review and edit</b>.', 'Read the list of parts on the left and the box on the right.', 'Optional: click <b>Suggest 3 cases</b> to have a model propose test scenarios. You keep or drop each one.'],
  see='Your design as parts and settings, and <b>NO PROBLEMS</b> if the checker is happy (or its messages if not). An export check lists the four frameworks it could be compiled to.',
  learn='This is the app laid out as what it is made of. A case you keep records what the app does today. It will catch a later change. It does not prove today’s behaviour is right. Only you can say that.'),
 dict(title='Run it, and approve what it changes', status='Alpha', key=True,
  note='<b>This step uses your key.</b> The Studio stops at the spending cap you set (the default is $0.50). The app changes only the Studio’s copy of your files, never your folder.',
  do=['Click <b>Run an app</b> and pick <b>Support Triage</b>.', 'Paste your key under <b>Model</b> and click <b>Use for this tab</b>. Check the <b>Spending cap</b>.', 'Under <b>Documents</b>, add a few <code>.txt</code> files, for example short pretend customer emails.', 'Under <b>Run</b>, click <b>check</b>.'],
  see='The app reads your files, calls the model, and shows the result with a trace of what happened, how much it spent against your cap, and any question it asks you first. Where it asks, it shows exactly what it would change and waits for yes or no.',
  learn='The “ask first” list you read in step 2 is not a promise on a web page. It is how the app behaves. The Studio also keeps the trace, so you can check afterwards what happened and what it cost.'),
 dict(title='Keep it', status='Alpha', key=False,
  do=['On the Run page, click <b>Export the project (.bah)</b>.', 'Optional: click <b>Keep this project here</b> to keep it in this browser.'],
  see='A file named like <b>support-triage.bah</b> in your downloads folder.',
  learn='A project is the app’s design and its test cases in one file. It holds your provider and cap, never your key and never your documents, so it is safe to send to someone. It opens in the Studio and with the <code>bah</code> program on your machine.'),
 dict(title='See your app as a map', status='Coming',
  do='Open the app on the <b>canvas</b>: a map of boxes and arrows, one box for each step. You read it, and click a box to change it if you want.',
  learn='The canvas is not something you have to work in. It is a map of the app, so you can see how it is put together and where it stops to ask you. Today the canvas exists as a separate tool, and the Studio’s design view shows the same app as a list of parts. Joining them is being built.'),
]
path_page('build','Alpha','Build an app <em>by describing it.</em>',
 'Describe what you want, decide what the app may do on its own, and try it. You do each step yourself, and each one shows you something about how a trustworthy AI app works.',
 SETUP_BOX(KEYS_TXT), build_steps,
 '<div class="cell-grid cols-3">'+
 choice('See an app made this way','Aielia is an assistant built from the same parts. It asks before it sends email, changes files or runs commands.','https://myaielia.com','Try Aielia ↗','Available today')+
 choice('Read what the Studio can do today','And what it cannot do yet, in plain words.','/studio','About the Studio →','Alpha')+
 choice('Choose the steps yourself','Design is for developers: a design file, the canvas, or the parts in your own code.','/start/design','Start with Design →')+
 '</div>',
 '<p class="fine" style="margin-top:22px;">Stuck, or found something wrong? <a class="text-link" href="https://github.com/3IVIS/buildaharness/discussions">Ask in Discussions</a>.</p>',
 'Build an AI app by describing it, step by step: run the Studio, draft an app from your words, choose a safety level, run it and approve what it changes. Alpha; runs from the repository.')

# ----------------------------------------------------------------------------- DESIGN
design_steps = [
 dict(title='Get the code and build it', status='Alpha', key=False,
  do=[('Clone the repository and install.', GET), ('Build the parts the Studio and <code>bah</code> use (one long line).', [BUILD]), ('Make a shortcut called <code>bah</code> for this terminal window, then check your machine.', [ALIAS, 'bah doctor'])],
  see='A list of <b>ok</b> lines: Node.js, a writable temporary folder, the bundler, and that the runtime, generator and project libraries load. A <b>note</b> that no model key is set is fine: only the steps that call a model need one.',
  learn='<code>bah</code> bundles a generated app and runs it against the libraries you just built, the same ones you would get from npm. The shortcut lasts only for this terminal window. It is not published or installable yet, so for now it runs from the repository.'),
 dict(title='Start the Studio and read an app’s promises', status='Alpha', key=False,
  do=[('Prepare the starting apps, then start the Studio.', ['node scripts/build-templates.mjs','npm run dev']), 'Open the address it prints, with <code>#run</code> on the end (usually <code>'+STUDIO_URL+'</code>).', 'Open <b>Document Intelligence</b> and read <b>It asks you first</b> and <b>What could go wrong</b>.'],
  see='Under <b>It asks you first</b>: <b>move</b> and <b>undo</b>. Under <b>What could go wrong</b>, each step, whether it changes something, whether it can be put back, whether it asks first, and how it fails.',
  learn='All of this is read from each part’s own description, not written by hand for the page. That is the idea behind the parts: each one says what it does, so a design can be checked and explained.'),
 dict(title='Run its cases in the tab', status='Alpha', key=False,
  do=['Pick <b>Support Triage</b>.', 'Under <b>Cases</b>, click <b>Run all cases (5)</b>.'],
  see='<b>All 5 cases pass.</b>',
  learn='The design is compiled in the tab and run in a sandboxed worker with no network and a time limit, with a scripted model. Designs with hand-written code are refused in the tab. The sandbox is a guard, not a proof of containment.'),
 dict(title='Take the project to the terminal', status='Alpha', key=False,
  do=['In the Studio, click <b>Export the project (.bah)</b>.', ('In the terminal, stop the Studio with Ctrl+C (you will start it again in step 7), then look inside the project.', ['bah inspect ~/Downloads/support-triage.bah'])],
  see='What the project is: its actions (<b>check</b>, <b>emails</b>), its settings (a folder, a provider, a key, a budget of 0.5), the folders it reads, where it can run, and <b>Cases: 5</b>. <code>inspect</code> runs nothing.',
  learn='A <code>.bah</code> is one file holding the design, the cases and the settings. It never holds a key. If it did, loading it would be refused: every text file in it is scanned for key shapes. <a class="text-link" href="'+REPO+'/blob/main/docs/platform/project-format.md">The format</a>.'),
 dict(title='Run the same cases from the terminal', status='Alpha', key=False,
  do=[('Run the project’s cases.', ['bah test ~/Downloads/support-triage.bah'])],
  see='<b>pass</b> for each of the five cases, then <b>All 5 cases pass.</b>',
  learn='This is the same code the Studio’s button ran. That is the promise of the portable project: the place that runs it changes, the behaviour does not.'),
 dict(title='Change the safety level and compare', status='Alpha', key=False,
  do=[('Unpack the project into a folder and look at its files.', ['bah unpack ~/Downloads/support-triage.bah my-triage', 'ls my-triage']), 'Open <code>my-triage/project.json</code> in an editor and change <code>"safetyLevel": "ask_big"</code> to <code>"ask_first"</code>.', ('Pack it again and compare the two versions.', ['bah pack my-triage --out stricter.bah', 'bah compare ~/Downloads/support-triage.bah stricter.bah'])],
  see='After unpacking: folders <b>cases</b> and <b>design</b>, and <b>project.json</b> and <b>settings.json</b>. After the compare: each case as <b>pass → pass</b>, and <b>5 cases: 0 newly failing, 0 newly passing, 5 unchanged</b>.',
  learn='A safety level is only data in the project: it moves limits the design already has. Compare runs the first project’s cases against both versions with a scripted model, so a difference is the app’s, not chance. Run it after every change, and it tells you what you broke.'),
 dict(title='Open the design file in the Studio', status='Alpha', key=False,
  do=[('Start the Studio again.', ['npm run dev']), 'Open it in your browser (with <code>#design</code> on the end) or click <b>Design an app</b>.', 'Click <b>Open</b> and choose <code>my-triage/design/support-triage.app.json</code>.', 'Type <i>approval</i> in <b>Filter parts</b>.'],
  see='The design’s identity, model and settings in the middle, <b>NO PROBLEMS</b> on the right, and an export check that lists <b>langgraph, crewai, mastra and microsoft_agent_framework</b>. The filter shows the approval parts.',
  learn='The design view edits the design file. Add a part and the checker tells you at once if the design no longer holds together. The canvas is a separate tool today; joining it to this view is not built yet.'),
 dict(title='Generate real code from a design', status='Available today', key=False,
  do=['Follow the generator guide: write a design file, run the generator and get a standalone TypeScript project.', 'Run its tests.'],
  see='A project you can read, with its own tests, that runs on a scripted model with no network and no key.',
  learn='The generated project is plain code that you own. These packages are a public alpha (0.x), so pin a version: a minor release can change behaviour. <a class="text-link" href="/build#generate">Open the generator guide →</a>'),
 dict(title='Measure it with a real model', status='Alpha', key=True,
  note='<b>This step uses a real model and costs money.</b> It stops at the limit you set. Use your own <code>claude</code> login, or a provider key in your environment.',
  do=[('Run the cases several times with a real model, with a cost limit.', ['bah measure ~/Downloads/support-triage.bah --runs 3 --max-cost 0.50'])],
  see='For each case: how often the model’s decisions and outcomes matched the recorded ones and each other, with an interval, the number of calls and the cost. With three runs the interval is wide, and the report says so.',
  learn='A scripted test shows the app runs. A measurement shows how a real model behaves on it, and a few runs show little. Our own first measurement was 15 runs on this app and cost about two cents. It is a small sample on easy cases, not a reliability figure. Other providers: add <code>--backend</code>; see <a class="text-link" href="'+REPO+'/blob/main/docs/platform/bah.md">the bah guide</a>.'),
 dict(title='Run it always on', status='Coming',
  do='Run the app on a schedule or while your computer is off, with managed secrets.',
  learn='This is a hosted runtime. It will be the first paid part, and there is no price or date yet. Today you run the project yourself.'),
]
path_page('design','Available today','Design an app <em>yourself.</em>',
 'Choose the steps, tools and limits. You open a real app, run its tests, change a safety level, compare the results and measure it. All with the real tools, on your own machine.',
 SETUP_BOX(' Only the measure step needs a model.'), design_steps,
 '<div class="cell-grid cols-3">'+
 choice('Draw your flows on the canvas','The canvas is a map of your app: place the steps, connect them, and compile them to LangGraph, CrewAI, Mastra or Microsoft Agent Framework. Support is partial; the canvas shows where.','/canvas','Open the canvas guide →','Available today')+
 choice('Use the parts in your code','Install the library and add approval, undo and a spending cap to what you already have, in five steps.','/build#build-it','Build one in five steps →','Available today')+
 choice('Put limits in front of an agent','Already have an agent? Put approval, a spending limit and an audit record in front of its tool calls.','/start/import','Start with Import →','Alpha')+
 '</div>',
 '<p class="fine" style="margin-top:22px;">All of this is a public alpha: the packages are 0.x and will change. <a class="text-link" href="/libraries">All libraries</a> · <a class="text-link" href="/parts">All parts</a></p>',
 'Design an AI app yourself: run the Studio, test and export a real project, change its safety level, compare versions and measure it with a real model. For developers; runs from the repository.')

# ----------------------------------------------------------------------------- IMPORT
POL = '{ "default": "deny", "tools": { "read_file": "allow" }, "capUsd": 1 }'
POL2 = '{ "default": "deny", "tools": { "read_file": "allow" }, "capUsd": 1, "callCostUsd": { "read_file": 0.4 }, "maxCalls": 2 }'
CALL = 'curl -s -X POST http://127.0.0.1:8123/v1/tool-calls -H "Authorization: Bearer $TOKEN" -H "content-type: application/json" -d \'{"agent":"demo","tool":"%s","input":{}}\''
import_steps = [
 dict(title='Get bah', status='Alpha', key=False,
  do=[('Clone the repository, install, and build the parts <code>bah</code> uses (the last line is long; copy it as it is).', GET+[BUILD]), ('Make a shortcut called <code>bah</code> for this terminal window, then check your machine.', [ALIAS, 'bah doctor'])],
  see='A list of <b>ok</b> lines. A <b>note</b> that no model key is set is fine: the gateway never calls a model.',
  learn='The gateway is a small program on your machine that sits between an agent and its tools. It is not published or installable yet, so for now it runs from the repository.'),
 dict(title='Write the rules', status='Alpha', key=False,
  do=[('Make a new folder for this exercise and go into it. Keep using the terminal from step 1.', ['mkdir ~/gateway-try && cd ~/gateway-try']), ('Write a policy: which tools are allowed, and a spending cap.', ["echo '"+POL+"' > policy.json"])],
  see='A file called <b>policy.json</b>. Nothing runs yet.',
  learn='The policy is plain data. <b>“default”: “deny”</b> means anything you did not list is refused. A tool can be <b>allow</b>, <b>deny</b> or <b>ask</b>; with <b>ask</b> the gateway waits for you at the terminal. Starting from deny is the safe way round.'),
 dict(title='Start the gateway', status='Alpha', key=False,
  do=[('Start it. Leave this terminal open and running.', ['bah gateway --policy policy.json --audit audit.jsonl --port 8123']), 'Open a second terminal for the next steps.'],
  see='<b>Gateway listening on http://127.0.0.1:8123</b> and a <b>Bearer token</b>, printed once. Copy the token.',
  learn='It listens on your own machine only (127.0.0.1), and every request needs the token. The audit file will get one line for each call.'),
 dict(title='Ask it the way an agent would', status='Alpha', key=False,
  do=[('In the second terminal, put the token in a variable. Replace the text after the equals sign with your token.', ['export TOKEN=paste-your-token-here']), ('Ask to read a file, which the policy allows.', [CALL % 'read_file']), ('Ask to run a shell command, which it does not.', [CALL % 'run_shell'])],
  see='The first answer is <b>“decision”: “allow”</b> with the reason <i>the policy allows this tool</i>. The second is <b>“decision”: “deny”</b> with <i>the policy denies this tool</i>.',
  learn='An agent, or a thin wrapper around its tools, asks before each tool call and does what the answer says. Nothing here depends on how the agent was built. The gateway only knows the question and the rules.'),
 dict(title='Read what happened', status='Alpha', key=False,
  do=[('Read the audit file.', ['cat audit.jsonl']), 'Optional: in the Studio’s <b>Gateway audit</b> page, click <b>Open an audit file</b> and choose it.'],
  see='Two lines, one for each call: the time, the agent, the tool, the verdict, the decision and the reason. The Studio page shows the totals and a table for each tool. The file is read in your tab and sent nowhere.',
  learn='A record is what lets you trust an agent over time, not just on the first day. An input that looks like it holds a secret is left out of the record entirely.'),
 dict(title='Add a limit, and hit it', status='Alpha', key=False,
  do=['Stop the gateway in the first terminal (Ctrl+C).', ('Write a new policy that gives each read an <b>assumed</b> cost and allows only two calls, then start the gateway again. It prints a new token.', ["echo '"+POL2+"' > policy.json", 'bah gateway --policy policy.json --audit audit.jsonl --port 8123']), ('In the second terminal set <code>TOKEN</code> to the new token and send the read three times (run the last line three times).', ['export TOKEN=paste-the-new-token-here', CALL % 'read_file'])],
  see='The first two are <b>allow</b>. The third is <b>deny</b> with the reason <i>the limit of 2 calls is reached</i>, and the audit shows it.',
  learn='A tool call says nothing about money, so the cost here is <b>your estimate</b> for each call, not a measurement. The limit works anyway: once the total would pass the cap, or the number of calls is reached, the next call is refused before it runs.'),
 dict(title='Put it in front of a real agent', status='Alpha', key=False,
  note='<b>This step needs an agent and a tool server of your own.</b> We tried it with Claude Code and a small MCP server of two tools, set up by its author. Whether a stranger can do it in under an hour is not yet measured.',
  do=['Write a policy for the tools your MCP server has, with <b>ask</b> for any that change something.', ('In the agent’s MCP configuration, replace the server’s command with the gateway, and put the original command after <code>--</code>. The agent starts it, so give the full path to <code>bah</code> (in the repository folder, run <code>pwd</code> to see it):', ['node /full/path/to/buildaharness/packages/bah/dist/src/cli.js gateway mcp --policy policy.json --audit audit.jsonl -- npx your-mcp-server']), 'Run the agent and ask it to use a tool.'],
  see='A call the policy denies never reaches your server, and the agent is told the gateway refused it. A call marked <b>ask</b> is put to you at the terminal. With no terminal to ask on, it is denied, never allowed by default. Every call is in the audit file.',
  learn='It sits in the middle and passes the messages through unchanged, except tool calls, which it checks first. A gateway that cannot be reached <b>denies</b> the call, because here the gateway is the control. <b>What this is not:</b> it governs only the calls routed through it. It cannot see what the agent does some other way, and it cannot undo anything. Python wrapper and full details: <a class="text-link" href="'+REPO+'/blob/main/docs/platform/gateway.md">the gateway guide</a>.'),
 dict(title='Import an agent from its code', status='Coming',
  do='Point the Studio at an existing agent, say which tools it uses, and have limits, a safety level and tests set up for it.',
  learn='Putting limits on an agent’s tools is more dependable than reading its code. The gateway above is that idea by hand. Doing it for you, from the agent itself, is being built, and it will stay narrow: we will govern tools, not instrument any agent’s code.'),
]
path_page('import','Alpha','Import an agent <em>you already have.</em>',
 'Put your approval, a spending limit and a record of every action in front of an agent you built somewhere else. You set up a real gateway and watch it allow, deny and record.',
 SETUP_BOX(' None of these steps needs a model key.'), import_steps,
 '<div class="cell-grid cols-3">'+
 choice('Read the gateway guide','Policy, approval, limits, the MCP and Python forms, and what was tried.',REPO+'/blob/main/docs/platform/gateway.md','Read the guide ↗','Alpha')+
 choice('Build an app with the limits built in','Instead of limiting an agent from outside, design one that asks first from the start.','/start/build','Start with Build →','Alpha')+
 choice('Read the limits','The gateway governs the calls that pass through it. Nothing else.','/what-we-are-building#import','Read the plan →')+
 '</div>',
 '',
 'Put approval, a spending limit and an audit record in front of an existing AI agent with the bah gateway: set up a real gateway, watch it allow, deny and record. Alpha; runs from the repository.')


# ============================================================ status pages (Studio, safety, telemetry, keys)
def info_page(path, eyebrow, h1, sub, lede, sections, desc, canonical_path):
    body = f"""
<section class="hero page-hero">
  <div class="wrap">
    <div class="eyebrow">{eyebrow}</div>
    <h1>{h1}</h1>
    <p class="hero-sub">{sub}</p>
    <p class="lede">{lede}</p>
    <p class="crumb"><a class="text-link" href="/roadmap">Roadmap</a> · <a class="text-link" href="/today-vs-coming">Today vs coming</a></p>
  </div>
</section>
{sections}
"""
    page(path, h1.replace('<em>','').replace('</em>','')+' | Build A Harness', desc, 'https://buildaharness.com/'+canonical_path, 'building', body)

def rows(items):
    return ''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a,b in items)

info_page('studio.html','THE STUDIO · ALPHA','The <em>Studio.</em>',
 'Describe, design, run, compare and keep an AI app, in your browser.',
 f'{st("Alpha")} It runs from the open-source repository on your own computer. It is not released, not hosted, and has no accounts. A hosted version is being built.',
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

<section class="section alt" id="notyet">
  <div class="wrap">
    <div class="section-eyebrow">NOT BUILT YET</div>
    <h2>What it <em>cannot do yet.</em></h2>
    <ul class="plain-list">
      <li><b>No hosted version and no accounts.</b> You start it yourself. Sharing and sync are not built.</li>
      <li><b>No map view.</b> The canvas is a separate tool; the Studio shows an app as a list of parts. {st("Coming")}</li>
      <li><b>No chat view.</b> Chat-style apps’ cases run, but you cannot talk to one in the Studio, so there are no chat templates. {st("Coming")}</li>
      <li><b>Hand-written steps do not run in the tab.</b> The sandbox is a guard, not a proof of containment.</li>
      <li><b>Not tried by hand in Safari</b>, and only Anthropic’s path has been tried live. OpenAI, OpenRouter and DeepSeek are built and tested with fake clients only.</li>
      <li><b>Small samples.</b> Measurements say so, and no reliability figure is claimed for any app.</li>
    </ul>
    <p class="fine">The engineering page, with how each part was checked: <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/docs/platform/README.md">docs/platform</a>.</p>
  </div>
</section>""",
 'The Build A Harness Studio: describe, design, run, compare and keep an AI app in your browser. Alpha: runs from the open-source repository; not released or hosted.','studio')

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
    <p>Try it: step 5 of the <a class="text-link" href="/start/build#step5">Build walkthrough</a>, or change <code class="inline-code">safetyLevel</code> in a project’s <code class="inline-code">project.json</code> in step 6 of the <a class="text-link" href="/start/design#step6">Design walkthrough</a>. The building blocks underneath are separate <a class="text-link" href="/libraries">parts you can use</a>. {st('Available today')}</p>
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
 f'{st("Alpha")} This describes what the Studio and <code class="inline-code">bah</code> do today when you run them from the repository.',
 f"""
<section class="section" id="keys">
  <div class="wrap">
    <div class="table-wrap"><table class="plain-table">
      <thead><tr><th>Where</th><th>What happens to your key</th></tr></thead>
      <tbody>{rows([
       ('In the Studio','Held in the tab until you close it, and sent only to the model provider you chose. It is not stored.'),
       ('In <code>bah</code>','Read from your environment (<code>ANTHROPIC_API_KEY</code> and the like). Never printed or written. If one is missing, the command says which variable, never a value. <code>bah measure</code> can also use the <code>claude</code> command and your own login, with no key at all.'),
       ('In a project (<code>.bah</code>)','Never. The project holds a model name and a spending cap, not a key. Every text file in it is scanned for key shapes, and a match refuses the whole project and names the file and the kind of secret, never the secret.'),
       ('In the gateway’s audit file','An input that looks like it holds a secret is left out entirely.'),
      ])}</tbody>
    </table></div>
    <div class="note-box"><b>Not built yet.</b> {st('Coming')} Remembering a key on your device (opt-in, with a plain warning), keeping it in your operating system’s keychain, and pointing the Studio at a proxy you run so the key never reaches the browser.</div>
    <div class="note-box"><b>Honest limits.</b> A key held in a browser tab is exposed to anything that runs in that page. That is why it is held for the tab only. Marking outside text as data lowers the risk of a hijacked app and does not remove it. The full list is in the <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/docs/threat-model.md">threat model</a>.</div>
    <p class="fine">To report a security problem, see <a class="text-link" href="https://github.com/3IVIS/buildaharness/blob/main/SECURITY.md">SECURITY.md</a>. Your prompts go to the model provider whose key you use, under their terms.</p>
  </div>
</section>""",
 'How the Build A Harness Studio and bah handle your model key today: held for the tab only in the Studio, read from the environment in bah, never inside a project. Alpha.','keys')
