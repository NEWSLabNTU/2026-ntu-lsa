# NTU golf cart example in the AWF LSA docs: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A branch `ntu-lsa-example` on NEWSLabNTU/LSA-reference-design-docs that adds the NTU golf cart case page, a simulation page and five field-example boxes.

**Architecture:** Markdown pages in the existing MkDocs Material site, navigation through awesome-pages `.pages` files, one image. Facts come only from the public cart repository (NEWSLabNTU/2026-ntu-lsa, `main`) and the public tool repositories, each number with its date and conditions.

**Tech Stack:** MkDocs Material, awesome-pages, admonitions, mermaid (superfences), cspell.

**Spec:** `docs/superpowers/specs/2026-12-23-lsa-docs-ntu-example-design.md`

## Global Constraints

- Nothing private: no DBC signal layout beyond what is public, no NTRIP account, no names or emails not already public, no plate photos, no NTU twin screenshots, the scan company unnamed.
- Contributors: "NEWSLab, National Taiwan University".
- Every number carries its date and conditions and traces to a document in the cart repository; otherwise it is left out.
- Supervised driving is described as such; perception is off by default on the cart.
- Describes the cart on Autoware 1.5.0 from apt; one line on the 2.1.0 port. Cart links go to `main`.
- No radar charts; the overview says why.
- Conventional Commits; no new MkDocs plugins; new words go in `.cspell.json`.

## Review Focus

- A reader following a cart link lands on a file that exists on `main` of NEWSLabNTU/2026-ntu-lsa: every such link checked with `gh api` (Task 5).
- A relative link between pages resolves in the built site: `mkdocs build` reports no new "not found" warnings against the baseline (Task 1, Task 5).
- The image has no EXIF/GPS and no readable sticker or plate: checked with `identify -verbose` (Task 2).
- A number with no source: each figure on the pages is listed with its source document in the commit message body or a source comment (Tasks 2-4).
- The navigation shows the new pages where a reader expects them: built `site/` contains `get-started/NTU-GolfCart/` and `evaluation-and-testing/simulation/` (Task 5).

---

### Task 1: Branch and baseline build

**Files:** none changed.

- [ ] **Step 1:** Clone NEWSLabNTU/LSA-reference-design-docs, add `upstream` = autowarefoundation, create `ntu-lsa-example` from `upstream/main`.
- [ ] **Step 2:** Build the site in a throwaway venv (`pip install mkdocs-material mkdocs-awesome-pages-plugin mkdocs-exclude mkdocs-macros-plugin mkdocs-same-dir mike`), `mkdocs build 2>&1 | tee baseline.log`. Expected: builds; record the warning count.

### Task 2: Case page

**Files:**
- Create: `docs/get-started/NTU-GolfCart/index.md`, `docs/get-started/NTU-GolfCart/images/ntu-golfcart.webp`
- Modify: `docs/get-started/.pages` (add `- NTU Golf Cart: NTU-GolfCart` under Example Builds), `docs/index.md` (a Field Deployments row), `docs/get-started/find-your-reference-design.md` (Campus configuration example)

**Interfaces:**
- Produces: page path `get-started/NTU-GolfCart/index.md` with anchors `#lessons-learned`, `#system-architecture`, `#testing`, linked by Tasks 3 and 4.

- [ ] **Step 1:** Write the page in the GoKart section order (Overview, Who should read, References and Resources, Contributors, Targeted Use Cases, ODD, Automation Level, System Architecture with a mermaid diagram of the two hosts and the link bridge, Hardware: Chassis / Sensors / Computing, Software, Testing, Lessons Learned).
- [ ] **Step 2:** Copy the prepared image; `identify -verbose` shows no `exif:` or `GPS` lines.
- [ ] **Step 3:** Add the nav entry and the two rows.
- [ ] **Step 4:** `mkdocs build`: no new warnings; `site/get-started/NTU-GolfCart/index.html` exists.
- [ ] **Step 5:** Commit `docs(reference-designs): add the NTU golf cart as a campus example`.

### Task 3: Simulation page

**Files:**
- Create: `docs/evaluation-and-testing/simulation/index.md`
- Modify: `docs/evaluation-and-testing/.pages` if it lists pages explicitly

**Interfaces:**
- Consumes: Task 2's page path and `#testing` anchor.

- [ ] **Step 1:** Write: why a twin of your own site; how NTU's was built (one scan and Autoware map, two exports, CARLA 0.9.16 and Isaac Sim, the same place in both); scenarios with a verdict (OpenSCENARIO through scenario_simulator_v2 in scensim); the cart's own Autoware in the Isaac twin; what you need to do it yourself (your scan, your map, the public tools); limits (simulated sensors, the host's load).
- [ ] **Step 2:** `mkdocs build`: no new warnings; page in `site/`.
- [ ] **Step 3:** Commit `docs(evaluation): add testing in a digital twin, with the NTU twin as the example`.

### Task 4: Field-example boxes

**Files:** Modify `docs/hardware-configuration/ECUs/index.md`, `docs/hardware-configuration/Sensors-and-Actuators/index.md`, `docs/software-configuration/middleware-configuration/index.md`, `docs/software-configuration/getting-started/index.md`, `docs/evaluation-and-testing/index.md`.

- [ ] **Step 1:** Add one `!!! example "Field example: NTU golf cart"` admonition to each, a few lines, linking to the case page (and the simulation page from Evaluation).
- [ ] **Step 2:** `mkdocs build`: no new warnings.
- [ ] **Step 3:** Commit `docs: add NTU golf cart field examples to the hardware, software and evaluation sections`.

### Task 5: Verify and push

- [ ] **Step 1:** Every `github.com/NEWSLabNTU/2026-ntu-lsa/blob/main/<path>` link: `gh api repos/NEWSLabNTU/2026-ntu-lsa/contents/<path>` succeeds.
- [ ] **Step 2:** cspell on the changed files with the repo's `.cspell.json` (`npx cspell`); add genuine terms to `.cspell.json`.
- [ ] **Step 3:** Final `mkdocs build`; warnings no more than baseline.
- [ ] **Step 4:** Push `ntu-lsa-example` to the NEWSLabNTU fork. No pull request.
