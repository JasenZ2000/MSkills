# BSD 视频预处理指南（试用前）

本指南针对 `data-video-preprocess` 0.1.0。真实 BSD 视频的选择、授权和验证由维护者完成；示例路径均为占位符。

## 支持范围

- 单文件或目录扫描（可递归）并读取解码器可提供的视频元信息。
- 按固定秒数间隔或固定帧序号间隔抽帧，写入独立输出目录。
- 文件级重复（内容哈希）和像素级完全相同图片识别；以保留/重复清单表达，不删除来源。
- `preprocess` 组合抽帧及可选精确去重；每次运行产生 JSON manifest 和样本级记录。

不支持剪辑、转码、近似/语义去重、自动删除或覆盖、远程/GPU执行、多进程优化、资产注册及任务调度。

## 调用示例

```text
algokit video scan "<BSD-video-or-directory>" --json
algokit video extract "<video.mp4>" --output "<new-run-dir>" --mode time --interval 1.0 --json
algokit video extract "<video.mp4>" --output "<new-run-dir>" --mode frame --interval 10 --json
algokit video dedup "<image-directory>" --output "<new-run-dir>" --mode pixel --json
algokit video preprocess "<video-directory>" --output "<new-run-dir>" --mode time --interval 1.0 --dedup pixel --json
```

Agent 自然语言示例：“只扫描 `<path>` 下的视频并报告时长、帧率和分辨率，不抽帧。”、“将 `<path>` 中每个视频按每 2 秒抽一帧，结果写入新目录，保留原文件并提供 manifest。”目录默认递归；仅扫描直接子项时使用 `--no-recursive`。

## 参数决策

先确认输入、递归、采样模式/间隔、独立输出位置及是否需要精确去重。时间间隔用于按时间目标采样；帧间隔用于按解码帧索引采样。帧率不稳定或变帧率视频应先小样本比对实际时间戳，不能把名义 FPS 推导的帧号时间当作精准媒体时间轴。不要对去重阈值自行猜测；近似去重当前不支持。

## 产物与检查

每个运行目录应包含工具报告的 Run Manifest、样本级处理记录及导出帧。核对 `status`、输入标识、参数快照、工具/Skill 版本、源视频—帧关系、帧序号/时间戳、保留/重复原因、错误和计数；并将 manifest 输出路径与磁盘文件逐项对账。源文件只读；使用新的、不存在的输出目录，冲突时停止，不覆盖。

## 已知限制

- 近似/视觉相似去重没有实现；精确像素重复不等同于语义近似。
- 当前无并行性能保证；大批量运行先做代表性小批测试并观察磁盘/CPU。
- VFR 的名义时间戳可能偏离真实 presentation timeline，工具后端/容器元数据也可能不完整。
- 裸 H.264 elementary stream 是否可解码取决于环境解码器及流参数，本项目不承诺支持；可解码性应先单文件验证。
- 生产数据、共享服务器及跨账户权限未在本指南中授权或验证。
