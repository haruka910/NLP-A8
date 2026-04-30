# Week 9 随堂 Vibe 实验：机器翻译机制与质量评测系统

这是一个基于 Streamlit 的 NLP 教学实验应用，用于帮助学生观察机器翻译系统的基本机制，并比较规则机器翻译、神经机器翻译和 BLEU 自动评测之间的关系。

## 实验背景

机器翻译经历了从基于规则的方法到统计机器翻译，再到神经机器翻译的发展过程。本实验聚焦课堂中最容易观察的三个问题：

- 基于规则的机器翻译为什么容易受到词典覆盖、语序和上下文限制；
- 神经机器翻译如何通过端到端模型生成更自然的译文；
- BLEU 如何用 n-gram 匹配自动评估机器译文质量，以及它为什么不能完全替代人工评价。

## 功能模块

### 模块 1：NMT Engine

- 输入英文句子；
- 支持 Mock 快速演示模式；
- 支持 Hugging Face 真实模型模式；
- 默认模型为 `Helsinki-NLP/opus-mt-en-zh`；
- 自动检测 CPU / CUDA GPU；
- 模型使用 `st.cache_resource` 缓存；
- 模型加载失败时页面不会崩溃，可切换回 Mock 模式继续演示。

### 模块 2：Rule-based vs NMT

- 使用英汉词典进行纯逐词直译；
- 支持少量短语规则增强；
- 三列对比纯规则逐词直译、短语规则增强翻译和 NMT 译文；
- 展示 token 命中情况；
- 自动提示习语、一词多义、语序、OOV、上下文建模和规则覆盖问题。

### 模块 3：BLEU Evaluation

- 输入 Source、Reference 和 Candidate；
- 支持 BLEU-1、BLEU-2、BLEU-3、BLEU-4；
- 支持字符级中文切分；
- 如果环境安装了 `jieba`，支持 jieba 分词；
- 展示 BLEU 分数、百分制分数、进度条和解释；
- 展示 Reference tokens、Candidate tokens；
- 展示 1-gram 到 4-gram 的简单匹配概览；
- 提供 BLEU 局限性说明和观察实验案例。

## 安装依赖

建议使用虚拟环境。

```bash
pip install -r requirements.txt
```

依赖包括：

- `streamlit`
- `transformers`
- `torch`
- `nltk`
- `pandas`
- `jieba`
- `sentencepiece`
- `sacremoses`
- `safetensors`

## 运行方式

在项目目录中运行：

```bash
streamlit run app.py
```

如果系统无法识别 `streamlit` 命令，可以使用：

```bash
python -m streamlit run app.py
```

启动后在浏览器中打开：

```text
http://localhost:8501
```

## 推荐实验流程

1. 进入模块 1，输入英文句子，先使用 Mock 快速演示模式生成译文。
2. 切换到 Hugging Face 真实模型模式，观察真实 NMT 译文和推理耗时。
3. 进入模块 2，点击“生成并保存规则翻译”，比较逐词直译、短语规则增强翻译和 NMT 译文。
4. 观察错误分析卡片，讨论习语、一词多义、语序和 OOV 问题。
5. 进入模块 3，输入或修改 Reference 中文参考译文。
6. 选择 BLEU 类型和中文切分方式，点击“计算 BLEU 分数”。
7. 观察 token、n-gram 匹配概览和 BLEU 局限性说明。

## 示例输入

可以在课堂中使用以下英文句子：

```text
It rains cats and dogs.
```

```text
The pen is in the box.
```

```text
The box is in the pen.
```

```text
Machine translation is difficult because language has context.
```

推荐 BLEU 参考译文示例：

```text
下着倾盆大雨。
```

候选译文示例：

```text
外面下着大暴雨。
```

## 常见问题

### 1. Hugging Face 模型下载失败怎么办？

真实模型模式第一次运行时需要从 Hugging Face 下载 `Helsinki-NLP/opus-mt-en-zh`。如果网络不可用、下载超时或本地缺少依赖，页面会显示错误信息。

处理方式：

- 在模块 1 中切换回“Mock 快速演示模式”；
- 使用 Mock 模式完成课堂演示闭环；
- 网络恢复后再尝试 Hugging Face 真实模型模式。

### 2. 为什么第一次真实模型翻译比较慢？

第一次运行需要下载并加载模型。后续运行会通过 `st.cache_resource` 缓存模型，速度通常会更快。

### 3. 为什么模块 2 的规则翻译看起来很生硬？

模块 2 的设计目标是展示规则系统的局限。逐词直译主要依赖词典，不理解上下文；短语规则只能覆盖少量固定表达，不能泛化到所有句子。

### 4. 为什么 BLEU 分数和人的感觉不完全一致？

BLEU 主要依赖 n-gram 重合。语义接近但表达不同的译文可能得分偏低；词汇相同但语序较差的译文可能仍有一定分数。因此 BLEU 适合做自动参考指标，但不能完全替代人工评价。

## BLEU 分数如何理解

本项目中 BLEU 分数范围为 0 到 1：

- `0.00 - 0.20`：匹配度较低；
- `0.20 - 0.40`：有部分词汇匹配，但质量可能一般；
- `0.40 - 0.70`：匹配度较好；
- `0.70 - 1.00`：与参考译文非常接近。

需要注意：BLEU 高不一定表示译文完全正确，BLEU 低也不一定表示译文完全错误。课堂讨论时应结合人工判断、语义正确性和表达自然度综合分析。

## session_state 共享变量

三个模块通过 `st.session_state` 共享核心实验状态：

- `source_text`
- `nmt_translation`
- `rule_translation`
- `bleu_score`

这保证了模块 1 生成的原文和 NMT 译文可以被模块 2 和模块 3 继续使用。
