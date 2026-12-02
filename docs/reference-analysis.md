# Reference Analysis

## Scope and method

Phase 0 reviewed the local, already-cloned snapshots at `references/skills` (NVIDIA/skills) and `references/tao-skill-bank` (NVIDIA-TAO/tao-skill-bank). They are read-only research inputs; no files there were intentionally changed. The notes below describe those local snapshots, not a claim about upstream HEAD.

Snapshot observations: NVIDIA/skills contains approximately 504 skill directories and four generated plugin bundles; TAO skill bank contains 82 skills across five layers (15 applications, 5 core, 19 data, 36 models, 7 platform). Counts can change as repositories evolve.

## NVIDIA/skills — catalog and distribution layer

| Local reference | Observed design | Fit for this department |
|---|---|---|
| `references/skills/README.md` (Quickstart, Skill Catalog, Plugin Catalog, verification) | One catalog exposes individually installable Skills and grouped product plugins to several agent clients; separates discovery from install. | Borrow a concise department catalog and clear install instructions later. Do not initially target many agents/marketplaces; Codex is the stated first runtime. |
| `references/skills/skills/accelerated-computing-cudf/SKILL.md` | Skill is an instruction entry point with compatibility, role, critical rules, task paths and pointers to deeper references. | Borrow short routing/decision guidance and layered reference docs. Replace NVIDIA-specific product/version rules with verified department rules. |
| `references/skills/skills/dicom-metadata-extract/SKILL.md` and its `AGENTS.md` | Small end-to-end skill emphasizes a narrow task, stable script entry point, input/output contract, limitations and validation. | Strong minimum-skill pattern. The referenced DICOM code is not a basis for our implementation. |
| `references/skills/plugins/README.md` | Plugin directories are generated bundles; source definitions live elsewhere; generated output should not be edited directly. Supports copy/symlink tradeoffs. | Borrow single source of truth/build outputs if we later need multi-skill bundles. For the MVP, plain versioned repo/package installation is simpler. |
| `references/skills/plugins.d/README.md` | YAML plugin source definitions generate per-client manifests and marketplace registries; skills remain canonical in one catalog. | Borrow generated metadata only when multiple Codex/other client formats actually need it. Avoid premature generator/marketplace work. |
| `references/skills/plugins.d/nvidia-skills.yml` and `references/skills/plugins/nvidia-skills/skills/nvidia-skill-finder/SKILL.md` | Discovery plugin loads a finder rather than every skill; distinguishes recommending from installing and includes negative routing rules. | Useful once the department bank becomes large. Initial catalog is small; documentation/index and Codex matching may suffice. Never copy the NVIDIA-specific finder or its catalog assumptions. |
| `references/skills/.github/workflows/validate-plugins.yml`, `.github/scripts/build-plugins.py`, `plugins/README.md` | Generated-tree drift and version checks are automated; build output is treated as derived. | Borrow source/output consistency tests if we generate plugin artifacts. Not needed for a single package and direct Skill tree in Phase 1. |
| `references/skills/skills/*/evals/evals.json`, `BENCHMARK.md` | Skills may include routing/behavior examples and benchmark reporting; evaluation is distinct from packaging. | Borrow positive/negative routing tests and explicit behavior assertions. Keep GPU/API live evals opt-in and authorized. |
| `references/skills/CONTRIBUTING.md`, `SECURITY.md`, root license files | Open-source contribution clearance, DCO, source ownership, security disclosure and licensing are explicit. | Borrow ownership/license review and secret/security checks. Internal governance should match company policy, not blindly copy public OSS licensing/DCO requirements. |

**Takeaway:** NVIDIA/skills solves broad catalog discovery, plugin packaging, verification and multi-agent distribution. It is a good reference for eventual discoverability/release governance, but is larger than our first internal deployment need.

## NVIDIA-TAO/tao-skill-bank — product workflow and execution layer

| Local reference | Observed design | Fit for this department |
|---|---|---|
| `references/tao-skill-bank/AGENTS.md` | A central runtime guide routes model/data/application/platform Skills, imposes a workflow, and handles state/resumption. | Borrow an explicit operational entry guide and cross-skill routing after real skills exist. Tailor it to image algorithms; do not import TAO-specific assumptions. |
| `references/tao-skill-bank/README.md` (What's in the bank, Execution, CI, branching/release) | Separates models, data, platform and applications; claims SDK-free execution through native CLIs and a four-verb platform contract; explains tagged releases and installation. | Strong conceptual split for our proposed layers, stable CLI/API boundary and pinned releases. Our scheduler contract must be based on the actual internal platform API. |
| `references/tao-skill-bank/skills/models/tao-train-visual-changenet/SKILL.md` | Model Skill owns model/action guidance and links schema, templates, scripts, evals and references. | Borrow model-specific instruction + explicit data/config constraints. Our first target is video/data work, so avoid starting with model training abstraction. |
| `references/tao-skill-bank/skills/models/tao-train-visual-changenet/references/skill_info.yaml` | Structured action metadata declares container image, command, config mode, typed inputs/outputs and upload exclusions. | Borrow machine-readable contracts for stable CLI/API and outputs. Do not replicate TAO's image/action schema where our tasks do not need containers. |
| `references/tao-skill-bank/skills/platform/tao-run-on-docker/SKILL.md` | A platform Skill implements `submit/status/logs/cancel` over native Docker, with preflight, staging, redaction and job record interaction. | Borrow adapter separation and consistent lifecycle verbs. Our existing scheduler—not Docker—is the likely training backend; no platform selection assumptions until confirmed. |
| `references/tao-skill-bank/skills/core/tao-launch-workflow/SKILL.md` | Central pre-launch gate confirms platform, credentials, image, dataset, compute and launch review; discourages side effects before preflight. | Borrow proportionate confirmation gates for expensive/remote writes. Adapt to preview-before-write and user consent. |
| `references/tao-skill-bank/scripts/tao_job_record.py` and `skills/core/tao-artifacts/` | Record-first job ID, state transitions, atomic writes, credential redaction, backend reference and explicit truth-source distinction. | Borrow important-task provenance, terminal-state rules, redaction and authoritative backend polling. Our minimal JSON filesystem record must be tested on actual shared storage before claiming concurrency safety. |
| `references/tao-skill-bank/scripts/list_tao_capabilities.py` and `skills/core/tao-list-capabilities/SKILL.md` | Capabilities are computed from packaged metadata; platform skills self-register by directory convention instead of a second manually maintained registry. | Borrow generated capability summaries from the canonical Skill tree. Keep simple initially; test that metadata stays in sync. |
| `references/tao-skill-bank/docs/skill-requirements.md`, `docs/authoring.md`, `scripts/validate-skills.sh` | Strict frontmatter and size rules, eval requirements, path/contract/dependency validation and security-scanner considerations. | Borrow a lightweight linter and required evals. Do not adopt NVIDIA-specific author/license/signing rules as our requirements without policy review. |
| `references/tao-skill-bank/skills/applications/tao-run-deft-aoi/SKILL.md` | Large workflow has staged instructions, explicit state, completion evidence and context discipline. | Borrow resumable stages and completion evidence for future training pipelines; do not make a general workflow framework before the first actual pipeline. |
| `references/tao-skill-bank/integrations/nemoclaw/AGENTS.md` | A special runtime integration gives environment-specific tool routing, host/workspace path rules and operational conventions. | Borrow keeping environment-specific guidance isolated. Our Windows/Linux/server profile differences belong in config/adapters, not copied into every Skill. |
| `references/tao-skill-bank/.github/workflows/static-tests.yml` | CI runs unit, regression and contract/install checks; GPU-oriented evals can be separate. | Borrow fast mock-based CI and opt-in external tests; avoid CI requiring proprietary data or GPU by default. |

**Takeaway:** TAO skill bank is closest to our workflow needs: modular knowledge plus a reusable executable package, typed contracts, platform adapters, run tracking and staged preflight. It is also highly specialized and complex; reuse principles, not its TAO schemas, SDK rules, extensive workflow machinery or release ecosystem.

## Architecture choices for our project

| Choice | Benefit | Cost/risk | Phase 0 disposition |
|---|---|---|---|
| Markdown-only Skills with ad-hoc scripts | Fast start, minimal dependencies | Parameter editing, duplicated scripts, weak testability/provenance | Reject as complete architecture; use Markdown only for guidance. |
| Skills + one installable Python package/CLI | Reusable and testable; stable interface across Codex/Windows/Linux; no Harness dependency | Package/version/config maintenance | Recommend. Start small and add domain modules on demand. |
| Per-host permanent service/microservices | Central operations and credentials | Deployment, uptime, network/security and on-call burden | Defer; not justified. |
| New DB/asset registry/UI/orchestrator | Central search and coordination | Operational complexity and conflicts with current constraints | Explicitly out of scope. Allow direct paths and file-based records initially. |
| Native platform adapter over SCP/API and existing scheduler | Fits current processes; avoids new scheduler | Need confirmed API/SSH semantics and profile security | Incremental candidate; mock first, real integration later. |

## Decisions versus open questions

**Recommended now:** independent repository; Agent Skills-style `SKILL.md`; one Python package/CLI; Server Profile; direct paths; read-only source; run record for important work; offline eval + unit/contract tests; pinned version release and rollback.

**Do not decide yet:** actual server names/paths/accounts, scheduler API/base URL/auth and status semantics, ComfyUI endpoint/version/auth, data-classification policy, Python versions installed on target servers, private package index/installation location, shared filesystem lock semantics, canonical detection output schema, dedup algorithm/thresholds and metric definitions. These require the owners or representative fixtures.

## Non-copying rule

The reference repos are research inputs only. This project should author its own code, prompts, schema, tests, manifests and policy. Do not bulk-copy NVIDIA files, proprietary product guidance, trademarks, signatures, eval data or package assets. Reimplement only generic ideas (layer separation, explicit contracts, tests, provenance) and review licenses for any future third-party content.


## Phase 2A: `data-video-preprocess` reference analysis (read-only)

The reference checkouts remain ignored and untouched.

| Concrete reference | Observed implementation (read, not inferred from names) | Relevance / disposition |
|---|---|---|
| `references/BSD-yolov5/1-data-process/util/util_VD/OriProcess_Video2Img.py` (active code from `process_single_video`, `Video2Img`) | OpenCV `VideoCapture`; sequential decode; save when zero-based decoded frame counter `% step == 0`, including frame 0; JPEG quality 90; filename `<stem>_<frame:06d>.jpg`; testset overrides step by reported total: <=100→4, <=1000→6, <=5000→8, <=10000→10, above→15. Non-recursive directory scan for `.avi/.AVI/.mp4/.MP4/.h264`; fixed `Pool(processes=12)` per call; output is sibling `<stem>` or `prelabel/<stem>`; mkdir allows reuse/overwrite collisions. Read/open errors print and return; write result is not checked; progress uses reported total frame count. | Preserve sequential decode, frame-0 inclusion, quality intent and bounded per-video isolation. Do not inherit implicit testset step overrides, fixed 12 processes, path assumptions, collisions or weak write/error accounting. New CLI makes sampling explicit, recursive scan default, independent output and manifests. |
| `references/dataProcessTools/plugins/video_processing/extract_frames.py` and adjacent `README.md` | OpenCV optional import; explicit-frame mode sorts/deduplicates requested frame indexes and random-seeks via `CAP_PROP_POS_FRAMES`; interval mode computes `range(0,total_frames,interval)` but sequentially decodes and checks modulo. Both write `<prefix>_<index:06d>.jpg`, report some read/write errors and release capture. Output directory is reusable; metadata count drives expected range/progress. | Useful explicit validation and cleanup patterns. New initial CLI deliberately implements two unambiguous interval modes, not arbitrary frame lists or random-seek behavior; reliable per-sample records and collision refusal are added. |
| `references/BSD-yolov5/1-data-process/util/util_VD/Sidehash_dedup.py` | Active final block reads only lowercase `.jpg`, sorts numeric suffixes, grayscale decodes, resizes each to 256×256, compares only adjacent images using SSIM with hardcoded 0.98, keeps first and later samples below threshold, copies kept files to a hardcoded destination. `absdiff.mean()` is computed but unused. Earlier alternative blocks are commented; one commented implementation deletes duplicates based on hash/Hamming thresholds. | This is *sequence redundancy filtering*, not global visual-duplicate clustering. Threshold/resize/grayscale/adjacent-only semantics may discard valid training frames. Not enabled in this release; no silently chosen near-duplicate default. |
| `references/BSD-yolov5/1-data-process/util/conver_video.py` | Non-recursive `.h264` glob, invokes `ffmpeg -y -c:v copy` to same-stem MP4, so existing destination can be overwritten; subprocess check raises on command failure. | Transcoding/remuxing is out of initial safe scope. No conversion is performed. |

### Implemented behavior and known gaps

`video scan` reports OpenCV metadata and decode-open status. `extract` supports explicit seconds or decoded-frame interval, sequential decode, deterministic sorted input order and video ordinal in output names. `dedup` supports only file-byte SHA-256 or exact decoded-pixel equality; it emits a keep/duplicate manifest and never removes or copies source images. `preprocess` composes extraction and optional dedup manifest. Unsupported container timestamps are represented as nominal frame-index/FPS values. Video codec support follows the installed OpenCV build; Linux and representative department codecs remain untested. No fixed multiprocessing is used yet: correctness/provenance is prioritized pending workload benchmarks.
