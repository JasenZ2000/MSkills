# Tool Spec

## Package and command

Python distribution 名：`algorithm-tools`；import package：`algorithm_tools`；CLI：`algokit`。三者沿用 Phase 0 命名，1A 固化。Package runtime 无第三方依赖，目标 Python `>=3.9`；测试 extra 单独提供 pytest。项目采用 `pyproject.toml` 和单一 console entry point。

CLI 具名参数、完整 help、机器可读 JSON；stdout 放结果，stderr 放诊断；0 表示命令成功执行，非零用于参数/配置/运行错误。`doctor` 的 0 表示诊断完整执行，是否 ready 由 JSON 的 `status` 区分。日志/异常不打印秘密。只读诊断不修改配置、不连接服务器。

本阶段接口：

```text
algokit version [--json]
algokit doctor [--json] [--config FILE]
algokit config validate [--json] [--config FILE]
```

## Tool contract compatibility

`algorithm-tools` 自身 semver（当前 0.1.0）与稳定的 `tool_contract_version`（当前 1）分开。Skill frontmatter 声明兼容 contract；工具 JSON 输出该值。兼容的小版本升级不要求改 Skill；破坏性输出/API 改动须提升 contract 并升级 Skill，避免 Skill 与工具版本漂移。

## Config contract v1

JSON object: `schema_version: 1`; `profile` object with non-empty `name`; optional `data_roots`/`model_roots` arrays of non-empty strings; optional `output_root` string or null. Empty roots are valid. No network API schema or secret field is introduced now.

## Minimal diagnostics output

`doctor --json` returns `schema_version`, `tool_contract_version`, `tool_version`, runtime Python/OS, Codex CLI availability/version, `skill.found_on_disk`/scope, configuration status/source/profile/error, and overall `ready` or `needs_configuration`. No full env dump, credential or private server paths. Disk presence is a local check; only actual Codex invocation proves the Skill was discovered/loaded.

## Future structured outputs

Domain tools should version I/O contracts when implemented. Detection output will need coordinate system, units, image size and class map; dataset transforms need source/target, mapping and loss notes; frame extraction needs selection/timestamp and encoder settings. Do not create future schemas before real fixtures define semantics.

## Tests

Unit tests cover version, CLI JSON, invalid/missing config and discovery-location checks. Static validator tests cover frontmatter and directory/name consistency. Use temp directories; no GPU, private data, server or production API.

## Video CLI contract (Phase 2A)

Video/image functionality is optional (`scripts/install_runtime.py --venv <new-path> --video` or install the package extra into that isolated venv); core install remains dependency-light. Commands emit one JSON object to stdout; contract version is included. `video scan` is read-only. `extract` and `preprocess` require a new output directory and refuse existing output. Time interval selects the first decoded frame at/after each target second; frame interval selects indices 0, N, 2N. Timestamps are nominal `frame_index / reported_fps` because OpenCV does not expose reliable container presentation timestamps through this interface. `dedup --mode file` is byte-identical SHA-256; `pixel` is exact decoded array equality. Neither is visual near-duplicate detection. Dedup writes a manifest only; it does not remove/copy input images. Per-run schema is currently version 1 and manifests include input path/size/mtime identifiers, sample mapping, status/counts/errors and contract/tool versions. In this first coupled release the bundled Skill version is the package release version; future independent Skill release semantics require an explicit spec change. Scan JSON includes a run ID but does not write a manifest because scan is read-only.

