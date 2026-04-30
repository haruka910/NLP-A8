import streamlit as st

from module_1_nmt_engine import render_nmt_engine_tab
from module_2_rule_vs_nmt import render_rule_vs_nmt_tab
from module_3_bleu_evaluation import render_bleu_evaluation_tab


def inject_academic_style():
    st.markdown(
        """
        <style>
        :root {
          --paper: #f4f0e8;
          --panel: #fffdf8;
          --ink: #1f2a37;
          --muted: #5f6874;
          --line: #d8cdbd;
          --accent: #8a4b14;
          --accent-soft: #efe2cf;
          --gold-soft: #f5ead2;
        }

        .stApp {
          background: var(--paper);
          color: var(--ink);
          font-family: "Trebuchet MS", "Segoe UI", sans-serif;
        }

        h1, h2, h3, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
          font-family: Georgia, "Palatino Linotype", "Noto Serif SC", serif;
          color: var(--ink);
          letter-spacing: 0;
        }

        p, li, label, .stMarkdown, .stText, .stCaption {
          line-height: 1.75;
        }

        [data-testid="stHeader"] {
          background: rgba(244, 240, 232, 0.88);
        }

        [data-testid="stSidebar"] {
          background: #efe7db;
          border-right: 1px solid var(--line);
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
          color: var(--ink);
        }

        .hero-shell {
          background: linear-gradient(135deg, #fffaf2 0%, #fffdf8 58%, #f4eee4 100%);
          border: 1px solid var(--line);
          border-radius: 28px;
          padding: 1.55rem 1.75rem;
          box-shadow: 0 20px 46px rgba(31, 42, 55, 0.06);
          margin-bottom: 1.1rem;
        }

        .hero-title {
          font-family: Georgia, "Palatino Linotype", "Noto Serif SC", serif;
          font-size: clamp(2rem, 4vw, 3rem);
          line-height: 1.12;
          margin: 0 0 0.7rem 0;
          color: var(--ink);
        }

        .hero-subtitle {
          max-width: 860px;
          margin: 0 0 1rem 0;
          color: var(--muted);
          font-size: 1rem;
          line-height: 1.8;
        }

        .chip-row {
          display: flex;
          flex-wrap: wrap;
          gap: 0.45rem;
        }

        .chip {
          display: inline-flex;
          align-items: center;
          border: 1px solid var(--line);
          border-radius: 999px;
          padding: 0.22rem 0.62rem;
          background: var(--accent-soft);
          color: var(--accent);
          font-size: 0.8rem;
          font-weight: 700;
        }

        .concept-grid {
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 0.85rem;
          margin: 0.6rem 0 1rem 0;
        }

        .concept-card,
        .teaching-panel,
        .sentence-preview {
          background: var(--panel);
          border: 1px solid var(--line);
          border-radius: 18px;
          box-shadow: 0 12px 28px rgba(31, 42, 55, 0.045);
        }

        .concept-card {
          padding: 1rem 1.05rem;
        }

        .kicker {
          display: inline-block;
          color: var(--accent);
          background: var(--accent-soft);
          border: 1px solid var(--line);
          border-radius: 999px;
          padding: 0.12rem 0.5rem;
          font-size: 0.76rem;
          font-weight: 700;
          margin-bottom: 0.42rem;
        }

        .concept-title {
          font-family: Georgia, "Palatino Linotype", "Noto Serif SC", serif;
          color: var(--ink);
          font-size: 1.06rem;
          font-weight: 700;
          margin-bottom: 0.25rem;
        }

        .concept-body {
          color: var(--muted);
          font-size: 0.93rem;
          line-height: 1.7;
        }

        .step-heading {
          display: flex;
          gap: 0.75rem;
          align-items: flex-start;
          margin: 1.1rem 0 0.65rem 0;
        }

        .step-badge {
          flex: 0 0 auto;
          background: var(--accent);
          color: #fffdf8;
          border-radius: 999px;
          padding: 0.18rem 0.62rem;
          font-size: 0.78rem;
          font-weight: 700;
        }

        .step-title {
          font-family: Georgia, "Palatino Linotype", "Noto Serif SC", serif;
          color: var(--ink);
          font-size: 1.24rem;
          font-weight: 700;
          line-height: 1.25;
        }

        .step-subtitle {
          color: var(--muted);
          font-size: 0.92rem;
          line-height: 1.65;
          margin-top: 0.12rem;
        }

        .teaching-panel {
          padding: 0.95rem 1.05rem;
          margin: 0.35rem 0 0.85rem 0;
        }

        .teaching-panel strong {
          color: var(--ink);
        }

        .sentence-preview {
          padding: 0.9rem 1rem;
          margin: 0.3rem 0 0.9rem 0;
        }

        .sentence-label {
          color: var(--accent);
          font-size: 0.78rem;
          font-weight: 700;
          margin-bottom: 0.2rem;
        }

        .highlight-term {
          background: var(--gold-soft);
          border: 1px solid #e3cf9b;
          border-radius: 8px;
          padding: 0.05rem 0.28rem;
        }

        .stButton > button {
          border-radius: 999px;
          border: 1px solid var(--line);
          background: #fffaf2;
          color: var(--ink);
          box-shadow: 0 6px 16px rgba(31, 42, 55, 0.04);
        }

        .stButton > button[kind="primary"],
        .stButton > button[data-testid="baseButton-primary"] {
          background: var(--accent);
          color: #fffdf8;
          border-color: var(--accent);
        }

        div[data-testid="stAlert"] {
          background: var(--panel);
          border: 1px solid var(--line);
          border-radius: 16px;
          color: var(--ink);
        }

        div[data-testid="stTextArea"] textarea,
        div[data-testid="stTextInput"] input {
          background: var(--panel);
          border: 1px solid var(--line);
          border-radius: 14px;
          color: var(--ink);
        }

        div[data-testid="stMetric"] {
          background: var(--panel);
          border: 1px solid var(--line);
          border-radius: 18px;
          padding: 0.75rem 0.9rem;
          box-shadow: 0 10px 24px rgba(31, 42, 55, 0.04);
        }

        .stTabs [data-baseweb="tab-list"] {
          gap: 0.35rem;
          border-bottom: 1px solid var(--line);
        }

        .stTabs [data-baseweb="tab"] {
          background: #fffaf2;
          border: 1px solid var(--line);
          border-bottom: none;
          border-radius: 14px 14px 0 0;
          color: var(--muted);
          padding: 0.45rem 0.75rem;
        }

        .stTabs [aria-selected="true"] {
          background: var(--panel);
          color: var(--accent);
          font-weight: 700;
        }

        @media (max-width: 860px) {
          .concept-grid {
            grid-template-columns: 1fr;
          }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_session_state():
    defaults = {
        "source_text": "",
        "nmt_translation": "",
        "rule_translation": "",
        "bleu_score": None,
    }

    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value


def render_sidebar():
    st.sidebar.title("实验目标")
    st.sidebar.write("理解机器翻译系统的基本机制，并观察不同翻译方法与自动评价指标的差异。")

    st.sidebar.divider()
    st.sidebar.subheader("实验流程")
    st.sidebar.markdown(
        """
        - **Step 1**：在模块 1 输入英文并生成 NMT 译文
        - **Step 2**：在模块 2 对比规则直译和 NMT 译文
        - **Step 3**：在模块 3 输入参考译文并计算 BLEU
        """
    )

    st.sidebar.divider()
    st.sidebar.subheader("课件知识点")
    st.sidebar.markdown(
        """
        - 基于规则的机器翻译
        - 神经机器翻译
        - 注意力机制
        - BLEU 自动评测
        """
    )

    st.sidebar.divider()
    st.sidebar.subheader("模块说明")
    st.sidebar.markdown(
        """
        - **模块 1：NMT Engine**  
          观察神经机器翻译模型如何生成译文。
        - **模块 2：Rule-based vs NMT**  
          对比规则直译和神经网络意译的差异。
        - **模块 3：BLEU Evaluation**  
          使用 BLEU 分数评估机器译文质量。
        """
    )

    st.sidebar.divider()
    st.sidebar.subheader("当前实验状态")
    has_source = bool(st.session_state["source_text"].strip())
    has_nmt_translation = bool(st.session_state["nmt_translation"].strip())
    has_rule_translation = bool(st.session_state["rule_translation"].strip())
    bleu_score = st.session_state["bleu_score"]
    has_bleu_score = bleu_score is not None

    st.sidebar.write("是否已有 Source:", "已完成" if has_source else "未完成")
    st.sidebar.write("是否已有 NMT Translation:", "已完成" if has_nmt_translation else "未完成")
    st.sidebar.write("是否已有 Rule Translation:", "已完成" if has_rule_translation else "未完成")
    st.sidebar.write("是否已有 BLEU Score:", "已完成" if has_bleu_score else "未完成")

    with st.sidebar.expander("核心变量预览"):
        st.write("source_text:", st.session_state["source_text"])
        st.write("nmt_translation:", st.session_state["nmt_translation"])
        st.write("rule_translation:", st.session_state["rule_translation"])
        st.write("bleu_score:", None if bleu_score is None else round(bleu_score, 4))


def main():
    st.set_page_config(
        page_title="Week 9 随堂 Vibe 实验",
        layout="wide",
    )

    initialize_session_state()
    inject_academic_style()
    render_sidebar()

    st.markdown(
        """
        <section class="hero-shell">
          <div class="hero-title">Week 9 随堂 Vibe 实验：机器翻译机制与质量评测系统</div>
          <p class="hero-subtitle">
            本实验用于比较规则机器翻译和神经机器翻译，并使用 BLEU 自动评估翻译质量。
            页面按照“概念引导 -> 操作输入 -> 结果总览 -> 细节展开”的路径组织，适合课堂讲解与实验报告截图。
          </p>
          <div class="chip-row">
            <span class="chip">Rule-based MT</span>
            <span class="chip">Neural MT</span>
            <span class="chip">Context Representation</span>
            <span class="chip">BLEU Evaluation</span>
          </div>
        </section>
        <div class="concept-grid">
          <div class="concept-card">
            <div class="kicker">Concept 01</div>
            <div class="concept-title">规则翻译的可解释性</div>
            <div class="concept-body">逐词词典和短语规则容易观察，但覆盖范围有限，遇到习语和多义词时很容易失效。</div>
          </div>
          <div class="concept-card">
            <div class="kicker">Concept 02</div>
            <div class="concept-title">NMT 的上下文表示</div>
            <div class="concept-body">神经机器翻译通过端到端模型生成译文，更依赖数据、上下文和序列表示。</div>
          </div>
          <div class="concept-card">
            <div class="kicker">Concept 03</div>
            <div class="concept-title">BLEU 的自动评估</div>
            <div class="concept-body">BLEU 通过 n-gram 重合度衡量候选译文与参考译文的相似性，但不能真正理解语义。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nmt_tab, rule_vs_nmt_tab, bleu_tab = st.tabs(
        [
            "模块 1：NMT Engine",
            "模块 2：Rule-based vs NMT",
            "模块 3：BLEU Evaluation",
        ]
    )

    with nmt_tab:
        render_nmt_engine_tab()

    with rule_vs_nmt_tab:
        render_rule_vs_nmt_tab()

    with bleu_tab:
        render_bleu_evaluation_tab()


if __name__ == "__main__":
    main()
