#!/usr/bin/env python3
"""Render the canonical Markdown research report into standalone static HTML.
Requires Python 3 and Pandoc. Generated HTML is committed; serving needs no build.
"""
from pathlib import Path
from html import escape
import re
import subprocess

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'rex-semantic-distributed-computing.md'
REPO = 'https://github.com/deepwatrcreatur/rex-distributed-computing'
BASE = 'https://deepwatrcreatur.github.io/rex-distributed-computing/'
DATE = '30 Dec 2026 – 1 Jan 2027'
SOURCE_NAME = SOURCE.name
COLLECTIONS = [
    ('Workspace-Native Forge','https://deepwatrcreatur.github.io/next-gen-code-forge/'),
    ('Agent Mesh Transport','https://deepwatrcreatur.github.io/agent-mesh-transport/'),
    ('Nix Infrastructure Research','https://deepwatrcreatur.github.io/nix-infrastructure-research/'),
]
PAGES = [
    ('index.html','Overview'),
    ('semantic-interoperability.html','Semantics'),
    ('execution-runtimes.html','Execution'),
    ('durable-computation.html','Durability'),
    ('agent-sandboxes.html','Sandboxes'),
    ('research-notes.html','Research notes'),
    ('report.html','Full report'),
]

def render(md):
    out = subprocess.run(['pandoc','-f','gfm','-t','html5','--section-divs','--wrap=none','--no-highlight'],input=md,text=True,capture_output=True,check=True).stdout
    out = re.sub(r'(<table(?:\s[^>]*)?>)',r'<div class="table-wrap" role="region" aria-label="Comparison table" tabindex="0">\1',out)
    out = out.replace('</table>','</table></div>')
    return out

def links(items):
    return ''.join(f'<li><a href="{escape(url,quote=True)}">{escape(label)}</a></li>' for label,url in items)

def toc_for(body):
    h2s = [(re.sub(r'<[^>]+>','',name), '#'+id) for id,name in re.findall(r'<section id="([^"]+)"[^>]*>\s*<h2>(.*?)</h2>',body,re.S)]
    if len(h2s) == 1:
        h3s = [(re.sub(r'<[^>]+>','',name), '#'+id) for id,name in re.findall(r'<section id="([^"]+)"[^>]*>\s*<h3>(.*?)</h3>',body,re.S)]
        if h3s:
            return h2s + h3s
    return h2s

def page(filename,title,subtitle,body, *, overview=False, full=False, minutes=None):
    i = [p[0] for p in PAGES].index(filename)
    toc = toc_for(body)
    nav = ''.join(f'<a class="topbar-link{" current" if fname==filename else ""}" href="./{fname}"{" aria-current=\"page\"" if fname==filename else ""}>{escape(label)}</a>' for fname,label in PAGES)
    # HTML attributes are escaped by construction, all content is from the canonical report.
    sidebar = f'<aside class="toc" aria-label="Table of contents"><p class="toc-title">On this page</p><ol>{links(toc)}</ol><hr class="toc-divider"><p class="toc-title">In this volume</p><ul class="toc-companion">{links([(label,"./"+fname) for fname,label in PAGES if fname!=filename])}</ul><hr class="toc-divider"><p class="toc-title">Companion collections</p><ul class="toc-companion">{links(COLLECTIONS)}</ul></aside>'
    mobile = f'<details class="mobile-toc"><summary>On this page</summary><ol>{links(toc)}</ol></details>'
    prevnext = []
    if i>0:
        prevnext.append(f'<a href="./{PAGES[i-1][0]}"><span class="page-nav-dir">Previous</span><span class="page-nav-title">{escape(PAGES[i-1][1])}</span></a>')
    if i+1<len(PAGES):
        prevnext.append(f'<a class="next" href="./{PAGES[i+1][0]}"><span class="page-nav-dir">Next</span><span class="page-nav-title">{escape(PAGES[i+1][1])}</span></a>')
    nav_end = '<nav class="page-nav" aria-label="Continue reading">'+''.join(prevnext)+'</nav>'
    reading = f' · {minutes} min read' if minutes else ''
    status = '' if overview or full else '<div class="callout amber"><span class="callout-label">Research status</span><p>Exploratory architecture and sourced observations, not a Superlogical roadmap or benchmark report. The proposed interfaces and execution layers are hypothetical.</p></div>'
    label = 'Executive overview' if overview else ('Canonical research synthesis' if full else 'Technical deep dive' if filename!='research-notes.html' else 'Research journal')
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} — Rex Distributed Computing</title>
  <meta name="description" content="{escape(subtitle,quote=True)}">
  <link rel="canonical" href="{BASE + ('' if overview else filename)}">
  <link rel="stylesheet" href="./styles.css">
</head>
<body>
  <a class="skip-link" href="#content">Skip to content</a>
  <div class="progress-bar" id="progressBar" aria-hidden="true"></div>
  <nav class="topbar" aria-label="Primary"><div class="topbar-inner">
    <a class="brand" href="./index.html"><span class="brand-dot" aria-hidden="true"></span>Rex Distributed Computing</a>
    <div class="nav-links">{nav}</div>
    <div class="topbar-actions"><a class="topbar-link repo-link" href="{REPO}">GitHub</a><button class="theme-toggle" id="themeToggle" type="button" aria-label="Toggle color theme">Theme</button></div>
  </div></nav>
  <main class="page-grid" id="top">{sidebar}
    <article id="content">
      <header><p class="kicker">{escape(label)}</p><h1>{escape(title)}</h1>
      <p class="subtitle">{escape(subtitle)}</p><div class="meta">{DATE}{reading}</div>
      <div class="source-links"><a href="./report.html">Full report</a><a href="./{SOURCE_NAME}" download>Markdown source</a></div></header>
      {status}{mobile}{body}
      {nav_end}
      <footer><span>Rex Distributed Computing · Research synthesis</span><a href="{REPO}">Source repository</a><a href="#top">Back to top</a></footer>
    </article>
  </main>
  <script src="./site.js" defer></script>
</body>
</html>
"""
    (ROOT/filename).write_text(html, encoding='utf-8')

def main():
    text=SOURCE.read_text(encoding='utf-8')
    first_heading = text.index('\n## ')
    preamble = text[:first_heading]
    parts = re.split(r'(?m)^## (.+)\n',text[first_heading+1:])
    sections = {parts[i]: '## '+parts[i]+'\n'+parts[i+1] for i in range(1,len(parts),2)}
    assert len(sections)==18, f'Unexpected section count: {len(sections)}'
    def bynum(*nums):
        return '\n'.join(next(v for name,v in sections.items() if name.startswith(str(n)+'. ')) for n in nums)
    def byname(*names):
        return '\n'.join(sections[name] for name in names)

    overview = """
<div class="callout amber"><span class="callout-label">Project status · Exploratory architecture</span><p>This is an independent research synthesis, not an announced Rex roadmap, implementation or benchmark. It separates documented capabilities from a proposed direction for distributed operating environments.</p></div>
<section id="thesis"><h2>Computation first. Presentation optional.</h2>
<p>A terminal lets you see and operate a running program. A browser tab presents a resource, often backed by computation elsewhere. A <strong>Rex block could be more fundamental</strong>: a computational entity, with an identity, state and interfaces, that can be presented to a person or used by another program.</p>
<p>Hashimoto's <a href="https://x.com/mitchellh/status/2135139540893577598">December 2026 demonstration of non-terminal blocks</a> is suggestive. The filesystem and data-viewer examples use custom structured methods and need no terminal child process. Fully graphical paradigms are described as a direction, not a completed universal platform.</p>
<div class="architecture-stack" aria-label="Conceptual computation stack">
  <div class="arch-row"><strong>Interaction</strong><small>Phone · desktop · other agents · headless access</small></div>
  <div class="arch-arrow" aria-hidden="true">↓</div>
  <div class="arch-row"><strong>Persistent application blocks</strong><small>Identity, state, optional presentation</small></div>
  <div class="arch-arrow" aria-hidden="true">↓</div>
  <div class="arch-row semantic"><strong>Semantic exchange</strong><small>Typed values, events, capabilities and artifact references</small></div>
  <div class="arch-arrow" aria-hidden="true">↓</div>
  <div class="arch-row durable"><strong>Durable scheduling and state</strong><small>Workflow checkpoints, approval waits, placement, authority</small></div>
  <div class="arch-arrow" aria-hidden="true">↓</div>
  <div class="arch-workers">
    <div class="arch-row"><strong>Native / POSIX</strong><small>Compatibility and speed</small></div>
    <div class="arch-row"><strong>Wasm</strong><small>Portable components</small></div>
    <div class="arch-row"><strong>BEAM / OTP</strong><small>Supervision and concurrency</small></div>
  </div>
  <p class="arch-caption">Hypothetical architecture. Local calls need not traverse the durable control plane or a network.</p>
</div></section>
<section id="adoption"><h2>Why the imperfect solution can win</h2>
<p>Nushell shows the power of structured pipelines, but adopting a new semantic model imposes ecosystem costs. OSC 7501 took a lower-cost route: encode meaningful program status inside the existing terminal channel. <a href="https://github.com/herdrdev/herdr-core">Herdr-core's adoption</a> demonstrates interoperability without adopting Rex itself.</p>
<p>Earlier object systems such as CORBA faced heavier coordination and the hazards of treating remote calls like local calls. The web offers a more flexible precedent: standardize resource addressing, representations and exchange first, then enrich semantics. <strong>Preserve the adapters; gradually generalize the exchange.</strong></p>
<a class="deep-dive-link" href="./semantic-interoperability.html"><span><strong>Read the semantics deep dive</strong> — Nushell, OSC 7501, CORBA, MIME and blocks</span><span>Read →</span></a></section>
<section id="execution"><h2>Composability without mandatory microservices</h2>
<p>WebAssembly makes code portable and isolated; WIT gives components typed contracts. BEAM supplies a different strength: reliable concurrent processes and supervision. Native libraries still make sense when tight loops or specialized hardware need maximum speed.</p>
<p>These are not competing universal foundations. The goal is to compose capabilities while selecting the execution boundary that fits the actual workload. Distribution should be optional, not a tax on every call.</p>
<a class="deep-dive-link" href="./execution-runtimes.html"><span><strong>Read the execution deep dive</strong> — Wasm, BEAM, FFI, verification and performance</span><span>Read →</span></a></section>
<section id="dbos"><h2>A distributed operating environment needs durable execution</h2>
<p>On July 29, Qian Li <a href="https://x.com/qianl_cs/status/2082517373626855626">asked Hashimoto about using durable workflows</a> for Superlogical's durable session layer; the exchange is preserved in the report with screenshot provenance. DBOS's original research proposed a database-oriented OS, and its commercial implementation offers Postgres-backed workflow checkpoints and queues.</p>
<p>Rex can restore sessions and relaunch supported programs. A durable workflow is a stronger and different guarantee: after a worker crash, completed steps can be reused and unfinished work can resume, subject to application cooperation and careful management of side effects.</p>
<p>Consider a coding agent waiting overnight for a human decision. In a durable computation model, the approval request and workflow progress persist even if the worker releases resources. The user could approve from a phone; a suitable worker would resume the activity. This calls for workflow scheduling as well as host placement and ordinary machine scheduling.</p>
<a class="deep-dive-link" href="./durable-computation.html"><span><strong>Read the durability deep dive</strong> — DBOS, recovery, scheduling and the proposed architecture</span><span>Read →</span></a></section>
<section id="sandboxes"><h2>Linux microVMs are the walls; Rex blocks are the work units</h2>
<p>Modern agent sandboxes converge on isolated Linux microVMs paired with credential brokers and egress proxies. That solves containment while preserving the Linux ecosystem—avoiding the clean-slate migration trap illustrated by TUNES—but leaves agent execution trapped inside raw byte-stream shells.</p>
<p>Keeping Linux (Ubuntu or declarative NixOS microVMs) as the isolation substrate while dispatching <strong>typed Work Units</strong> to Rex blocks separates deterministic builds, checks and lifecycle transitions from probabilistic LLM reasoning. Pairing local Erlang-style process supervision (such as zero-capability PID 1 inside microVMs, BEAM actors and Wasm hosts) with a Stonebraker/DBOS-style transactional fleet scheduler enables capability- and capacity-aware placement across runtimes without forfeiting the Linux ecosystem.</p>
<a class="deep-dive-link" href="./agent-sandboxes.html"><span><strong>Read the sandboxes deep dive</strong> — TUNES, microVMs, typed work units, hierarchical supervision and placement</span><span>Read →</span></a></section>
<section id="reading"><h2>Choose your depth</h2>
<div class="chapter-guide">
<a class="roadmap-card" href="./semantic-interoperability.html"><span class="roadmap-card-title">From streams to semantics</span><span class="roadmap-card-desc">Adoption economics, historical object systems, program status and typed exchange.</span></a>
<a class="roadmap-card" href="./execution-runtimes.html"><span class="roadmap-card-title">Execution and runtime design</span><span class="roadmap-card-desc">Portable components, native performance, BEAM and safe reuse.</span></a>
<a class="roadmap-card" href="./durable-computation.html"><span class="roadmap-card-title">Durability, scheduling and architecture</span><span class="roadmap-card-desc">DBOS, recovery semantics, placement and a staged experimental plan.</span></a>
<a class="roadmap-card" href="./agent-sandboxes.html"><span class="roadmap-card-title">Agent sandboxes &amp; typed work units</span><span class="roadmap-card-desc">TUNES migration lessons, Linux/NixOS microVMs, structured receipts and today's bottlenecks.</span></a>
<a class="roadmap-card" href="./research-notes.html"><span class="roadmap-card-title">Research notes and sources</span><span class="roadmap-card-desc">The X exchanges, companion collections, falsification criteria and future work.</span></a>
</div>
<p>The <a href="./report.html">full research report</a> preserves the complete synthesis in one reading view. The <a href="./rex-semantic-distributed-computing.md" download>canonical Markdown</a> is the source for future agents to extend.</p></section>
<section id="related"><h2>Companion research collections</h2>
<ul><li><a href="https://deepwatrcreatur.github.io/next-gen-code-forge/">The Workspace-Native Forge</a> — governance and forkable workspaces.</li><li><a href="https://deepwatrcreatur.github.io/agent-mesh-transport/">Agent Mesh Transport</a> — identity-addressed connections and sync.</li><li><a href="https://deepwatrcreatur.github.io/nix-infrastructure-research/">Nix Infrastructure Research</a> — declarative shared infrastructure facts.</li></ul>
<p>This volume focuses on the computation layer: what applications exchange, how they execute, and which state survives their current worker.</p></section>
"""
    page('index.html','From Multiplexer to Distributed Operating Environment','Rex, evolving semantics, portable computation and database-backed execution.',overview,overview=True,minutes=5)
    sem=render(bynum(1,2,3,4,5))
    page('semantic-interoperability.html','From Streams to Semantic Interoperability','Why specialized terminal standards can be the first step toward typed exchange, and what Rex blocks could learn from the web.',sem,minutes=12)
    runtime=render(bynum(6))
    page('execution-runtimes.html','Portable Computation Without a Microservices Tax','WebAssembly, BEAM, native code and the economics of language-independent component reuse.',runtime,minutes=6)
    dur=render(bynum(7,8,9))
    page('durable-computation.html','Durable Computation, Scheduling and Placement','DBOS and Rex: the distinction between session persistence, durable workflow execution and scheduling in a distributed system.',dur,minutes=12)
    sandboxes=render(bynum(12))
    page('agent-sandboxes.html','Agent Sandboxes, Linux MicroVMs and Typed Work Units','Why modern agent sandboxes stop at microVMs plus credential brokers, how Rex blocks layer above Linux without a TUNES migration wall, and the three-stage evolutionary pathway and explicit non-goals across microVMs, Wasm, BEAM and pgwire.',sandboxes,minutes=14)
    notes=render(byname('Evidence and origin of the conversation')+'\n'+bynum(10,11)+'\n'+byname('Conclusion','Selected primary sources and further reading','Handoff for future research agents'))
    page('research-notes.html','Research Notes, Sources and Open Questions','Historical anchors, companion volumes, questions for Superlogical and DBOS, and criteria for challenging the proposal.',notes,minutes=9)
    # Preserve the canonical report except for its header, which is rendered by page().
    status_start = preamble.index('**Status:**')
    full_body = render(preamble[status_start:]+'\n'+text[first_heading:])
    page('report.html','From Multiplexer to Distributed Operating Environment','Rex, evolving semantics, portable computation and database-backed execution.',full_body,full=True,minutes=52)

if __name__=='__main__':
    main()
