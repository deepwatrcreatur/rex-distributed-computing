# From Multiplexer to Distributed Operating Environment

**Rex, evolving semantics, portable computation and database-backed execution**

Research synthesis and architectural proposal · 30 December 2026 – 1 January 2027

**Status:** Exploratory research, not a Superlogical roadmap, implementation specification or benchmark report. This document consolidates a sustained conversation about Nushell, Rex, OSC 7501, historical distributed object systems (including TUNES), the web, WebAssembly, Erlang/OTP, DBOS, and Linux microVM agent sandboxes. Its central purpose is to preserve the reasoning in a form that a human or another research agent can revisit, challenge and extend.

## Executive summary

The central question is not whether Unix should be replaced by an objectively better abstraction. It is how an ecosystem can move toward semantically composable, durable and distributed computation without requiring all its participants to change at once.

Mitchell Hashimoto's Superlogical begins with Rex, a persistent distributed terminal and application environment. The terminal is an entry point rather than necessarily the final architectural boundary. By supporting ordinary applications immediately, Rex can acquire users without requiring those applications to implement a new component system. Its emerging non-terminal blocks suggest a broader ambition: **computation exists as an independently addressable entity, while its presentation becomes optional and replaceable.**

OSC 7501 illustrates the strategy. It standardizes a small, useful piece of meaning—program status—inside the terminal transport already available to applications. Its adoption by the independent herdr-core project demonstrates that an interoperability standard can achieve meaningful penetration without adoption of Rex itself. But extending the terminal independently for every semantic capability risks accumulating a new legacy. The next challenge is to generalize the exchange layer while preserving these useful adapters.

The web provides a stronger migration precedent than a wholesale CORBA revival. URLs, media types, content negotiation, binary transport and extensible representations enable exchange before everyone agrees on rich semantics. The WebAssembly Component Model adds portable implementation and language-independent typed interfaces. Neither entails mandatory distributed microservices. Native code, Wasm, BEAM and existing processes can be appropriate for different kinds of computation.

Finally, a distributed operating environment needs to know not only what a block is and how to interact with it, but when and where it should execute, what survives a failure, and what happens when it waits for a person. The DBOS research program and its commercial durable-execution successor supply a missing architectural dimension: database-backed state, durable queues, checkpoints and recoverable workflows.

**Working thesis:** Rex could evolve into a computation-first distributed environment through a sequence of individually useful upgrades: persistent sessions → portable semantic status → generalized typed exchange → runtime-independent blocks → durable logical execution and resource-aware placement. The steps after present capabilities are proposals, not established commitments.

## Reading guide

1. [The architectural disagreement](#1-the-architectural-disagreement)
2. [OSC 7501 as an adoption strategy](#2-osc-7501-as-an-adoption-strategy)
3. [Historical lessons: CORBA, Plan 9 and the web](#3-historical-lessons-corba-plan-9-and-the-web)
4. [What is a Rex block?](#4-what-is-a-rex-block)
5. [From specialized terminal protocols to semantic exchange](#5-from-specialized-terminal-protocols-to-semantic-exchange)
6. [Wasm, BEAM, native code and the economics of reuse](#6-wasm-beam-native-code-and-the-economics-of-reuse)
7. [DBOS, durable workflows and scheduling](#7-dbos-durable-workflows-and-scheduling)
8. [Proposed architecture](#8-proposed-architecture)
9. [An incremental research and implementation plan](#9-an-incremental-research-and-implementation-plan)
10. [Connections to the existing research collection](#10-connections-to-the-existing-research-collection)
11. [Outstanding questions and falsification criteria](#11-outstanding-questions-and-falsification-criteria)
12. [Agent sandboxes, Linux microVMs and typed work units](#12-agent-sandboxes-linux-microvms-and-typed-work-units)

## Evidence and origin of the conversation

The following public conversations are useful historical anchors.

| Date | Source | Relevance and evidence quality |
| --- | --- | --- |
| 29 July 2026 | [Qian Li's reply to Hashimoto on X](https://x.com/qianl_cs/status/2082517373626855626) | In the supplied screenshot, Li congratulates Hashimoto and asks whether durable workflows could serve Superlogical's session layer. Anwer Khan replies in support, connecting the idea to Stonebraker's argument for placing state in databases. The direct X page was not retrievable; the screenshot is the evidence for the exchange. |
| 6 October 2026 | [Hashimoto: A Terminal Protocol for Program Status](https://mitchellh.com/writing/program-status-osc7501) | Primary technical rationale for a generic semantic status signal using the existing PTY channel. |
| December 2026 | [Superlogical: Rex is now available to everyone](https://www.superlogical.com/updates/rex-available-to-everyone) | Public release and scripting/agent interaction capabilities. |
| 21 December 2026 | [Hashimoto's demonstration of non-terminal blocks](https://x.com/mitchellh/status/2135139540893577598) ([indexed mirror](https://teapawt.org/mitchellh/status/2135139540893577598)) | Filesystem and data-viewer blocks implemented through the Block SDK; structured calls, cross-host drag-and-drop and optional UI paradigms. Replies also indicate ambitions beyond tmux, with Plan 9 and NeWS as suggestive comparisons. Treat public statements as ambition, not completed implementation. |
| December 2026 | [Anwer Khan's X discussion](https://x.com/deepwatrcreatur/status/2137914892631802058) | Prompted discussion of HSVSphere's critique of existing computing abstractions and Hashimoto's pragmatic engineering philosophy. The supplied screenshot and conversation, not a complete retrieved thread, underpin the interpretation here. |
| December 2026 | [herdr-core documentation](https://herdr.dev/core/) and [source repository](https://github.com/herdrdev/herdr-core) | Independent, documented consumption of OSC 7501 and exposure of semantic status through an API. |
| 1995–2003 (revisited 31 Dec 2026) | [François-René Rideau, *Why a New OS?* (TUNES)](https://tunes.org/papers/WhyNewOS/WhyNewOS.html) | Historical critique of file/process/application silos and manual persistence/distribution; informs Section 12's analysis of why modern agent sandboxes default to Linux microVMs with credential brokers instead of clean-slate reflective runtimes. |
| 31 December 2026 | [Luc Perkins's preview of `stead` on X](https://x.com/lucperkins/status/2138753711962755229) | In the supplied screenshot, Perkins previews `stead`, a `systemd` replacement featuring Erlang-style supervisor trees, TOML config, zero-capability services by default and a single CLI/TUI, running PostgreSQL 18.7 and `/nix/store` migration scripts inside an `aarch64` Linux VM. The direct X page was not publicly retrievable; the screenshot is the evidence for the observation. |

The discussion also included a screenshot of a post about the Blood programming language and the cost of developing or auditing its cryptography. This report treats that as motivation for a general question about cross-language component reuse. It does **not** establish whether Blood reimplements cryptographic primitives or instead audits its integration, and the exact post URL was not supplied. Similarly, the observation that Hashimoto sometimes recommends a technically less attractive solution for the customer's sake is an interpretive premise of the thread, not a verified verbatim quotation.

## 1. The architectural disagreement

### Nushell: semantics instead of presentation

Unix pipes are fundamentally byte streams, not necessarily text streams. Historically, however, much of the command-line ecosystem exchanges human-readable text that machines must parse again.

Nushell's argument is that information should remain structured while it flows through a pipeline. The familiar example is sorting process records by a numeric CPU field rather than inferring columns from a human-readable table.

```nu
ps | where cpu > 10 | sort-by cpu --reverse
```

This improves inspection, filtering, transformation and automation. But it is not a universal object runtime. Its native commands exchange Nushell values; external applications still communicate using bytes through conventional process interfaces. A binary value is not automatically an image with an understood set of operations. See the [Nushell pipeline documentation](https://www.nushell.sh/book/pipelines.html).

The premise that Nushell has relatively limited adoption is based on our discussion, not a quantified adoption study. Its apparent lack of ubiquity does not disprove the underlying argument. It suggests that replacing the data model incurs ecosystem costs: existing scripts, documentation, habits, external utilities and schemas cannot all migrate simultaneously.

### Rex: location-independent interaction first

Rex addresses a different problem: why should the machine on which a program runs determine how a human or agent interacts with it?

A traditional SSH session usually exposes a remote terminal. Rex adds persistent server-managed sessions, programmable control, multiple hosts and clients, and the ability to act across host boundaries. The [CLI documentation](https://www.superlogical.com/rex/docs/reference/cli) describes launching blocks on named hosts, opening remote files locally, and forwarding localhost URLs, including login callbacks.

Rex retains useful existing infrastructure. A PTY and a terminal application remain perfectly legitimate components. But access to computation is no longer synonymous with a single SSH session.

The strongest architectural critique is that **network transparency does not imply semantic transparency**. Making a program usable remotely does not necessarily make its outputs addressable, machine-understandable or composable with other programs. A collection of superb remote applications could still consist of semantic silos.

| Dimension | Traditional Unix | Nushell | Rex |
| --- | --- | --- | --- |
| Primary contribution | Composable byte streams and processes | Structured values and transformations | Persistent distributed application interaction |
| Installed-base compatibility | Foundational | Mixed at boundaries | Strong for terminal applications |
| Location transparency | Not inherent | Not its central purpose | Central product goal |
| Typed data exchange | Conventions layered above pipes | Core within Nu | Structured APIs emerging; general contract still to be established |
| Durable computation | Application-specific | Application-specific | Session persistence and app resume, not universal workflow durability |

These are complementary projects. Nushell could itself be one participant in a block ecosystem.

### The more radical objection

Our interpretation of HSVSphere's critique is that data and code should not always require separate applications, presentation streams and ad hoc protocols to interact. This recalls Smalltalk, Lisp environments, live objects and programmable distributed systems. A spreadsheet or screenshot should be manipulable independently of the application that happened to present it.

The intellectual merit is substantial. The difficulty is the transition. A live object can also be more difficult to sandbox, version, replicate and inspect safely than inert data. A general architecture should distinguish portable values from executable capabilities rather than assume that treating all code and data identically is desirable.

## 2. OSC 7501 as an adoption strategy

OSC 7501 supplies semantic information about an application's activity, such as working, waiting for input, completion or failure. A supervising program can react to reported state instead of scraping spinners, prompts or screen text.

Consider an illustrative structured equivalent:

```json
{
  "state": "blocked",
  "kind": "permission",
  "app": "terraform",
  "message": "Apply changes?"
}
```

The actual OSC protocol uses terminal escape sequences and defined fields, not JSON. See [Hashimoto's specification rationale](https://mitchellh.com/writing/program-status-osc7501) and the [Rex Program Status Protocol documentation](https://www.superlogical.com/rex/docs/build/program-status).

If every application already had access to a common typed event bus, this information could be published directly on that bus. An individual terminal escape protocol would be unnecessary *inside that participating ecosystem*. The semantics still require standardization, and publishers and subscribers still need a transport, addressing, authorization and lifecycle conventions.

### Why the specialized protocol won a quick victory

A general event system would have required applications to locate a bus, authenticate, handle network or container boundaries and maintain integrations. OSC 7501 can inherit the connectivity and context of the PTY. There is little new infrastructure to deploy.

The counterfactual is especially useful:

| | OSC 7501 | Generalized semantic event channel |
| --- | --- | --- |
| Initial integration | Emit and consume a small protocol | Adopt common transport and event contracts |
| Existing terminal ecosystem | Immediately relevant | Adapters or native integration needed |
| Semantic scope | Program status | Arbitrary typed events |
| Adoption requirement | A producer and a consumer | More infrastructure and coordination |
| Long-run architectural ceiling | Specialized | Higher, if shared conventions emerge |

The independent [herdr-core](https://github.com/herdrdev/herdr-core) project is a concrete vindication of the low-coordination approach. It explicitly uses application-reported OSC 7501 state and exposes it through its own API. It does not need to adopt Rex's runtime. Earlier [Herdr discussion #5106](https://github.com/herdrdev/herdr/discussions/5106) describes the problem with screen heuristics; [discussion #5554](https://github.com/herdrdev/herdr/discussions/5554) proposes OSC 7501 as a generic status source.

This proves that a competing terminal ecosystem can reuse the semantic convention. It does not establish quantitatively that OSC 7501 was the uniquely optimal protocol or that Rex itself will win the market.

### Worse is Better—but not quite Gabriel's version

Richard Gabriel's [The Rise of Worse is Better](https://www.dreamsongs.org/RiseOfWorseIsBetter.html) distinguishes a philosophy emphasizing implementation simplicity from one emphasizing comprehensive and consistent design. Unix and C embodied the pragmatic path in his comparison.

Hashimoto appears to make a related but distinct trade-off: accepting architectural compromise and even considerable internal complexity to simplify the customer's experience. Remote file opening and transparent localhost forwarding are examples. The benefit arrives before users have to subscribe to a new theory of computing.

The crucial distinction is **static pragmatism** versus **evolutionary pragmatism**:

- Static pragmatism keeps extending the existing architecture indefinitely.
- Evolutionary pragmatism preserves immediate compatibility while establishing internal abstractions that can accommodate future, richer interfaces.

OSC 7501 is therefore best understood as standardizing useful semantics before creating a universal semantic transport. The semantic vocabulary can survive a later change in its delivery mechanism. Treating it as an adapter into a general typed event system would preserve its achieved interoperability while avoiding a permanent commitment to escape codes.

## 3. Historical lessons: CORBA, Plan 9 and the web

### Why earlier ambitious object systems struggled

Smalltalk unified objects and behaviour inside a compelling development environment. Plan 9 pursued network-transparent resources through names and the 9P protocol; see the [Bell Labs overview](https://9p.io/plan9/about.html). CORBA used language-independent interface descriptions and object brokers to make remote method calls. GNOME's ORBit and Bonobo adapted this tradition to desktop components; KDE's DCOP and the later D-Bus ecosystem favored more limited message-based IPC.

These histories are not simply failures. COM, CORBA and related techniques have substantial enterprise legacies. The more precise observation is that they did not displace the prevailing model of general-purpose computing wholesale.

There were several recurring hazards:

- A sophisticated platform provided limited value until other applications implemented its interfaces.
- Shared object models imposed language, tooling and interface coordination costs.
- A remote call looks like a local call but has different latency, failure and consistency characteristics.
- Object lifecycles, distributed security, version compatibility and reference management became infrastructure problems in their own right.
- A theoretically elegant architecture could lose to a less complete one with a lower migration threshold.

Distributed systems cannot hide partial failure simply by making syntax uniform. A useful transparency layer hides irrelevant location details; it exposes meaningful failure, cost and security boundaries.

### The web's more successful compromise

The web standardized access to resources without requiring a universal object hierarchy or runtime. The original architecture was oriented toward linked documents ([CERN's history of the web](https://home.cern/science/computing/the-birth-of-the-web/short-history-web/)); it became a general application platform incrementally.

HTTP media types and content negotiation are particularly valuable. The same protocol can deliver a PNG, JSON record, PDF or unknown binary representation. A consumer can negotiate a familiar representation, and an intermediary can store or forward bytes it does not understand. See [RFC 9110, HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), especially sections 8.3 and 12.

MIME is not a complete type system. A declaration of `application/json` says little about whether a document represents an agent status record or a temperature reading. Unknown formats can be transported, but meaningful operations require agreement on schemas, identifiers or interfaces. Data must still be validated.

Browsers also demonstrate efficient transfer and structured interoperation in other contexts: [structured clone](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Structured_clone_algorithm), [transferable objects](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Transferable_objects), Blob, Workers and IndexedDB. Structured clone is a browser/runtime mechanism, not a general network wire protocol, and cannot preserve arbitrary functions or class behaviour.

The web is attractive precisely because it offers degrees of participation: immediate resource exchange at the bottom, more sophisticated behaviour above it. This is the migration strategy to emulate, not necessarily the entire browser rendering stack.

## 4. What is a Rex block?

Hashimoto's [December 21 demonstration](https://x.com/mitchellh/status/2135139540893577598) provides evidence that a block is not merely another terminal pane. His examples are a filesystem browser and a data viewer registered at runtime using the Block SDK. The demonstration describes custom structured methods and multiple presentation paradigms, without relying on a PTY, shell or child process. Fully graphical paradigms are described as future-facing.

The [Rex CLI reference](https://www.superlogical.com/rex/docs/reference/cli) already documents creating blocks by flavor, supplying JSON options, addressing blocks and choosing a host that provides the relevant flavor.

A browser tab is mainly a user-facing container for a browsing context. Modern browsers can of course run computation locally, host workers, use background processes, persist state and act without user-visible pages. Conversely, not every block must be a long-running computational process. Some may represent resources, tunnels or stateless capability endpoints.

But there is a useful reversal of architectural emphasis:

```text
Classical web:       resource / server computation -> HTTP -> browser presentation

Computation-first:  block identity + computation + state + interfaces
                                      |
                       +--------------+---------------+
                       |              |               |
                   native UI      another block      no UI
```

A block is potentially a computational entity that can be observed and interacted with through several presentations, rather than a presentation container to which computation is attached.

| Historical abstraction | What it contributes to the block idea |
| --- | --- |
| Browser tab | An interchangeable human-facing interaction surface |
| Process | Executing program, with resources and isolation |
| Actor / OTP process | Identity, messages, state and supervision |
| Live object | State, behaviour and methods |
| Wasm component | Portable implementation and typed interface |
| Plan 9 resource | Location-independent naming and access |
| Durable workflow | Stable logical identity spanning worker failures |

The crucial distinction is logical identity versus physical execution. A process ID refers to a particular runtime instance. A block ID could identify an ongoing activity across reconnections or, with further work, reconstruction and migration. This latter property is a proposed extension—not a claim that Rex currently migrates arbitrary processes.

The public statements accompanying the non-terminal demonstration are unusually suggestive. Hashimoto refers to Windows, macOS and Linux distributions as competitors, and welcomes the Plan 9/NeWS comparison. These remarks support considering Rex as a possible distributed operating environment rather than merely a terminal replacement. They do not demonstrate that a new kernel, universal type system or cluster scheduler exists.

## 5. From specialized terminal protocols to semantic exchange

### Screenshot case study

Kitty graphics defines mechanisms for sending pixel data, locating files/shared memory and placing or managing images in a terminal; see the [graphics protocol](https://sw.kovidgoyal.net/kitty/graphics-protocol.html). This is an excellent backward-compatible solution to terminal rendering. But an image rendered in a terminal is not thereby a first-class, independently transferable semantic object. Cross-host path references also need special treatment because remote clients cannot assume access to the same filesystem.

The real goal is to take a screenshot on a Mac and send it to a NixOS coding agent, an iPad viewer, an image-processing component or a database without every consumer implementing terminal graphics.

A possible exchange envelope:

```json
{
  "id": "artifact:01-example",
  "content_type": "image/png",
  "size_bytes": 123456,
  "digest": "sha256:<content-hash>",
  "origin": "block:browser-mac",
  "representation": {
    "width": 1920,
    "height": 1080
  }
}
```

This is a proposal, not the actual Rex protocol. The payload can be inline for small items, streamed or represented by an authorized blob reference for larger ones. A content hash verifies integrity but does not grant access or establish provenance. The receiver negotiates acceptable representations, and only authorized clients may retrieve the artifact. A legacy terminal can render the image through a Kitty adapter.

The benefit is separating the image itself from instructions for displaying it.

### Five separate contracts

| Contract | Example | Mechanism |
| --- | --- | --- |
| Generic exchange | Route, retrieve, store, stream | Message envelope and transport |
| Representation | PNG, JSON, Arrow record batch | Media type and encoding |
| Semantic structure | Program status v1, build result v2 | Versioned schema or typed interface |
| Behaviour | Approve, cancel, resize, query | Explicit, discoverable capability |
| Authority | Who may read or invoke it? | Authentication, scoped authorization and audit |

Negotiating content types is important, but would not alone have eliminated OSC 7501. A generalized channel must also provide asynchronous subscriptions, event ordering or sequence numbers, reconnect behaviour and publisher identity. A status signal must not be treated as authorization to approve the action that the signal describes.

A practical design would preserve both events and snapshots. Events allow live updates; snapshots allow a client to reconnect and learn the latest state without replaying the entire history. Durable workflow events are a separate stronger guarantee than transient UI notifications.

### Preserve adapters, not artificial boundaries

| Existing mechanism | Generalized counterpart |
| --- | --- |
| OSC 7501 | Program-status event and state snapshot |
| Kitty graphics | Image artifact + optional terminal renderer |
| Clipboard conventions | Typed transferable value with access policy |
| File transfer | Blob or file reference with explicit lifetime |
| App-specific JSON RPC | Discoverable, versioned operations |
| Terminal resume command | Resume descriptor or durable execution ID |

Rex's custom structured APIs might offer a starting point for such an evolution. Whether the Block SDK will offer a common object registry, representation negotiation and asynchronous event model across third-party blocks remains an empirical question. An API-per-block can still lead to tight semantic coupling even if it avoids terminal parsing.

There is also a distinction between exchanging inert data and sharing live behaviour. Portable values can remain inspectable and safe to store; capability references can be revoked, authenticated and invoked explicitly. Do not execute an arriving artifact just because it advertises an executable media type.

## 6. Wasm, BEAM, native code and the economics of reuse

### What would make a new programming language economical?

The Blood discussion exposes an important cost that code-generation improvements do not necessarily eliminate: verification and security assurance.

If a new language requires recreating cryptography, compression, networking or data-processing libraries, each ecosystem must independently implement, verify, maintain and patch capabilities the industry already has. FFI is an established partial solution. A richer interoperable component model could reduce this repeated work, preserving more of the accumulated engineering assurance across language boundaries.

Cryptography is a stringent example. Reuse an audited native implementation or encapsulate it behind an explicit typed capability. Do not assume that the calling language inherits the audit automatically: memory handling, secure randomness, key ownership, nonce discipline, protocol composition, compiler assumptions, side channels and deployment still need evaluation. Even Web Crypto in browsers does not make arbitrary applications secure. The [WASI cryptography proposal](https://github.com/WebAssembly/WASI-crypto) illustrates the idea of imported crypto capabilities; its interface and implementation maturity must be checked rather than assumed universal.

### Is WebAssembly a design that will last?

Wasm emerged from browser needs and earlier experiments such as asm.js, but its architecture is not simply JavaScript extended. Core WebAssembly is a low-level, portable virtual instruction set with precisely defined semantics and isolation boundaries. It has no inherent dependency on the DOM, HTTP or JavaScript. See the [core specification introduction](https://webassembly.github.io/spec/core/intro/introduction.html).

Its long-term appeal is that it standardizes comparatively little at the bottom:

- Compilers can target it from different languages.
- Portable code can be executed by different hosts.
- Host imports determine access to environment capabilities.
- It supports sandboxed plugins and embeddable computation.
- Ahead-of-time or just-in-time compilation permits performance-oriented implementations.

It deliberately omits an opinionated architecture for distributed computing. That restraint may be a source of longevity. There is more uncertainty about the portability and maturity of higher-level host APIs, asynchronous conventions and the Component Model across languages.

The [Wasm Interface Type language (WIT)](https://component-model.bytecodealliance.org/design/wit.html) describes typed component contracts; the [Canonical ABI](https://component-model.bytecodealliance.org/advanced/canonical-abi.html) defines cross-component calling conventions. These are promising because they let implementations interact without sharing the same source language. WIT does not itself define application behaviour, a network protocol or a universal vocabulary.

Wasm has independent adoption incentives—web execution, portable plugins and isolation—even before widespread adoption of WIT or a universal semantic ecosystem. This gives it an evolutionary opportunity distinct from a top-down distributed object standard.

### Why BEAM is not simply an alternative to Wasm

Erlang/OTP offers a much more opinionated engineering model for concurrent, fault-tolerant distributed computation. The BEAM runtime schedules lightweight processes; OTP provides established patterns for supervision, messaging, lifecycle and failure recovery. See [Erlang's supervisor documentation](https://www.erlang.org/docs/25/man/supervisor.html).

| Property | Wasm / Component Model | BEAM / OTP |
| --- | --- | --- |
| Central abstraction | Portable executable module or typed component | Lightweight communicating process |
| Concurrency and scheduling | Runtime/host-dependent infrastructure | Fundamental process model |
| Distributed messaging | Implementation or framework responsibility | Built-in distributed Erlang facilities |
| Recovery | Host, application or workflow system | Supervised process restart |
| Security | Sandbox and host capabilities | Fault isolation, not a hostile-code sandbox by default |
| Native/hardware-intensive work | Possible; ISA and host boundaries matter | NIFs, ports or external services often used |
| Durable logical state | Not inherent | Not inherent; must be persisted separately |

BEAM is a more complete model of how concurrent computations should cooperate and recover. Wasm is deliberately a thinner execution substrate. Neither needs to govern the entire system.

Blocks could be hosted by BEAM, native processes or a Wasm runtime, provided their externally visible interfaces and lifecycle contracts are compatible. A BEAM application could supervise a set of Wasm plugins, or a native agent could run a performance-sensitive library directly. The two systems answer different questions.

### Avoid the microservices trap

Semantic composition is a logical design choice. Network distribution is a physical deployment choice. They should not be conflated.

| Boundary | Typical relative overhead | Appropriate use |
| --- | --- | --- |
| Native static linking | Lowest; optimization may inline calls | Tight loops, cryptographic primitives |
| Native FFI/dynamic linking | Low | Reuse mature libraries under compatible ABI |
| In-process Wasm component | Variable; validation, ABI conversion, memory isolation | Portable modules and sandboxed plugins |
| Local IPC or shared memory | Variable; synchronization and isolation | Independent failure/security domains |
| Remote RPC | Network, serialization, retries and tail latency | Coarse operations with a concrete distribution benefit |

A 2019 [USENIX study of browser Wasm and native code](https://www.usenix.org/conference/atc19/presentation/jangda) reported mean slowdowns of 45% in Firefox and 55% in Chrome for its SPEC CPU workload. This is a historical, workload-specific result, not a current estimate for Wasmtime, Wasm components or all Wasm applications. New runtimes and hardware must be measured separately.

Calls that move large buffers, repeatedly enter a sandbox, miss native SIMD or dedicated CPU features, or invoke many tiny remote operations may be particularly costly. Bulk operations, well-chosen interface granularity, shared buffers where safe, and native host capabilities can reduce these costs. The native C ABI remains a serious benchmark. LLVM/LTO may enable optimization across compatible compilation units but is not itself a universal typed component interface.

A good architecture allows a typed capability to be implemented natively, in Wasm, behind an isolated local process or remotely as appropriate. It should disclose execution locality and failure semantics rather than pretending all calls have the cost or reliability of a local function. Compile-time composition and in-process calls should remain available where trust and performance permit.

## 7. DBOS, durable workflows and scheduling

### The missing architectural layer

Qian Li's [July 29 reply](https://x.com/qianl_cs/status/2082517373626855626) explicitly connected Superlogical's durable sessions to DBOS's work on durable workflows. Khan's response connected this to Stonebraker's view of the database as an appropriate place for system state.

Li was advised at Stanford by Christos Kozyrakis, completed her PhD in 2023 and collaborated closely with Stonebraker and Matei Zaharia; she is now DBOS co-founder and CEO ([her professional website](https://qianli.dev/)). Calling her Stonebraker's doctoral student would be imprecise.

In their 2021 paper, [DBOS: a DBMS-oriented operating system](https://doi.org/10.14778/3485450.3485454) ([MIT open-access copy](https://dspace.mit.edu/entities/publication/efdfc746-84d7-4870-93a4-850fd9a091ea)), Athinagoras Skiadopoulos, Li and coauthors argue for storing operating-system state in a distributed transactional DBMS. File metadata, scheduling facts, messages and other system services become database-managed information. The database supplies transactional coordination, queryability and high availability rather than forcing every subsystem to reinvent them.

The [MIT CSAIL project description](https://www.csail.mit.edu/research/dbos-database-oriented-operating-system) and [Stonebraker's Berkeley talk abstract](https://eecs.berkeley.edu/230426-2/) articulate the larger operating-system ambition. The research prototypes and early results are evidence for investigating the architecture, not proof that arbitrary interactive applications should store all their hot state in SQL.

### Research OS versus commercial DBOS

The present [DBOS architecture](https://docs.dbos.dev/architecture) is more incremental. An application's worker processes use PostgreSQL to persist workflow inputs and completed steps. A crashed workflow re-enters its function with saved inputs, reuses recorded step outputs and continues at an unfinished step. Queues distribute work, with concurrency and rate controls; versioning helps avoid recovery using incompatible code. Multi-worker recovery also requires coordination.

This is another independently useful adoption strategy: software can gain reliable jobs and workflow execution using an existing database, without moving to an experimental new operating system. In this respect, DBOS and Rex share more than a nameable architectural intersection: both aim high while presenting a narrower initial product.

DBOS is not a CPU scheduler, generalized process-migration system or automatic checkpoint facility for arbitrary application memory. It cannot recover arbitrary side effects by magic.

### Three different meanings of scheduling

| Layer | Decision | Natural implementation |
| --- | --- | --- |
| CPU/runtime | Which runnable computation gets CPU time? | Linux/macOS scheduler; BEAM schedulers |
| Cluster placement | Which eligible machine should host work? | Resource-aware placement and admission controller |
| Durable workflow | Which operation is ready; when should it retry or resume? | DBOS-style queue, workflow and checkpoint state |

The higher layers need not replace the lower ones. Fast local scheduling and hot memory operations should remain near execution. The durable control plane should hold consequential decisions that must survive crashes or be shared across hosts; it should not require a transaction for every keystroke, actor message or computation instruction.

Cluster placement introduces problems that user interaction alone does not solve: architecture and OS compatibility, available GPUs, memory, network cost, workspace locality, data sovereignty, sandbox capability, quotas, latency and host trust. A scheduler must select a host that actually satisfies the block's requirements. A native macOS block cannot necessarily migrate to an arbitrary Linux host.

### Five meanings of persistence

| Guarantee | Failure survived | What it does not guarantee |
| --- | --- | --- |
| Client reconnection | Mobile app closes, device roams | Server survives |
| Persistent live process | Human disconnects | Host crash preserves process memory |
| Session restoration | Multiplexer server restarts | Every app operation resumes exactly |
| Durable workflow | Worker fails between steps | Arbitrary memory or external effects restored |
| Process/VM checkpoint | Compatible runtime or VM restored from snapshot | Portable migration and universal side-effect consistency |

This distinction is particularly relevant because Rex already documents [Session Restore](https://www.superlogical.com/rex/docs/features/session-restore) and a separate [Program Resume Protocol](https://www.superlogical.com/rex/docs/build/program-resume).

If a Rex client restarts, the server can present its previously retained state. If the server restarts, it restores sessions and layouts and may relaunch participating applications using their resume descriptors or trusted detection rules; otherwise it restores a shell. The docs describe application-level recovery, including re-opening a Claude Code conversation under supported conditions. They do not promise restored arbitrary memory or exactly-once execution. Reported commands can be security-sensitive, which is one reason Rex applies trust rules.

This is a natural intermediate stage between a durable user session and a durable computation. A block could expose an explicit recovery class rather than every block claiming the same guarantee.

### Example: an agent awaiting approval

1. A coding agent analyzes a repository and produces a patch. Store the patch as an immutable artifact tied to the repository revision.
2. Test execution is a workflow step. Store the result durably.
3. The workflow reaches an approval boundary. Persist the request, proposed action digest, authorized approver rule, deadline and stable workflow ID.
4. OSC 7501 can signal that the agent is blocked. A new typed channel can expose the identical state. The UI displays it on any connected device.
5. The worker may release resources if the workflow model supports waiting without holding a worker. This is different from merely keeping a PTY alive.
6. A properly authorized user approves the exact action. The decision is recorded and delivered durably to the workflow.
7. The workflow continues on an eligible worker, subject to the same workspace and permission constraints.
8. If the worker fails after an external write, recovery must reconcile the effect before repeating it.

The consequences of step 8 are critical. DBOS checkpoints protect completed steps; a crash between an external side effect and the database checkpoint can cause a step to run again. Idempotency keys, transactional writes with checkpoints, reconciliation, fencing tokens or compensating operations are required as applicable. A Git push, external deployment or payment cannot be declared exactly-once merely because a workflow engine records state.

The 2026 paper [Consistency and Correctness in Data-Oriented Workflow Systems](https://vldb.org/cidrdb/papers/2026/p9-stonebraker.pdf), by Stonebraker, Xinjing Zhou, Peter Kraft and Li, extends the research toward workflow correctness and compensation. This is important for agents that repeatedly invoke tools with real effects.

The deepest synthesis is that a computation-first environment should be able to make **waiting itself durable**. An agent that awaits an approval is not just a parked terminal; it can be a durable logical activity whose UI, worker and execution site can vary.

## 8. Proposed architecture

A distributed block environment should separate identity, presentation, semantic exchange, execution and recovery. This proposal is neutral about whether Rex itself, independent projects or a composition of them provides each layer.

```text
                     Mobile / desktop / agent clients
                   Native UI | TUI | API | optional headless
                                    |
                  BLOCK IDENTITIES & APPLICATION INTERACTION
                          Rex-like workspace fabric
                                    |
                  SEMANTIC EXCHANGE: VALUES / EVENTS / CAPABILITIES
               MIME + schemas / WIT-like interfaces + object references
                     OSC 7501, Kitty, POSIX as adapters
                                    |
                   DURABLE CONTROL PLANE & PLACEMENT
              DBOS-like workflow checkpoints / queues / leases
                    resource constraints / authorization / audit
                         /              |              \
                        /               |               \
                 native / POSIX       BEAM/OTP        Wasm runtime
                 existing apps        actors          components
                  Linux/macOS       supervision       sandboxing
                         \              |              /
                         HOSTS, VMs, SANDBOXES, HARDWARE

      Data plane: direct local calls, bulk streaming, authorized artifact blobs
      Network where needed: authenticated transport, multiplexing, reconnect
```

The diagram describes a conceptual separation of concerns, not a required linear path for every call. In-process code must not have to traverse a central network or database service for local functions.

### Design principles

1. **Logical identity is independent of presentation.** A block can have one, several or no user interfaces.
2. **Semantics are independent of encoding.** OSC and Kitty adapters can map into richer objects and events.
3. **Representation is negotiated, not universally imposed.** Unknown values can be carried or stored; richer interpretation is opt-in.
4. **Composition is not distribution.** Prefer local calls when trust, locality and performance permit.
5. **Execution is runtime-neutral.** Native code, Wasm, BEAM, standard processes and isolated VMs each earn their place.
6. **Durability is explicit.** Declare the recovery model; only participating workflows offer checkpoint semantics.
7. **Authority is distinct from possession.** Block IDs, session status and content hashes do not confer permission. Capabilities must be authenticated, scoped and revocable.
8. **The control plane is not the hot data plane.** Use durable database transactions for scheduling and consequential state; keep terminal output, image payloads and high-volume streams off the transactional critical path.
9. **Network transparency must not conceal failures.** Report disconnection, unavailable state, stale replicas, retry ambiguity and incompatible versions.
10. **Independent usefulness is the adoption criterion.** Each improvement should help users even if the next layer never arrives.

### Example of a block descriptor (illustrative, not a Rex API)

```yaml
id: block:review-agent-example
kind: coding-agent
interface_version: 1
presentation: [native-ui, terminal, headless]
produces:
  - application/vnd.example.program-status+json
  - image/png
  - text/x-diff
accepts:
  - image/png
  - application/vnd.example.review-request+json
execution:
  candidates: [native-process, supervised-worker]
  requires: [workspace-access, git]
  recovery: durable-workflow
authority:
  read_artifacts: scoped
  approve_deploy: independent-human-required
```

This is an interface and policy sketch. A real contract would define error semantics, validation, version negotiation, event delivery, storage lifetimes, identity, access, replay protection, quotas and resource placement. A block's self-description is not trusted merely because it is formatted as YAML.

A database-backed registry might store block identities, worker leases, workflow checkpoints, desired state and authorization history. Large immutable artifacts should reside in a suitable blob store, with content digests and policy metadata in the registry. Highly available control planes need quorum/partition semantics; during ambiguous ownership, fencing should prevent two workers from executing the same non-idempotent operation.

## 9. An incremental research and implementation plan

The following is a progression of experiments, not a forecast of Superlogical's roadmap.

| Stage | Independent benefit | Minimal experiment | Decision gate |
| --- | --- | --- | --- |
| 0. Persistent remote sessions | Mobile and multi-host agent supervision | Disconnect/reconnect to a normal process; compare Rex and Herdr-core | No loss of reachable live state |
| 1. Semantic status | Remove fragile screen scraping | Observe OSC 7501 in Rex and herdr-core from the same test producer | Consistent working/blocked/done transitions; known fallback |
| 2. Typed artifacts | Share screenshots and build results without terminal encoding | Two blocks exchange PNG + JSON using one typed envelope; keep Kitty adaptation | Stored/forwarded unknown media without bespoke transport |
| 3. Capability interfaces | Discover and invoke safe operations | One native and one Wasm component expose equivalent read-only contracts | Type/version errors handled; access control enforced |
| 4. Durable workflows | Resume queued agent work after worker failure | DBOS-backed task records test results and waits for approval | Recovery reuses completed checkpoints; duplicate-effect test passes |
| 5. Resource-aware placement | Work runs on suitable hosts | Label hosts by OS, workspace, RAM, GPU and trust; queue jobs accordingly | Ineligible workers never execute; safe handling of partitions |
| 6. Performance and isolation | Preserve native speed and control security boundaries | Compare native FFI, Wasm, local IPC, and remote calls | No unnecessary boundaries; meet workload-specific budget |

A useful local pilot for the Khan homelab would involve one NixOS execution host, a Mac or mobile Rex client, a separate worker (optionally BEAM-supervised), and PostgreSQL for the durable workflow state. A browser screenshot, Git patch and test report would exercise data exchange; an approval request would exercise semantic status; a forced crash would exercise recovery.

### Proposed failure-injection and performance tests

- Disconnect the iPad or Pixel from Wi-Fi during an active agent run; distinguish client reconnect from worker restart.
- Kill a worker after a completed checkpoint, and separately after an external operation but before recording completion.
- Attempt two workers on a partitioned control plane; enforce lease ownership/fencing for effects.
- Revoke artifact access before a mobile client reconnects. Ensure that an old object reference does not give new access (already-downloaded copies are a separate issue).
- Send malformed and oversized artifacts and untrusted status messages; validate, limit and quarantine as appropriate.
- Pass the same screenshot or structured record across local/native, Wasm and network boundaries. Measure copies, payload bytes, CPU usage, memory, p50/p95/p99 latency and throughput.
- Verify schema versioning, duplicate events, snapshots after reconnection, and the ability to read an older durable workflow with the correct application version.
- Measure workflow wait costs separately from CPU-intensive execution. Compare queue polling and durable checkpoint overhead against the latency budget.

These tests should use controlled workloads, pinned versions and declared semantics. It would be misleading to compare an optimistic local call with a remote system that supplies stronger isolation and fault recovery without accounting for the different guarantees.

## 10. Connections to the existing research collection

This report is a companion to three existing public research projects, identified through their GitHub repository READMEs rather than directly loading the GitHub Pages root.

- **[The Workspace-Native Forge](https://deepwatrcreatur.github.io/next-gen-code-forge/)** ([repo](https://github.com/deepwatrcreatur/next-gen-code-forge)): makes governed, forkable workspaces—not static code diffs—the unit of software collaboration. Rex blocks might expose execution and interaction inside those workspaces. Durable workflow IDs and action digests would help tie agent actions to the existing human-rooted authority model.
- **[Agent Mesh Transport](https://deepwatrcreatur.github.io/agent-mesh-transport/)** ([repo](https://github.com/deepwatrcreatur/agent-mesh-transport)): considers identity-addressed transport, separate sync planes, anchors and the mobile/remote coding-agent experience. A Rex-like block layer belongs above transport: the mesh makes participants reachable, while semantic exchange determines what they can share. A durable scheduler must avoid assuming every mobile or sleeping host can act as an availability anchor. Keep large artifacts off the interactive control path.
- **[Nix Infrastructure Research](https://deepwatrcreatur.github.io/nix-infrastructure-research/)** ([repo](https://github.com/deepwatrcreatur/nix-infrastructure-research)): concerns the safe propagation of shared service facts across machines. Declarative Nix configurations could advertise host and workload capabilities, runtime versions and security constraints to a scheduler. Actual runtime leases and workflow execution should be distinguished from declarative desired state.

The recurring concern is composability with appropriate authority, trustworthy provenance, low migration costs and the preservation of work across devices, machines and application boundaries. This fourth collection could focus on **the computation layer itself**, separating it from the forge's governance and the mesh's transport. Together the collections could form a coherent, revisitable architecture journal.

## 11. Outstanding questions and falsification criteria

### Questions for Superlogical

1. Are block interfaces open to independent implementation, and can a client discover them without knowing the block implementation in advance?
2. Are typed values, attachments and events common transport primitives or bespoke per-block APIs?
3. Can a block advertise multiple representations and presentation choices? What happens when no renderer understands a type?
4. How are clipboard and Kitty graphics materialized across hosts? Are image objects addressable after rendering, or do they exist only in transfer/presentation contexts?
5. Which block state survives client disconnection, server restart, host loss and application upgrade? Can a stable block ID bind to a reconstructed worker?
6. Is an explicit durable execution adapter compatible with the Block SDK and Program Resume Protocol?
7. Could an external scheduler create blocks by selecting eligible hosts, and could the platform expose worker resource limits and locality constraints?
8. How do authorization, trust, revocation, object retention and safe third-party block execution work across hosts?

### Questions for DBOS and runtime architects

- Which operations should enter the database-backed control plane, and which are too fine-grained?
- How do workflow identity, workflow versions, block identity, source revision and immutable artifact references interrelate?
- Can a DBOS worker suspend for human input and release resources while remaining independently inspectable through a block?
- Which guarantees remain when RPCs, Git pushes and other external effects cannot be committed in the checkpoint transaction?
- Is a local-first durable store with replication appropriate for intermittent homelab nodes, or does central database availability become a practical constraint?
- Which typed interfaces can be exchanged between native libraries and Wasm without costly data marshaling? What changes when BEAM supervises the execution?
- How should schema evolution and lifecycle semantics be represented without forcing every block to adopt identical runtime or deployment assumptions?

### What would weaken the central thesis?

- Third-party blocks remain primarily visual components with isolated bespoke APIs; meaningful inter-block composition does not emerge.
- Applications emit richer terminal protocols, but there is no path to share their semantics outside the terminal context.
- The developer cost of an open block contract and durable workflow integration overwhelms its incremental benefits.
- A database-oriented scheduler introduces unacceptable contention, dependency or availability costs relative to simpler local alternatives.
- Broad runtime neutrality becomes too weak to promise useful recovery/security semantics, or requires an excessively complex universal interface.
- Existing web applications, agent orchestration frameworks and local OS facilities solve these needs sufficiently well without a new block layer.

The proposal should be evaluated against these possibilities, not accepted solely because it is architecturally elegant.

## 12. Agent sandboxes, Linux microVMs and typed work units

*Added 31 December 2026.* The preceding sections examine how Rex blocks, semantic protocols and durable workflows could evolve a terminal multiplexer into a distributed operating environment. A concrete test case for these ideas is already unfolding in industry: **how coding agents are sandboxed and orchestrated today**.

### The TUNES lesson applied to agent sandboxes

In [*Why a New OS?*](https://tunes.org/papers/WhyNewOS/WhyNewOS.html), François-René "Faré" Rideau argued that conventional operating systems force programmers into brittle silos—separating languages from the OS, flattening structured objects into byte streams, and pushing persistence, security and distribution onto every individual application. The diagnosis remains strikingly relevant to multi-agent systems.

Yet TUNES also illustrates the decisive constraint of **migration economics**: a clean-slate operating system that discards Unix forfeits decades of compilers, debuggers, kernels, drivers and package repositories. Nobody can migrate a real engineering workflow onto it in one leap.

Agent sandbox startups face the exact same trap today. Even when a team recognizes that raw shells inside disposable virtual machines are an awkward abstraction for autonomous agents, any vendor proposing a wholly new runtime without an incremental migration path struggles to capture real developer workloads.

### What practitioners actually do today

Rather than replacing Linux, the prevailing 2025–2026 agent sandbox architecture combines three established pieces:

1. **Isolated Linux execution substrates.** Platforms provision lightweight virtual machines or hardened containers so untrusted agent commands cannot compromise the host:
   - [AWS Firecracker](https://firecracker-microvm.github.io/) microVMs with dedicated Linux kernels (used by [E2B](https://e2b.dev/docs) and [Fly.io Sprites](https://sprites.dev/), including snapshot/pause lifecycles).
   - User-space kernels such as gVisor or container sandboxes (e.g., [Modal Sandboxes](https://modal.com/docs/guide/sandbox), especially for GPU workloads).
   - Host OS sandboxing (such as [Anthropic's Claude Code sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing) combining filesystem/process isolation with a controlled network proxy).
2. **Credential brokers and deny-by-default egress proxies.** To defend against indirect prompt injection and secret exfiltration, raw API keys and tokens are kept outside the guest VM. Outbound HTTP/TLS requests pass through a host-side proxy that enforces domain allowlists and injects scoped credentials on the fly.
3. **A raw byte-stream execution interface.** Above those isolation walls, however, the interface exposed to the agent is still overwhelmingly a traditional POSIX shell (`ssh`, container `exec`, or an HTTP `/exec` endpoint returning `{stdout, stderr, exit_code}`), supplemented by ad-hoc MCP tool servers, git branches or chat wrappers.

In short, the industry has largely solved **containment** (microVMs + egress proxies) while leaving **execution semantics and multi-worker coordination** trapped at the raw byte-stream layer.

### Why Linux microVMs remain Layer 1—and where Rex blocks fit

Re-architecting agent workflows around Rex blocks does **not** mean discarding Linux. Linux and KVM remain the right substrate for hardware isolation, filesystems, namespaces and running unmodified toolchains (`git`, `cargo`, `clang`, `pytest`, `nix`). The architectural separation is three-layered:

| Layer | Responsibility | Concrete substrate |
| --- | --- | --- |
| **1. Isolation & unmodified binaries** | Hardware virtualization, filesystem isolation, cgroups, unmodified compilers and tools | Linux microVM (**NixOS** [`microvm.nix`](https://github.com/microvm-nix/microvm.nix) or **Ubuntu** Firecracker/QEMU) |
| **2. Addressable work & semantics** | Typed work units, durable resumable sessions, structured status/receipts (`OSC 7501`/`7577` adapters + RPC), scoped capabilities, NAT-resilient transport | **Rex blocks** + identity-addressed transport (e.g., `iroh`) + lightweight non-LLM block runner |
| **3. Coordination & human oversight** | Task DAG, lease ownership, review/approval gates, terminal/mobile/chat views | Durable queue (e.g., `beads-q` / DBOS), fleet board, mobile Rex or chat UI |

Notice that Layer 2 is **substrate-agnostic**: the same block runner can execute inside an Ubuntu microVM, a NixOS microVM, a bare Linux workstation or a remote macOS host. That preserves the TUNES migration path without forfeiting the Linux ecosystem.

Between Ubuntu and NixOS at Layer 1, the trade-off is pragmatic:

- **Ubuntu microVMs** minimize friction for general cloud images and existing developer habits, but mutable root filesystems drift over time and duplicate dependencies across parallel workers.
- **NixOS microVMs** (via [`microvm.nix`](https://github.com/microvm-nix/microvm.nix)) are particularly well suited to agent fleets: many microVMs can share a single read-only `/nix/store` over `virtiofs`, attach tiny ephemeral git-worktree overlays, pin exact per-task toolchains via `flake.lock`, and tear down cleanly without image-rebuild lag.

### Moving the agent out of the shell: typed Work Units

In today's common pattern, an agent harness runs *inside* the sandbox acting as a human stand-in typing into a PTY: it reads prose instructions, translates them into shell commands, ingests thousands of lines of compiler/test scrollback into its context window, and summarizes the outcome back into prose for a human or coordinator.

With typed **Work Units** dispatched to Rex blocks inside a microVM, deterministic work separates from probabilistic reasoning:

- **The LLM need not live inside the microVM.** The microVM runs a small, deterministic block runner (zero LLM tokens) that provisions the worktree and toolchain, runs bounded commands, enforces output policies and emits structured receipts.
- **The LLM is invoked only where judgment or code generation is required**, receiving a compact typed receipt and fetching raw log slices by block reference only on demand.

Consider an illustrative Work Unit specification and receipt (**hypothetical interface**, not a shipped Rex API):

```json
{
  "work_unit_id": "wu-2026-12-31-bench-smoke",
  "task_ref": "dbox-xqb",
  "substrate": {
    "type": "nixos-microvm",
    "flake": "github:example/repo#<rev>#default",
    "repo_mount": { "branch": "research/08-benchmarks", "mode": "worktree" },
    "capabilities": { "network": "none", "gpu": "render-node-0", "secrets": [] }
  },
  "steps": [
    { "id": "smoke",  "kind": "exec",   "cmd": ["bash", "experiments/08-benchmarks/run.sh", "smoke"] },
    { "id": "docs",   "kind": "exec",   "cmd": ["python3", "scripts/check_docs.py"] },
    { "id": "policy", "kind": "policy", "deny_regex": "/home/|/Users/" }
  ],
  "on_failure": { "escalate_to": "coder-agent", "context_budget_tokens": 2000 }
}
```

```json
{
  "work_unit_id": "wu-2026-12-31-bench-smoke",
  "status": "failed",
  "duration_ms": 14200,
  "steps": [
    {
      "id": "smoke",
      "exit_code": 1,
      "summary": "4k-175-scroll failed height check: expected 2160, got 2159",
      "log_ref": "block:example-run#L412-L445"
    }
  ],
  "diff_stat": { "files": 2, "insertions": 14, "deletions": 3 },
  "artifacts": [{ "path": "results/smoke.csv", "sha256": "02259f55..." }]
}
```

If every predicate passes, zero LLM tokens are spent on setup, verification, policy checks, queue updates or teardown. If a step fails, the coding agent receives a few dozen tokens of structured diagnostic plus an addressable `block:` reference to inspect deeper lines—while a human can still attach interactively to the exact live block if debugging requires a terminal.

### Why this is hard today

If typed Work Units over Linux microVMs are cleaner than raw shells, why do most teams still deploy shell-in-a-VM setups? Five structural obstacles explain the gap:

1. **The existing toolchain speaks unstructured text.** Compilers, test runners, build systems and package managers (`gcc`, `cargo`, `nix`, `pytest`, `git`, `xcodebuild`) overwhelmingly emit human-oriented ANSI streams with inconsistent conventions. Producing reliable typed receipts requires per-tool adapters or upstream structured formats (JSON, SARIF, JUnit XML, OSC 7501).
2. **Interactive workflows resist pure request/response RPC.** Debuggers, REPLs, permission prompts, long-running dev servers and GUI/Wayland bridges do not fit neatly into stateless `/exec` calls. A useful primitive must behave simultaneously as a **typed RPC endpoint** and a **live attachable session**—a combination few runtimes provide cleanly.
3. **Capability attenuation beyond HTTP is still immature.** Credential brokers work well for outbound HTTPS API keys, because HTTP headers are easy to intercept and rewrite. Real engineering tasks also require scoped git pushes, SSH/signing keys, hardware device nodes (specific GPUs) or OS permissions (e.g., macOS Screen Recording/Accessibility) that cannot be brokered with a simple HTTP header swap.
4. **Protocol and SDK fragmentation.** Each sandbox provider ships a bespoke control API and snapshot model. Without a shared open contract for Work Units, artifact digests and block references across local workstations, cloud microVMs and remote hosts, orchestrators fall back to the lowest common denominator: POSIX shell over SSH or REST `/exec`.
5. **Commercial adoption incentives favor "time to first shell."** A startup selling *"Ubuntu microVM in 150 ms with an egress credential proxy"* immediately satisfies enterprise security checklists and runs every existing CLI agent unmodified. Refactoring harnesses, tools and build pipelines around typed Work Units requires coordinated changes across layers that no single vendor owns.

### Expected impact on token efficiency and operational entropy

The following estimates are **architectural hypotheses**, not controlled benchmark results; measuring them requires the A/B protocol below.

| Dimension | Current shell-in-VM pattern | Typed Work Units + Rex blocks | Hypothesized effect |
| --- | --- | --- | --- |
| **Orchestration & setup chatter** | Agent reads repo norms, manages worktrees, claims tasks, runs sanity checks via prose/bash | Runner owns `lease → mount → run → verify → teardown → update` deterministically | **~80–100% reduction** on setup/teardown/verification turns (approaches 0 tokens when passing) |
| **Build & test log context** | Raw stdout/stderr (often 2k–30k tokens) enters chat history and is re-sent on every subsequent turn | Compact structured receipt (100–400 tokens) + on-demand `block_ref` slice | **~5×–20× smaller tool output**; roughly **50–80% fewer total input tokens** on build/test-heavy loops |
| **Code reading & diff authoring** | LLM reads source files and synthesizes code changes | Unchanged | **~0% reduction** (irreducible core reasoning work; modest **~15–30%** net savings on pure reading/writing tasks) |
| **Workflow & environment entropy** | Probabilistic LLM executes rigid state transitions; ad-hoc toolchains, leaked temp dirs, stale queue states, accidental wrong GPU/compiler | Declarative `flake.lock` + device allowlist + deterministic lifecycle state machine | **Sharp drop in state drift**; an LLM cannot forget to release a lease, commit forbidden files or select the wrong compiler/GPU |
| **Context pollution** | Long terminal scrollback degrades model attention over multi-turn runs | Tight context focused on code diff + failing assertion | Lower retry rate and less reasoning drift over long tasks |

**How to test and falsify these hypotheses:** Run controlled A/B trials on identical multi-step repository tasks (such as cross-compiling a module, running a benchmark matrix and passing documentation/sanitization checks) comparing (A) an unmodified CLI coding agent in a shell-only microVM against (B) the same model fed deterministic Work Unit receipts over Rex blocks. Record total input/output tokens, wall-clock duration, pass rate on first attempt, retry count and post-run workspace/queue hygiene violations. If receipt-generation adapter maintenance outweighs token and reliability gains on real repos, the typed Work Unit boundary should remain narrow (limited to high-volume build/test/CI loops) rather than universal.

### Hierarchical supervision: PID 1, BEAM, Wasm and the database scheduler

A recurring question when combining [Section 6](execution-runtimes.html) (Wasm, BEAM and native runtimes) with [Section 7](durable-computation.html) (Stonebraker's DBOS model) and Linux microVMs is whether **local Erlang-style process supervision** conflicts with **a database-backed fleet scheduler**, or whether one supervision layer can manage Wasm, BEAM and native processes together.

Luc Perkins's December 2026 preview of [`stead`](https://x.com/lucperkins/status/2138753711962755229) (documented from the supplied screenshot) sharpens this picture. Rather than trying to replace the Linux kernel or Nix—the clean-slate trap illustrated by TUNES—`stead` targets PID 1 (`systemd`) inside Linux: Erlang-style supervisor trees (e.g., an `app` tree supervising `postgres`, a one-shot `migrate` step, `web` and a scheduled `backup` timer), zero-capability services by default, TOML configuration and a single CLI/TUI, running `/nix/store` artifacts directly inside a lean Linux VM.

Seen through the lens of our architecture, local supervision and database scheduling do **not** compete; they form a **hierarchical (nested) supervision model** operating on distinct failure domains and time scales:

| Supervision tier | Scope & time scale | What it supervises | What happens on failure |
| --- | --- | --- | --- |
| **1. Fleet control plane (DBOS-style DBMS)** | Cross-node; milliseconds to days | Logical Work Units, workflow checkpoints, host leases, fencing tokens, capability audit log | Host dies or lease expires → reassign Work Unit to another eligible node and resume from last committed checkpoint |
| **2. Node / microVM PID 1 (`stead`-style supervisor)** | Single host or microVM; milliseconds to seconds | OS processes and service trees: microVM daemons, Rex block runner, Wasm host process, BEAM VM node, local proxies | Daemon crashes or OOMs → restart locally according to supervisor strategy (`one_for_one` / `rest_for_one`) with zero default capabilities |
| **3. In-runtime supervision (BEAM/OTP or Wasm host)** | Single runtime instance; microseconds to milliseconds | BEAM supervises lightweight concurrent actors; a Wasm runtime (`wasmtime` / Component Model) enforces linear-memory isolation and imported capabilities per component | Actor crash is isolated inside BEAM; Wasm trap tears down only that component invocation without taking down the host process |

Two architectural rules keep these tiers clean:

1. **Supervise at the right granularity.** A single *fleet* control plane can schedule and track Work Units across Linux microVMs, Wasm components and BEAM nodes uniformly, provided each runtime exposes the same thin external lifecycle contract (`start`, `status`, `cancel`, `receipt`, `recovery_class`). Locally, however, an OS-level supervisor like `stead` should supervise the **BEAM VM or Wasm host process**, not flatten millions of lightweight BEAM actors into OS PIDs. Conversely, BEAM/OTP can itself supervise Wasm component invocations (via ports or native bindings) when concurrent actor coordination and sandboxed portable plugins belong in the same service.
2. **Never let two layers blindly retry non-idempotent effects.** Let local Erlang/`stead` supervisors auto-restart stateless or idempotent infrastructure daemons (`rex` daemon, egress proxy, local runner). Run consequential workflow steps (an LLM turn, a `git push`, an external API mutation) as `temporary` local children bound to database leases and fencing tokens, so **only the durable database scheduler** decides whether to retry, compensate or escalate to a human.

### Capability- and capacity-aware placement across runtimes

Because no single runtime is optimal for every workload, a database-backed fleet scheduler can choose both **which execution runtime** and **which physical node** runs a Work Unit by joining two sets of facts:

- **Declarative host capabilities** (naturally sourced from NixOS configurations, as explored in [Nix Infrastructure Research](https://deepwatrcreatur.github.io/nix-infrastructure-research/)): CPU architecture and OS (`x86_64-linux`, `aarch64-linux`, `arm64-darwin`), available runtimes (`wasm-component`, `beam-otp`, `nixos-microvm`, `native-host`), specialized hardware (AMD RADV, NVIDIA CUDA, Apple Silicon GPU/ScreenCaptureKit), trust zone (`disposable-sandbox`, `trusted-homelab`, `reference-mac`) and cached `/nix/store` closures.
- **Dynamic node capacity** (periodic heartbeats and active lease counts): free RAM, CPU/GPU load, active microVM slots, disk headroom and transport quality (direct peer-to-peer `iroh` path vs. relayed link).

Matching a Work Unit's manifest against those tables lets the scheduler pick the **cheapest, tightest isolation boundary that satisfies the task**:

| Workload profile | Preferred runtime boundary | Placement constraint example |
| --- | --- | --- |
| Deterministic parser, linter, schema validator, untrusted plugin | **Wasm component** (WIT + capability imports) | Any node with Wasm host and free CPU; sub-millisecond startup, no VM overhead |
| Long-lived concurrent coordinator, protocol router, stateful session fan-out | **BEAM / OTP** | High-uptime control or homelab node with BEAM runtime |
| Unmodified compilers, `nix build`, `pytest`, untrusted repo builds/tests | **Linux / NixOS microVM** (`microvm.nix` + zero-capability PID 1 + Rex block runner) | Linux KVM host with matching ISA, sufficient RAM and warm `/nix/store` |
| Hardware- or OS-pinned work (Xcode/iOS signing, ScreenCaptureKit, 4K GPU benchmarks) | **Capability-pinned native host** (via Rex block) | Specific authorized Mac or GPU workstation matching required device/OS labels |

In this synthesis, Stonebraker's database-as-scheduler does not replace Linux on bare metal—it sits **above** Linux, Wasm and BEAM as the transactional ledger of capabilities, leases, capacity and durable workflow state. Local Erlang-style supervision keeps each node healthy; Rex blocks expose live, typed execution across all of them without SSH.

### Control-plane contract: PostgreSQL wire protocol and `jsonb` Work Objects

Two practical choices make this database-backed control plane viable across heterogeneous runtimes without repeating the CORBA/TUNES adoption wall:

1. **Hybrid relational + `jsonb` storage.** Keep scheduling invariants, capability filters and lease fencing in strict, indexed SQL columns, while storing extensible Work Unit specs, step manifests and compact typed receipts in PostgreSQL `jsonb` columns (GIN-indexed for audit and JSONPath queries). Large raw logs and build artifacts remain outside the database in blob storage or addressable Rex blocks, referenced only by content digest and `block_ref`.
2. **PostgreSQL wire-protocol (`pgwire`) compatibility.** Speaking `pgwire` as the control-plane contract means Rust, Python, Go, Elixir/BEAM, `psql`, DBOS SDKs and fleet dashboards work immediately with zero bespoke RPC client libraries—and lets operators start on ordinary PostgreSQL while retaining the freedom to swap in a specialized or distributed Stonebraker-style transactional engine underneath later.

An illustrative control-plane schema and atomic placement query (**hypothetical interface**, not a shipped Rex or DBOS API):

```sql
CREATE TABLE nodes (
  node_id        TEXT PRIMARY KEY,
  capabilities   TEXT[]      NOT NULL,  -- e.g. {'x86_64-linux','nixos-microvm','wasm-component','amd-radv'}
  free_ram_mb    INTEGER     NOT NULL,
  active_slots   INTEGER     NOT NULL DEFAULT 0,
  max_slots      INTEGER     NOT NULL,
  heartbeat_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
  meta_json      JSONB       NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE work_units (
  work_unit_id   TEXT PRIMARY KEY,
  task_ref       TEXT        NOT NULL,
  status         TEXT        NOT NULL CHECK (status IN ('queued','leased','running','succeeded','failed','blocked')),
  runtime        TEXT        NOT NULL CHECK (runtime IN ('wasm','beam','nixos-microvm','native')),
  required_caps  TEXT[]      NOT NULL DEFAULT '{}',
  min_ram_mb     INTEGER     NOT NULL DEFAULT 256,
  recovery_class TEXT        NOT NULL DEFAULT 'durable-workflow',
  spec_json      JSONB       NOT NULL,  -- declarative steps, flake ref, capability manifest
  receipt_json   JSONB,                 -- compact structured output, exit codes, block_ref, artifact hashes
  node_id        TEXT        REFERENCES nodes(node_id),
  lease_until    TIMESTAMPTZ,
  fencing_token  BIGINT      NOT NULL DEFAULT 0,
  created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX work_units_queue_idx   ON work_units (status, runtime, created_at) WHERE status = 'queued';
CREATE INDEX work_units_spec_gin    ON work_units USING GIN (spec_json);
CREATE INDEX work_units_receipt_gin ON work_units USING GIN (receipt_json);

-- Atomic capability- and capacity-aware lease claim by an eligible worker node:
WITH candidate AS (
  SELECT w.work_unit_id
  FROM work_units w
  JOIN nodes n ON n.node_id = $1
  WHERE w.status = 'queued'
    AND w.required_caps <@ n.capabilities
    AND w.min_ram_mb <= n.free_ram_mb
    AND n.active_slots < n.max_slots
  ORDER BY w.created_at
  FOR UPDATE OF w SKIP LOCKED
  LIMIT 1
)
UPDATE work_units w
SET status        = 'leased',
    node_id       = $1,
    lease_until   = now() + interval '5 minutes',
    fencing_token = w.fencing_token + 1,
    updated_at    = now()
FROM candidate c
WHERE w.work_unit_id = c.work_unit_id
RETURNING w.work_unit_id, w.fencing_token, w.spec_json;
```

The division of wire protocols stays explicit: **`pgwire` + `jsonb`** governs the durable control plane (Work Units, leases, checkpoints, capability ledger, audit log and `LISTEN/NOTIFY` wakeups), while **Rex / `iroh`** governs the live interaction and data plane (optional PTYs, mobile reconnects, streaming logs and bulk artifacts).

### Evolutionary pathway and explicit non-goals

*Added 1 January 2027.* To keep partners and autonomous research or coding agents aligned, the project states both its intended evolutionary pathway and what it is **not** attempting to build.

#### Technical grounding (avoiding common conflations)

- **DBOS's actual engine lineage:** The 2021–2022 MIT/Stanford DBOS research prototype used **VoltDB** (Stonebraker's partitioned, in-memory OLTP engine), while commercial DBOS runs on **PostgreSQL** (`pgwire`). [**FoundationDB**](https://www.foundationdb.org/) is an independent distributed transactional key-value store with a kindred architecture and industry-leading [deterministic simulation testing](https://apple.github.io/foundationdb/testing.html); it is not Stonebraker's own DBOS backend.
- **How [TigerBeetle](https://docs.tigerbeetle.com/) approaches bare-metal performance:** TigerBeetle runs on **Linux**, not raw bare metal. It uses Linux's [`io_uring`](https://kernel.dk/io_uring.pdf) and `O_DIRECT` to bypass the kernel page cache and VFS buffering (and can write directly to pre-allocated storage/raw block devices), treating Linux as a thin hardware and interrupt layer while applying FoundationDB-style deterministic simulation testing for [safety](https://docs.tigerbeetle.com/concepts/safety/).

#### Explicit non-goals

1. **No bare-metal replacement of Linux or its hardware driver ecosystem.** Rebuilding drivers for thousands of GPUs, NICs, NVMe controllers, USB/Thunderbolt devices and ACPI quirks reproduces the TUNES migration wall. On physical workstations and hypervisor hosts, Linux remains the hardware, driver and bypass substrate (using `KVM`, `io_uring`, `O_DIRECT`, `sched_ext` and Landlock/seccomp).
2. **No mechanical LLM conversion of the Linux kernel corpus.** Feeding tens of millions of lines of Linux C code to an LLM team to produce a new kernel and init system is explicitly a non-goal. Mechanical translation preserves Linux's legacy security model (ambient UID/GID authority and mutable global VFS state), whereas architectural redesign breaks undocumented hardware errata and implicit POSIX/procfs quirks faster than verification can prove safety. Code generation is no longer the bottleneck; **verification and security assurance** are.
3. **No single mandatory runtime.** We do not force compilers into Wasm, actors into Linux microVMs or simple linters into full virtual machines.

#### The virtio-only microVM unlock—and where LLM teams *do* create leverage

Inside a cloud or local microVM (Firecracker, Cloud Hypervisor, QEMU), a guest does **not** need Linux's hardware driver suite: it interacts with only roughly five virtual devices (`virtio-blk`, `virtio-net`, `virtio-vsock`, `virtio-fs`, and console/RNG). That removes the hardware-driver moat inside sandboxes and leaves **userland ELF ABI compatibility** as the real dividing line:

- **Arbitrary Linux toolchains (`gcc`, `clang`, `rustc`, `nix`, `git`, `pytest`):** Run a stripped, virtio-only Linux microVM kernel (~5 MB, zero physical hardware drivers) with a minimal zero-capability PID 1 (`stead`-style) and a shared read-only `/nix/store` over `virtiofs`.
- **Non-ELF / capability-native workloads (Wasm components, BEAM actors, single-purpose database or storage appliances):** Can execute directly inside a lean virtio-only guest or host runtime without a full multi-user Linux userland.

This defines the exact boundary where LLM-assisted engineering teams paired with deterministic simulation testing are high-leverage: **bounded, spec-driven components (roughly 20k–150k lines)** such as a zero-capability PID 1 supervisor, a virtio microVM Work Unit runner (`afo-exec-block`), Wasm/BEAM runtime adapters and a `pgwire`-compatible control plane—not rewriting 40 million lines of hardware drivers.

#### Three-stage evolutionary pathway

| Stage | Objective | Concrete layers | Migration property |
| --- | --- | --- | --- |
| **Stage 1 (Current — Milestone 1 complete in `agent-fleet-ops`)** | Prove the control-plane, multi-runtime worker and DST contracts on existing infrastructure | Linux + KVM hosts; PostgreSQL (`pgwire` + `jsonb`) placement & fencing ledger (`sql/work_units.sql`); `afo-exec-block`, `afo-wasm-worker` (`wasmtime` + WASI fuel/dir caps), `afo-beam-worker` (Elixir/OTP `rest_for_one` + `:temporary` tasks), `afo-dst` (seeded DST + Postgres differential check), `afo-board --pg-dsn`, `iroh-shim` | Unmodified compilers, CLI agents and `psql`/DBOS tools work on day one |
| **Stage 2 (Real microVMs, cryptographic `iroh` identity & chaos lab)** | Add real KVM/Incus microVM execution, bind `nodes.node_id` to verified `iroh` Ed25519 keys, and test real fault injection | Stripped virtio-only NixOS microVMs (`microvm.nix` / Incus) sharing `/nix/store` over `virtiofs`; `afo-iroh`-authenticated `pgwire`/Rex tunnels; Proxmox + Incus mid-lease kill & `tc netem` partition failover; `io_uring`/`O_DIRECT` on hot paths | Tasks route transparently across homelab, cloud bare metal and Macs with SPIFFE-grade node identity and zero VPC/SSH gymnastics |
| **Stage 3 (Long-running services & swappable engines behind `pgwire`)** | Bridge from finite Work Units to a startup-grade Kubernetes alternative without a flag day | Desired-state `services` table reconciled by BEAM/OTP; out-of-guest credential broker bound to `NodeId`; edge HTTPS ingress forwarding over `iroh`; optional specialized Stonebraker-class engine swapped behind `pgwire` | Workers, dashboards, Rex blocks and Work Unit specs require zero rewrites |

#### Dividing work in a concrete target: Workspace-Native Forge & startup workloads

A practical design rule—especially visible when pairing this computation layer with [The Workspace-Native Forge](https://deepwatrcreatur.github.io/next-gen-code-forge/)—is **never to force Linux compilation toolchains, databases, web servers or video transcoding into Wasm or BEAM**:

- **BEAM / OTP (`runtime = "beam"`):** runs the forge control plane itself—thousands of concurrent live workspaces, merge/approval state machines, webhook fan-out, live status streams and supervision of downstream CI jobs.
- **Wasm (`runtime = "wasm"`):** runs high-frequency, untrusted pre-flight gates—repo-supplied policy hooks, secret/PII scanners, link/schema validators and third-party forge plugins in sub-millisecond, fuel-bounded WASI sandboxes *before* spending RAM/CPU to boot a VM.
- **Linux / NixOS microVMs (`runtime = "nixos-microvm"`):** run real CI compilation and integration test toolchains (`nix flake check`, `cargo`, `clang`, `pytest`, PostgreSQL, Wayland) inside KVM isolation with shared read-only `/nix/store` and ephemeral workspace forks.
- **Capability-pinned native hosts (`runtime = "native"`):** handle hardware- or OS-locked builds (Apple Silicon Xcode/iOS signing, AMD/NVIDIA GPU benchmarks) scheduled through the exact same `pgwire` queue.

Pairing that runtime split with **`iroh` Ed25519 cryptographic identity** (where `NodeId` serves as both the NAT-traversing network address and the authenticated `nodes.node_id` key in Postgres) eliminates most of Kubernetes's CNI/VPC/CA/SPIRE networking burden while keeping a concrete, 4-milestone implementation roadmap tracked in [`agent-fleet-ops/ROADMAP.md`](https://github.com/deepwatrcreatur/agent-fleet-ops/blob/main/ROADMAP.md).

#### Guest images, minimal PID 1 across the forge, and pull-on-demand CI observation

*Added 1 January 2027 (reflecting live `quartz` + `emerald` fleet deployment and Luc Perkins's follow-up framing of `stead` as "`process-compose` as your PID 1 ... with total service isolation and cgroups", [X post](https://x.com/lucperkins/status/2138758522686890307)).*

Standing this architecture up for a concrete Workspace-Native Forge clarifies three design boundaries:

1. **Two capability-tagged guest images rather than one forced OS:** On the same Incus/KVM worker fleet (`afo-offline` / `afo-host`), `required_caps` routes hermetic Nix and flake workloads to a **stripped NixOS microVM image** (`nixos-microvm`: read-only host `/nix/store` over `virtiofs`, tiny ephemeral rootfs, minimal zero-capability PID 1) while routing FHS/polyglot repos (`npm`, prebuilt `glibc` wheels, vendor installers) to an **ephemeral Ubuntu Noble CoW image** (`ubuntu-noble`). Neither image carries standing secrets.
2. **Four places a `process-compose`-as-PID-1 (`stead`-style) supervisor adds concrete value inside a code forge (proposal):**
   - *Ephemeral CI microVM guest PID 1:* boots in milliseconds without full `systemd`, supervising multi-service test topologies (`postgres` → `migrate` → `app` → `pytest`) as one `rest_for_one` tree with per-step cgroups—replacing Docker-in-Docker and sidecar hacks.
   - *Persistent developer/agent workspace supervisor:* gives an interactive coding workspace (LSP, dev DB, preview server, watcher, agent) one unified TUI and service tree backed by real cgroup ceilings so a runaway test server cannot OOM-kill the workspace.
   - *Clean pre-seal boundary for out-of-guest provenance:* because PID 1 owns the entire guest cgroup hierarchy, it reaps all child processes and flushes state deterministically before the host seals the stopped disk image.
   - *Single-purpose runner or ingress appliances (Stage 3):* multipurpose workstations and servers stay on NixOS + `systemd`, while dedicated CI-only runner nodes can eventually use a minimal `rest_for_one` init to avoid flat-unit crash-loop cascades when an init dependency fails.
3. **Rex blocks as pull-on-demand CI observation (contrasting with GitHub Actions scaling bottlenecks):** Traditional hosted CI systems (such as GitHub Actions) stream every byte of unstructured stdout from millions of runners into centralized log-ingestion pipelines and scrape magic stdout prefixes (`::group::`, `::error::`) for structure—creating central write amplification, lagging UI streams, and command-injection history (`::set-output::`). Separating **compact, signed `jsonb` Work Unit receipts** on `pgwire` (`O(KB)` per job) from **pull-on-demand Rex/`iroh` block streams** (OSC 7501/7577 step semantics + live attach only when a human, UI, or agent actually watches) keeps the control plane fast while giving CI runners first-class structured input/output semantics.

#### Keeping the slices separate—and the one narrow seam worth tightening (aspirational, not a prerequisite)

Rex blocks and Stonebraker/DBOS execution units sit roughly four layers apart (session persistence vs. transactional host-crash recovery, explicit host targeting vs. SQL cluster scheduling, ambient OS permissions vs. database-native audit/provenance, and no built-in sandbox vs. isolated multi-tenant execution, with Rex ahead on interactive PTY/mobile ergonomics). **They should stay cleanly separated rather than merging into a monolithic new OS:** keeping the `pgwire` control plane small and deterministic makes it straightforward to verify with deterministic simulation testing, preserves swappability on both sides (Rex, `herdr-core`, a web Forge UI, or headless CI above; PostgreSQL or a future Stonebraker-class `pgwire` engine below), and avoids the TUNES migration wall.

That said, one small, optional shift on each side illustrates the payoff of integrated systems thinking without becoming a hard dependency for stitching them together today:

- **From Rex toward DBOS (proposal):** Allow a block's logical identity (`block_ref`) and structured lifecycle events (started, step completed, waiting for human, failed over) to bind to an external durable store rather than living solely inside one `rex-server`'s RAM—so a desktop or mobile client pane can transparently follow a logical Work Unit even after a host crash fails it over from one node to another (`fencing_token` 1 → 2).
- **From DBOS toward Rex (proposal):** Treat *paused waiting for human attention or approval* as a first-class durable workflow state carrying a standard live-attach handle, matching OSC 7501's `waiting` / attention semantics rather than leaving interactive inspection outside the workflow model.

## Conclusion

The original disagreement between object-oriented computing and compatibility-oriented engineering is not resolved by declaring one approach superior.

The strongest new architectural idea in Rex is not the replacement of SSH by another transport. It is the possibility of making computation independent of place and presentation. A block could be a persistent computational entity with several ways of interacting with it, including no human-facing UI at all.

The strongest insight from OSC 7501 is that meaningful semantics can be introduced into the existing ecosystem without waiting for the universal semantic transport we ultimately might want. Herdr-core's support shows why that evolutionary strategy matters. The lesson from CORBA is that distributed objects should not require excessive upfront coordination or disguise remote failures; the lesson from the web is that relatively simple transport and representation conventions can grow into richer ecosystems.

WebAssembly offers a credible substrate for portable, typed components, with the proviso that native code remains preferable for some hot paths and BEAM provides a more mature model of supervision and distributed concurrency. DBOS adds a further missing dimension: how logical work remains alive when its current execution instance does not.

The desired endpoint is not a universal microservice network or a single mandatory runtime. It is **semantic composability by default; local execution by default; explicit isolation, distribution and durability where they create value**.

The most consequential question is whether Rex can deliver this progressively, without sacrificing the compatibility and customer value that give it its initial adoption opportunity.

In that sense, Hashimoto and Stonebraker may be approaching the same historical problem from opposite directions: one begins with the durable interactive session and builds outward, while the other begins with durable, queryable system state and builds upward. The intersection could be particularly productive for agentic computing.

---

## Selected primary sources and further reading

- [Richard P. Gabriel, The Rise of Worse is Better](https://www.dreamsongs.org/RiseOfWorseIsBetter.html).
- [Nushell Book, Pipelines](https://www.nushell.sh/book/pipelines.html).
- [Plan 9 from Bell Labs, Overview](https://9p.io/plan9/about.html).
- [CERN, A Short History of the Web](https://home.cern/science/computing/the-birth-of-the-web/short-history-web/).
- [RFC 9110, HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html).
- [Kitty Terminal Graphics Protocol](https://sw.kovidgoyal.net/kitty/graphics-protocol.html).
- [Mitchell Hashimoto, A Terminal Protocol for Program Status (OSC 7501)](https://mitchellh.com/writing/program-status-osc7501).
- [Superlogical, Rex public release](https://www.superlogical.com/updates/rex-available-to-everyone); [Rex CLI](https://www.superlogical.com/rex/docs/reference/cli); [Session Restore](https://www.superlogical.com/rex/docs/features/session-restore); [Program Resume Protocol](https://www.superlogical.com/rex/docs/build/program-resume).
- [Herdr-core](https://herdr.dev/core/) and [GitHub](https://github.com/herdrdev/herdr-core).
- [WebAssembly Core Specification, Introduction](https://webassembly.github.io/spec/core/intro/introduction.html).
- [WebAssembly Component Model, WIT](https://component-model.bytecodealliance.org/design/wit.html) and [Canonical ABI](https://component-model.bytecodealliance.org/advanced/canonical-abi.html).
- [Jangda et al., Not So Fast: Analyzing the Performance of WebAssembly vs. Native Code, USENIX ATC 2019](https://www.usenix.org/conference/atc19/presentation/jangda).
- [Erlang/OTP Supervisor Behaviour](https://www.erlang.org/docs/25/man/supervisor.html).
- [Qian Li, personal website and publications](https://qianli.dev/).
- [Skiadopoulos et al., DBOS: a DBMS-oriented operating system, PVLDB 2021](https://doi.org/10.14778/3485450.3485454), [open-access copy](https://dspace.mit.edu/entities/publication/efdfc746-84d7-4870-93a4-850fd9a091ea).
- [MIT CSAIL, DBOS research project](https://www.csail.mit.edu/research/dbos-database-oriented-operating-system).
- [DBOS, Architecture](https://docs.dbos.dev/architecture) and [Durable Execution](https://www.dbos.dev/durable-execution).
- [Stonebraker, Zhou, Kraft and Li, Consistency and Correctness in Data-Oriented Workflow Systems, CIDR 2026](https://vldb.org/cidrdb/papers/2026/p9-stonebraker.pdf).
- [François-René Rideau, Why a New OS? (TUNES Project)](https://tunes.org/papers/WhyNewOS/WhyNewOS.html).
- [AWS Firecracker MicroVM](https://firecracker-microvm.github.io/).
- [E2B Sandbox Documentation](https://e2b.dev/docs).
- [Modal Sandboxes Guide](https://modal.com/docs/guide/sandbox).
- [Fly.io Sprites](https://sprites.dev/).
- [Anthropic Engineering, Beyond Permission Prompts: Making Claude Code More Secure and Autonomous (Sandboxing)](https://www.anthropic.com/engineering/claude-code-sandboxing).
- [microvm.nix — Declarative NixOS MicroVMs](https://github.com/microvm-nix/microvm.nix).
- [TigerBeetle Documentation](https://docs.tigerbeetle.com/) and [Safety & Deterministic Simulation](https://docs.tigerbeetle.com/concepts/safety/) ([GitHub](https://github.com/tigerbeetle/tigerbeetle)).
- [FoundationDB](https://www.foundationdb.org/) and [Simulation and Testing](https://apple.github.io/foundationdb/testing.html).
- [Jens Axboe, Efficient IO with `io_uring`](https://kernel.dk/io_uring.pdf).
- [Linux Kernel Documentation, Extensible Scheduler Class (`sched_ext`)](https://docs.kernel.org/scheduler/sched-ext.html).

## Handoff for future research agents

Preserve this file as the canonical Markdown source when publishing or extending it. A site could mirror the existing collections: a concise overview, a semantic interoperability deep dive, an execution/runtime deep dive, and a DBOS/scheduler and experimental-design deep dive. Keep the dated source links, screenshot provenance and explicit distinction between observed current capabilities and proposals. Do not present the hypothetical architecture as a Rex implementation, benchmark result or vendor roadmap. Do not replace technical uncertainty with marketing language.

No code, repository or deployment was changed in creating this research synthesis.
