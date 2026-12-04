# logs 说明

- `v1.json` … `v3b.json` 是四版提示词的真实原始响应（含完整请求体、回复、usage、耗时）。
- **实际推理模型以 `/v1/models` 和 `response.model` 为准：`qwen2.5-0.5b-instruct`。**
- 本次运行使用的客户端脚本在请求体的 `model` 字段里保留了早期占位名 `bonsai-2-2b`；本地 OpenAI 兼容服务不校验该字段，实际加载并生成的是 Qwen2.5-0.5B-Instruct。该字段仅为客户端标注，不影响输出。`run_prompts.py` 已修正为启动时先查询 `/v1/models` 并把服务端真实模型名写进请求。
- `outputs.md` 为四份回复原文的整理稿；`verify.json` 为 v3/v3b 的 JSON 可解析性与字段齐全度检查结果。
