# 第08讲 三种提示词策略对比（实验代码与原始数据）

2026 秋《数字媒体程序设计》· 第 08 讲 大模型与智能体

任务：把一份 800 字左右的会议记录总结成 5 条待办。
四版提示词共用同一模型、同一材料、同一采样参数（temperature=0.7、max_tokens=600），
**唯一变量是提示词文本**。

## 目录

| 路径 | 说明 |
|---|---|
| `data/meeting_notes.md` | 实验材料：879 字符的会议记录（5 议题 / 4 负责人 / 6 日期 / 2 争议 / 1 隐含决策） |
| `prompts/v1_zero_shot.md` | v1 零样本提示 |
| `prompts/v2_role_format.md` | v2「角色 + 格式 + 约束」提示 |
| `prompts/v3_cot_json.md` | v3「思维链 + JSON 输出」提示 |
| `prompts/v3b_cot_json_v2.md` | v3b 迭代版：相对 v3 **只改一个变量**（新增 `evidence` 字段 + 7 字段必填、缺失填 null、输出前自检） |
| `run_prompts.py` | 调用脚本（模型地址/型号/参数全部走环境变量，不硬编码） |
| `logs/v1.json` … `logs/v3b.json` | 每版的完整请求与原始响应（含 token 数、耗时） |
| `logs/outputs.md` | 四版输出的可读原文 |
| `logs/verify.json` | 输出校验结果（JSON 可解析性、字段齐全度等） |
| `scores.json` | 完整性 / 准确性 / 格式三项 1–5 分评分与依据 |
| `verify_outputs.py`、`make_chart.py` | 校验脚本、评分对比图脚本 |

## 运行方式

```bash
# 1) 准备任意 OpenAI 兼容服务，配置环境变量（不写进代码）
set LLM_API=http://127.0.0.1:8080/v1/chat/completions
set LLM_MODEL=<your-model-id>

# 2) 跑四版提示词，生成 logs/*.json 与 logs/outputs.md
python run_prompts.py

# 3) 校验与画图
python verify_outputs.py
python make_chart.py
```

## 评分结果（三项各 1–5 分，满分 15）

| 版本 | 完整性 | 准确性 | 格式 | 总分 | 排名 |
|---|---|---|---|---|---|
| v1 零样本 | 2 | 2 | 1 | 5 | 3 |
| v2 角色+格式+约束 | 2 | 2 | 2 | 6 | 2 |
| v3 思维链+JSON | 1 | 1 | 2 | 4 | 4 |
| v3b 字段校验+自检 | 2 | 2 | 4 | 8 | 1 |

结论：**可机器校验的格式约束最有效**（v3→v3b 格式分 2→4、字段齐全度 5/6→7/7）；
角色设定只带来 +1；思维链在 600 token 上限内反而把 JSON 挤成占位符。
