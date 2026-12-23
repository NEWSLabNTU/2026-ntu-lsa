# The NTU golf cart as a worked example in the AWF LSA reference design docs

Date: 2026-12-23. Target repository:
[autowarefoundation/LSA-reference-design-docs](https://github.com/autowarefoundation/LSA-reference-design-docs)
(MkDocs Material, site at autowarefoundation.github.io/LSA-reference-design-docs).

## Intent

The LSA reference design docs are for the public: people starting a low speed autonomy
vehicle on Autoware who want a starting point and advice. Today their worked examples
are all small platforms (1/3 go-kart, 1/10 RoboRacer, AutoSDV); the full-size campus
vehicle the front page leads with ("Campus Transport") has no example in the repository,
only outside links. Several sections are stubs, and the software pages are generic text
not tested on a vehicle. The docs have no simulation section.

The NTU golf cart is a full-size campus vehicle that drives supervised autonomous laps
indoors and outdoors, with its parts, numbers and mistakes written down in this
repository, and an NTU campus twin in CARLA and Isaac Sim. It can be the concrete example
a newcomer reads alongside the guidance.

## Goals

- A newcomer can read one page and see a whole full-size LSA build: what it is for, its
  ODD, hardware, two-computer architecture, software, how it is tested, and what went
  wrong on the way.
- Advice shows up where readers already look: short NTU field-example boxes in the ECU,
  sensor, middleware, software and evaluation sections, each linking to the case page.
- A simulation page explains why and how to test an LSA vehicle on a twin of its own site,
  with NTU's CARLA and Isaac twins as the example and links to the public tools.

## Non-goals

- Rewriting the existing generic pages (option C). Raised with the working group later.
- Documenting our repository's internals (recipes, file paths) beyond what a reader needs
  to follow a link.
- Changing the site structure, theme or CI.

## Anti-goals (a failure even if it builds)

- Anything private or proprietary in a public Foundation repository: the vendor CAN DBC
  or its signal layout beyond what is already public, the NTRIP account, people's names
  or emails not already public, photos showing licence plates (photos 01-10).
- Screenshots or downloads of the NTU twin, which is built from the vendor's scan, until
  the vendor's permission is confirmed. Describing how it was built is fine.
- Marketing tone or claims we cannot back with a measurement or a run. Every number
  carries its date and conditions, or is left out.
- Presenting supervised driving as more than it is: perception is off by default on the
  cart, and the docs must say so.

## Constraints

- The site builds with the repo's own `mkdocs.yml` (Material, awesome-pages `.pages` nav,
  admonitions, mermaid via superfences). No new plugins.
- Pages follow the existing example template (Go-Kart, RoboRacer): Overview, Who should
  read, References, Contributors, Targeted use cases, ODD, Automation level, System
  architecture, Hardware (chassis, sensors, computing), Software.
- Contributors are named as NEWSLab, National Taiwan University; individual names only if
  the user supplies them.
- The cart repository (NEWSLabNTU/2026-ntu-lsa, public) is linked as the source, with the
  public tool repos: scensim, scenario-world-bridge, autoware_carla_bridge,
  autoware_isaac_bridge, cuda_ndt_matcher, autoware-localrepo (all checked public
  2026-12-23).
- Commit messages: Conventional Commits (the repo runs a semantic-pull-request check).
  The cspell check runs on changed text; add terms to `.cspell.json` as needed.

## Approaches

- **A. One case-study page** under Reference Designs. Smallest review, but advice stays on
  one page a section-browsing reader never opens.
- **B. A, plus a simulation page, plus field-example boxes in existing sections.**
  Puts advice where readers look; medium size. **Chosen by the user.**
- **C. B, plus rewriting the untested generic pages.** Most useful, but rewrites other
  people's sections and needs working group agreement. Deferred.

## Decided

- Option B, worked on a branch and pushed before any pull request (user, 2026-12-23).
- The branch lives on the NEWSLabNTU fork, cut from upstream `main`
  (`NEWSLabNTU/LSA-reference-design-docs`, branch `ntu-lsa-example`). Pull requests to
  the Foundation repository come later, after the user has reviewed the branch. (My call:
  a branch on the Foundation repository itself would publish a preview site under the
  Foundation's name at once.)

- **Photo** (user: pick one from the NAS logs): `2026 Golf Cart/2026-06-16 setup
  pictures/PXL_20260617_031901131.MP.jpg`, a 3/4 front view with no people, no other
  vehicles and no plate; resized to 1400 px, the two windshield stickers (a permit and a
  label) blurred, EXIF and GPS stripped, saved as
  `docs/get-started/NTU-GolfCart/images/ntu-golfcart.webp`. It shows the June 2026 rig.
- **No radar charts** (user): the GoKart/RoboRacer pages open with two charts scored
  against the Metrics Page; the NTU page leaves them out until someone who knows the
  working group's scoring can stand behind the scores. The page's overview says so.
- **Version described** (my call): the cart as it drives today, Autoware 1.5.0 from apt,
  with one line that a 2.1.0 port is under way. Links to the cart repository go to
  `main`, the long-lived line; numbers cite the dated document they come from.
- **Vendors** (my call): Turing Drive (the VCU) and the sensor makers are named, as the
  public cart repository already does. The company behind the NTU scan is not named.
- **Reproducibility of the twin** (my call): the simulation page says the tools are
  public and a reader brings their own scan and map; NTU's twin is not released.

## The pieces

1. **Case page** `docs/get-started/NTU-GolfCart/index.md`, nav entry "NTU Golf Cart" in
   `docs/get-started/.pages`, rows on the front page (`docs/index.md`, a "Field
   Deployments" or Production row) and in the Campus configuration of
   `find-your-reference-design.md`. Content, from `docs/hardware.md`, the roadmaps and
   research notes of the cart repository:
   - use cases: indoor basement loop, NTU campus routes; ODD in the repo's LSA-CAM terms
     where they fit;
   - automation level: supervised, safety driver, perception off by default;
   - architecture: master (x86 Advantech AFE-R750) and orin (AGX Orin), the link bridge
     between two ROS domains, as a mermaid diagram;
   - hardware: the chassis (Turing Drive VCU over CAN, speed limits), sensors (VLP-32C,
     Seyond Falcon, three GMSL cameras, ZED X, F9P with RTK), computing;
   - software: Autoware from apt (autoware-localrepo), the launch structure, cuda_ndt
     localization with GNSS or retroreflective-board initialization, the planning preset
     for a slow vehicle;
   - lessons learned: a short list of the mistakes that cost the most time (e.g. the VCU's
     speed unit change, the link saturating before the domain split, NDT needing wheel
     speed), each one line with what to do instead;
   - testing: simulation first (link to the simulation page), recording every drive.
2. **Simulation page** `docs/evaluation-and-testing/simulation/index.md` (my call on the
   location: testing on a twin is evaluation; the section has room). Why a twin of your
   own site; how NTU's was built (one scan and Autoware map, two exports: CARLA 0.9.16 and
   Isaac Sim), what the scenarios check (OpenSCENARIO with a verdict), the cart's own
   Autoware driving the Isaac twin, and the public tools. No twin screenshots.
3. **Field-example boxes**, a `!!! example "Field example: NTU golf cart"` admonition of a
   few lines each, linking to the case page:
   - ECUs (`hardware-configuration/ECUs/index.md`): one x86 and one Orin, and why two;
   - Sensors (`hardware-configuration/Sensors-and-Actuators/index.md`): what each sensor
     does on the cart and what it would not do;
   - Middleware (`software-configuration/middleware-configuration/index.md`): separate
     ROS domains and a bridge, with the measured link load;
   - Software (`software-configuration/getting-started/index.md`): installing Autoware
     from apt with autoware-localrepo as a third option beside source and Docker;
   - Evaluation (`evaluation-and-testing/index.md`): NDT accuracy and timing with their
     dates and conditions.

## Left to the builder

- Wording, section lengths, which lessons make the list, which numbers are solid enough
  to publish (each must trace to a document in the cart repository).
- Whether a mermaid diagram or a table reads better for each structure.
- Verifying the site builds locally (`mkdocs build` in the repo's Docker image or a venv)
  and that cspell passes.
