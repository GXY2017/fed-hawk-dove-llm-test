# 美联储讲话鹰鸽打分：三种大模型读法的小样本对比

**这是一次小样本测试。** 样本是 90 篇：89 篇美联储理事会的讲话和作证，加 1 篇采集时混入的非讲稿页面，另加 496 句公开的人工标注句。结论只对这批样本成立，不能当作对全部美联储讲话的评估。分数是模型按评分表读文字得到的判断，不是美联储的数据，也不是投资建议。

*English summary.* A small test, not a full evaluation: 90 documents — 89 speeches and testimonies by Federal Reserve Board members and one non-speech page that entered at collection, which all three set-ups correctly read as "no stance" — were scored hawkish/dovish by three LLM set-ups under one fixed rubric — Claude Sonnet 5.5, GLM-5.4 without thinking, GLM-5.4 with thinking. The benchmark is the human-labelled test split of the Georgia Tech FOMC data set (496 sentences). On that benchmark GLM-5.4 with thinking has the highest weighted F1 (0.706 against 0.674 and 0.644). No human labels exist at document level; there the three set-ups are close to each other (median gap 7.7 points on a 200-point scale).

![三种读法的对比](compare.png)

## 结论

- **以人工标注为基准，GLM-5.4 开思考最好。** 加权 F1 0.706，Sonnet 5.5 是 0.644，GLM-5.4 关思考是 0.674。开思考比 Sonnet 高 0.062（95% 区间 +0.028 到 +0.097），比关思考高 0.032（+0.005 到 +0.059）。对关思考的区间下限只有 0.005，优势不大。
- **差别在表态的句子上。** 人工标为鹰派的句子，Sonnet 判成鹰派的只有 46%，两种 GLM 都是 60%。Sonnet 只对 43% 的句子表态，人工标注是 50%。
- **讲稿层面三种读法很接近。** 逐句汇总的文档分，三者最高减最低的中位数是 7.7 分（满刻度 200），九成讲稿不超过 13.8 分。换模型不改变一篇讲话偏鹰还是偏鸽的判断。这一层没有人工标注，分不出谁更准。

## 样本和来源

**讲稿。** 90 篇里 89 篇是美联储理事会成员的公开讲稿：82 篇讲话、7 篇国会作证，发布于 2023-01-19 至 2026-11-20，涉及 10 位成员。全文取自理事会网站的讲话列表 <https://www.federalreserve.gov/newsevents/speeches.htm> 和作证列表 <https://www.federalreserve.gov/newsevents/testimony.htm>。每一篇的日期、发言人、标题、原文地址和三种读法的分数在 [sample_documents.csv](sample_documents.csv)。

**怎么抽的。** 候选是 2022-09 以来同时被 Econvitals Fedspeak Tracker 收录的理事会讲话和作证。按它给的分数从最鸽到最鹰等距抽 60 篇，再从它判为"无立场"的讲稿里随机抽 30 篇。Econvitals 的分数只用来分层，让样本覆盖鹰、鸽、无立场三种情况；它本身是另一套大模型读数，本测试不把它当标准答案。

**混入的 1 篇非讲稿页面。** 理事会列表里，同一篇讲话在第二场活动上重讲时会另列一条，没有链接。采集脚本把这一条抓成了理事会首页。它留在样本里：三种读法都判它"无立场"，对一个不含货币政策立场的页面，这是正确的判断。清单的 `note` 列标出了这一篇。

**基准。** 佐治亚理工 FOMC 数据集的测试集，496 句，人工标为鸽派 135 句、鹰派 114 句、中性 247 句。数据集见 <https://huggingface.co/datasets/gtfintechlab/fomc_communication>，论文是 Shah、Paturi、Chava，*Trillion Dollar Words: A New Financial Dataset, Task & Market Analysis*，ACL 2023。数据集许可为 CC BY-NC 4.0，这里只报告测试结果，不转载句子。

## 方法

两条线并行，用同一批讲稿，互相对照。

**逐句线。** 整篇讲稿一次送入模型，每句返回五项：相关度（0–100，作权重）、立场（1 明确鸽派到 5 明确鹰派）、渠道（政策、形势、无）、主题、是否前瞻。评分表全文在 [rubric/sentence_v1.md](rubric/sentence_v1.md)。文档分是按相关度加权的立场平均，换算到 −100（最鸽）到 +100（最鹰）：

```
文档分 = 200 × Σ(相关度 × (立场 − 1) / 4) ÷ Σ相关度 − 100
```

相关度总和不到 3（约三句完全相关的话）的讲稿不出文档分。按相关度加权、用正负一百刻度的做法参考了 J.P. Morgan 的 Hawk-Dove Score。

**整篇线。** 模型读完全文直接给一个分数，−3（强烈鸽派）到 +3（强烈鹰派），步长 0.5；没有货币政策内容的判"无立场"，不记 0。评分表在 [rubric/document_v1.md](rubric/document_v1.md)，刻度和规则改编自 Econvitals 公开的评分表。

**盲读。** 模型看不到发言人、日期和标题，只看正文。

**三种读法。** 同一份评分表、同样的输入：

| 读法 | 模型和设置 | 每篇读几次 |
|---|---|---|
| Sonnet 5.5 | Claude Sonnet 5.5，effort medium | 2 |
| GLM-5.4 关思考 | 智谱 GLM-5.4，关闭思考 | 2 |
| GLM-5.4 开思考 | 智谱 GLM-5.4，开启思考 | 1 |

多次读数的合并：逐句分先对每句取平均再汇总，整篇分取中位数。

**与基准比较。** 496 句标注句每 50 句一组送入逐句评分表，并告诉模型这些句子互不相关。立场 1–2 算鸽派，4–5 算鹰派，3 算中性，再与人工标注比。三者的比较只用各自的第一次读数。区间是对句子重抽样 4,000 次的 95% 区间，三种读法用同一批重抽样，所以两两之差是成对比较。

## 结果

对人工标注（496 句，第一次读数）：

| | Sonnet 5.5 | GLM-5.4 关思考 | GLM-5.4 开思考 |
|---|---:|---:|---:|
| 加权 F1 | 0.644 | 0.674 | 0.706 |
| 95% 区间 | 0.599–0.686 | 0.633–0.714 | 0.666–0.745 |
| 加权 F1，两次读数平均 | 0.658 | 0.670 | — |
| 准确率 | 0.649 | 0.673 | 0.706 |
| 双方都表态时方向相同 | 0.895 | 0.876 | 0.886 |
| 方向判反的句子 | 16 | 23 | 22 |
| 标为鸽派的 135 句，判成鸽派 | 61% | 70% | 76% |
| 标为鹰派的 114 句，判成鹰派 | 46% | 60% | 60% |
| 标为中性的 247 句，判成中性 | 75% | 69% | 72% |
| 模型表态的句子占比（人工标注 50%） | 43% | 53% | 53% |

数据集论文里微调的 RoBERTa-large 加权 F1 是 0.717。

讲稿层面，三种读法之间（90 篇里 56 篇三者都出了逐句文档分，58 篇三者都给了整篇分）：

| 两两比较 | 逐句文档分相关系数 | 平均绝对差（满刻度 200） | 整篇分相关系数 | 平均绝对差（满刻度 6） |
|---|---:|---:|---:|---:|
| Sonnet 5.5 对 GLM-5.4 关思考 | 0.965 | 6.2 | 0.953 | 0.34 |
| Sonnet 5.5 对 GLM-5.4 开思考 | 0.972 | 6.0 | 0.940 | 0.47 |
| GLM-5.4 关思考 对 GLM-5.4 开思考 | 0.977 | 4.9 | 0.961 | 0.29 |

- 逐句文档分的三者分差：中位数 7.7，九成讲稿不超过 13.8，最大 28.3；56 篇里 40 篇在 10 分以内，2 篇超过 20 分。
- 三者方向不一致（有正有负）的讲稿 6 篇，读数的绝对值都不到 20，都在零附近。
- 整篇分的三者分差：58 篇里 42 篇不超过半档，10 篇相差 1 档及以上，最大 1.75 档。
- "有没有立场"的判定，90 篇里三者只有 1 篇不一致。
- 28 篇三种读法都不出逐句文档分（货币政策内容太少），6 篇只有部分读法出分。

成本：GLM-5.4 开思考逐句读一篇平均输出约 1.1 万 token，是关思考的 9 倍。

## 局限

- **样本小。** 90 篇文档，496 句标注句。加权 F1 的区间约 ±0.04，只反映句子抽样，不含同一模型重读的波动（Sonnet 第一次读数 0.644，两次平均 0.658）。
- **读数次数不同。** GLM-5.4 开思考只读一次，另两种各读两次。讲稿层面的比较里，它的读数没有经过平均。
- **基准只有句子级。** 标注句是脱离上下文的单句，而正式打分是把句子放在全文里读。标注本身有噪声：回顾历史、"温和""大体平衡"这类句子常被标成鹰或鸽，本评分表判为中性。
- **讲稿层面没有人工标注。** 那一层只能说三种读法彼此接近，不能说哪一种对。
- **抽样依赖另一套读数的覆盖范围。** 候选限于 Econvitals 收录的讲稿，并按它的分数分层。
- **只有理事会。** 没有 12 家储备银行行长，也没有采访和问答。
- **模型可能知道后来的事。** 模型读 2023–2025 年的讲稿时可能已经知道随后的利率走势，这些分数不能直接当作当时可得的信息。

## 文件

| 文件 | 内容 |
|---|---|
| `compare.png` | 对比图。第一行是对人工标注的结果，下三行是讲稿层面三种读法之间的差异 |
| `sample_documents.csv` | 90 篇文档：日期、发言人、类型、标题、原文地址、句数、备注（`note` 标出那篇非讲稿页面），三种读法的逐句文档分（`hds_*`）和整篇分（`whole_*`，`NA` 为无立场，空为没有分） |
| `rubric/sentence_v1.md` | 逐句评分表 |
| `rubric/document_v1.md` | 整篇评分表 |

## 来源

- 美联储理事会讲话与作证：<https://www.federalreserve.gov/newsevents/speeches.htm>、<https://www.federalreserve.gov/newsevents/testimony.htm>
- 佐治亚理工 FOMC 数据集：<https://huggingface.co/datasets/gtfintechlab/fomc_communication>
- Econvitals Fedspeak Tracker：<https://econvitals.org/tools/fedspeak/>
