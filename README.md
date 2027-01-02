# Build A Harness

Static site for **Build A Harness**: build AI apps you can trust. It describes what exists today
(open-source parts, a generator, a flow canvas, three Aielia apps), what runs in alpha from the
product repository (the Studio in the browser, the `bah` command line, safety levels, the gateway) and what is still
coming (accounts, the canvas joined to an app's design, hosting), with one status label on every
capability. The three `/start/*` pages are walkthroughs where the reader does each step; their
commands were run from a fresh clone, so re-run them when the product's setup changes. It also holds the developer guide, the architecture and comparison pages and
the observatory indexes. Apache 2.0.

**Live site:** https://buildaharness.com
**Product repository:** https://github.com/3IVIS/buildaharness

> **Looking for Aielia?** The user-facing assistant site (home, how it works, and the hosted
> `/try` browser build) lives in its own repo and is served at https://myaielia.com.
> `/personal-assistant` and `/try` here are redirect stubs to it.

## Pages to keep in step

Every capability carries one label: **Available today**, **Alpha**, **In development** or **Coming**. Nothing that is not built
gets a screenshot or an install command. `studio/about` (generated) holds the Studio inventory: when something ships, change its row
there first, then the front page and `llms.txt`. Counts (parts, node types,
services) come from the product repo's `docs/stats.md` and `parts.json`, not from memory.

## Generated pages

`studio/` is the built Studio (a static app from the product repo), not hand-written. Rebuild it with `tools/build-studio.sh` whenever the Studio changes, review `git diff --stat studio/`, and commit. The wizards in `/start/*` embed it in a frame.

The front page, `/start/*`, studio, safety, telemetry and keys are generated: edit `tools/platform-pages/generate.py` and run it (see `tools/platform-pages/README.md`).

## Translations

The front page, apps, keys, safety and telemetry pages have German versions under `de/`, built by
`scripts/translate.py` from the English pages and `i18n/<code>.json` (German, Spanish, French, Portuguese, Russian, Chinese, Japanese, Arabic). After changing English text on one of them, run
`python3 scripts/translate.py` and add the sentences it lists; `--check` fails until you do.

## What exists today

In short, available today (the roadmap, "What we are building" and "Today vs coming" pages were removed; status is now on each page):

- **Libraries** on npm (`@buildaharness/runtime`, `harness`, `app-node`, `flow-spec`, `app-generator`, `app-exporter`, `memory` (agent memory, usable on its own), plus `react` and `canvas`): approval, undo, spending caps, untrusted-content handling, memory rules, the tool loop and a test kit. 296 parts.
- **App design file, generator and exporter**: a design file becomes a standalone TypeScript project; exports to LangGraph, CrewAI, Mastra and Microsoft Agent Framework are partial.
- **Visual canvas** with 29 node types (16 execution + 13 harness); runs locally, 13 services with `docker compose up`.
- **FlowSpec**, the open JSON format for flows.
- **Aielia** Chat (available), Write (alpha) and Email (in development), built from the parts.

In alpha: the **Studio** (served from `studio/`, built by `tools/build-studio.sh`; open at /studio/) and, run from the product repository (not released), **`bah`** (inspect, test, run, compare, measure, pack, gateway), `.bah` project files and the three **safety levels**. Source of truth: `docs/platform/README.md` in the product repo.

Not built yet: accounts, sharing and sync, the canvas inside the Studio, a chat view, importing an agent from its code, an installer for `bah`, a hosted runtime.

## Supported runtimes

- LangGraph (Python / JS)
- CrewAI (Python)
- Mastra (TypeScript)
- Microsoft Agent Framework (C# / Python / Java)
- A2A protocol for framework-agnostic invocation

## Observatory indexes

Six live indexes of open-source projects, each fed by a hand-curated list and refreshed daily from the GitHub API:

| Page | Curated list | Data file | Workflow |
|---|---|---|---|
| `ai_agent_frameworks.html` | `repos.txt` | `data.json` | `fetch-stats.yml` |
| `ai_agents.html` | `agents-repos.txt` | `agents-data.json` | `fetch-stats.yml` |
| `agent_harnesses.html` | `harness-repos.txt` (first tag = role) | `harness-data.json` | `fetch-stats.yml` |
| `mcp_servers.html` | `mcp-repos.txt` | `mcp-data.json` | `fetch-stats.yml` |
| `agent_skills.html` | `skills-repos.txt` | `skills-data.json` | `fetch-stats.yml` |
| `ai_agent_memory_frameworks.html` | `memory-repos.txt` (extra classification columns) | `memory-data.json` | `fetch-memory-stats.yml` |

- **Adding or removing an entry** means editing the list (`owner/repo tag1,tag2`). The workflow re-runs on push and rewrites the data file.
- **Fetch logic** lives in `scripts/fetch-stats.mjs`. Run it locally with `GITHUB_TOKEN=$(gh auth token) node scripts/fetch-stats.mjs <list> <out> [array-key]`.
- **Review policy:** every slug should resolve to its current name and be unarchived. Remove archived repos, 404s, anything without a push for roughly 300 days, and anything that is not what the page is about. The fetch summary prints renamed slugs so the lists can be updated.
- **Shared code:** every index page is editorial HTML plus a few lines of config. The table, filters, hero stats, sorting, search, shareable URLs and nav menu live in `assets/observatory.js`; the styles in `assets/observatory.css`. To add a column, filter or stat, add it to the registries at the top of the engine and list it in the page's `Observatory.init({...})` call. Bump the `?v=` on the asset links when you change them.
- **Shareable views:** filter state is kept in the URL, for example `ai_agent_frameworks.html?topic=harness&sort=updated:desc` (params: `q`, `topic`, `lang`, `role`, `layer`, `maturity`, `kind`, `sort=col:dir`).
- **Scope:** frameworks are what you *build* agents with; agents are what you *run*; MCP servers, skills libraries and memory frameworks are the pieces around them.
- Repo names, descriptions and topics are third-party text: the pages escape them before rendering. Keep it that way if you touch the row templates.

## License

Apache 2.0

## Local preview

This repo is a static site. Open `index.html` in a browser or serve the root with any static server.

```sh
# Python 3
python3 -m http.server 8080
# or Node
npx serve .
```

## Contributing

See the **Get Involved** section on the site, or open a GitHub Discussion at https://github.com/3IVIS/buildaharness/discussions.
