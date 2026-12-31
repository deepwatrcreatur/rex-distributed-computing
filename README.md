# Rex Distributed Computing

**From Multiplexer to Distributed Operating Environment**

Research synthesis on Rex, evolving semantics, portable computation, database-backed execution and agent sandboxes (30–31 December 2026).

[Read the research collection](https://deepwatrcreatur.github.io/rex-distributed-computing/)

This is independent exploratory research, not a Superlogical roadmap or benchmark. It is the computation-layer companion to [The Workspace-Native Forge](https://deepwatrcreatur.github.io/next-gen-code-forge/), [Agent Mesh Transport](https://deepwatrcreatur.github.io/agent-mesh-transport/) and [Nix Infrastructure Research](https://deepwatrcreatur.github.io/nix-infrastructure-research/).

## Reading guide

- [Overview](index.html) — a computation-first block environment in plain language.
- [Semantics](semantic-interoperability.html) — Nushell, OSC 7501, CORBA, the web, Rex blocks and typed exchange.
- [Execution](execution-runtimes.html) — Wasm, BEAM, native code and composability without mandatory networking.
- [Durability](durable-computation.html) — DBOS, scheduling, proposed architecture and experimental plan.
- [Sandboxes](agent-sandboxes.html) — TUNES migration lessons, Linux/NixOS microVMs, typed work units and why this is hard today.
- [Research notes](research-notes.html) — original exchanges, sources and open questions.
- [Full report](report.html) — the complete monograph.
- [Canonical Markdown](rex-semantic-distributed-computing.md) — source for future research agents.

## Preview or publish

The static pages work without external assets or a build step. GitHub Pages should serve the root of `main`.

```sh
python3 -m http.server 8000
```

If the canonical Markdown changes, regenerate the HTML using Python 3 and Pandoc:

```sh
python3 tools/build.py
```

Commit the rendered pages with the source. The overview is authored in the build script; technical chapters are generated from the canonical Markdown.
