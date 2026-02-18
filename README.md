# Sentence Segmentation

英文长句语义分割工具。

## 原理

```
输入文本 → spaCy 分句 → 规则后处理 → 输出句子列表
```

- **spaCy**: 句子边界识别
- **规则后处理**: 合并短句(<8词)、拆分长句(>30词)

## 运行

```bash
uv sync
uv run python main.py              # 处理 data/samples.json
uv run python main.py --cli "..."  # 处理单条文本
```

## 配置

修改 `config.yaml`:

| 参数 | 默认值 | 说明 |
|------|--------|------|
| min_words | 5 | 最小句子词数 |
| max_words | 30 | 超过则拆分 |
| merge_threshold | 8 | 小于此值合并到前句 |

## 输出

结果保存在 `data/results.json`。

## 开发

- 使用 `uv` 管理包，禁止 pip/pip3