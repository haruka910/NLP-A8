from collections import Counter
from html import escape

import streamlit as st
from nltk.translate.bleu_score import SmoothingFunction, sentence_bleu

try:
    import jieba
except ImportError:
    jieba = None


DEFAULT_SOURCE_TEXT = "It rains cats and dogs."
DEFAULT_REFERENCE_TEXT = "下着倾盆大雨。"
DEFAULT_CANDIDATE_TEXT = "天上下着猫和狗。"

BLEU_WEIGHT_OPTIONS = {
    "BLEU-1": (1, 0, 0, 0),
    "BLEU-2": (0.5, 0.5, 0, 0),
    "BLEU-3": (1 / 3, 1 / 3, 1 / 3, 0),
    "BLEU-4": (0.25, 0.25, 0.25, 0.25),
}

EXPERIMENT_CASES = {
    "案例 1：词汇相同但语序错误": {
        "source": "The cat is on the mat.",
        "reference": "猫在垫子上。",
        "candidate": "垫子上在猫。",
    },
    "案例 2：语义接近但同义词替换": {
        "source": "It rains cats and dogs.",
        "reference": "下着倾盆大雨。",
        "candidate": "外面下着大暴雨。",
    },
}


def char_tokenize(text: str) -> list[str]:
    return [char for char in text.strip() if not char.isspace()]


def jieba_tokenize(text: str) -> list[str]:
    if jieba is None:
        return char_tokenize(text)
    return [token for token in jieba.lcut(text.strip()) if token.strip()]


def tokenize_zh(text: str, tokenization_mode: str) -> list[str]:
    if tokenization_mode == "jieba 分词" and jieba is not None:
        return jieba_tokenize(text)
    return char_tokenize(text)


def calculate_bleu(
    reference_text: str,
    candidate_text: str,
    weights: tuple[float, float, float, float],
    tokenization_mode: str,
) -> float:
    reference_tokens = tokenize_zh(reference_text, tokenization_mode)
    candidate_tokens = tokenize_zh(candidate_text, tokenization_mode)
    smoothing = SmoothingFunction().method1
    return sentence_bleu(
        [reference_tokens],
        candidate_tokens,
        weights=weights,
        smoothing_function=smoothing,
    )


def build_ngrams(tokens: list[str], n: int) -> list[tuple[str, ...]]:
    if len(tokens) < n:
        return []
    return [tuple(tokens[index:index + n]) for index in range(len(tokens) - n + 1)]


def count_ngram_matches(reference_tokens: list[str], candidate_tokens: list[str], n: int) -> tuple[int, int, float]:
    reference_counter = Counter(build_ngrams(reference_tokens, n))
    candidate_ngrams = build_ngrams(candidate_tokens, n)
    candidate_total = len(candidate_ngrams)
    matched_count = 0

    for ngram in candidate_ngrams:
        if reference_counter[ngram] > 0:
            matched_count += 1
            reference_counter[ngram] -= 1

    match_rate = matched_count / candidate_total if candidate_total else 0.0
    return candidate_total, matched_count, match_rate


def build_ngram_report(reference_tokens: list[str], candidate_tokens: list[str]) -> list[dict[str, object]]:
    report = []
    for n in range(1, 5):
        candidate_total, matched_count, match_rate = count_ngram_matches(
            reference_tokens,
            candidate_tokens,
            n,
        )
        report.append(
            {
                "n-gram": f"{n}-gram",
                "Candidate 中 n-gram 总数": candidate_total,
                "与 Reference 匹配的数量": matched_count,
                "简单匹配率": f"{match_rate:.2%}",
            }
        )
    return report


def explain_bleu_score(score: float) -> str:
    if score < 0.20:
        return "匹配度较低"
    if score < 0.40:
        return "有部分词汇匹配，但质量可能一般"
    if score < 0.70:
        return "匹配度较好"
    return "与参考译文非常接近"


def set_experiment_case(case_name: str):
    case = EXPERIMENT_CASES[case_name]
    st.session_state["module_3_source_input"] = case["source"]
    st.session_state["module_3_reference_input"] = case["reference"]
    st.session_state["module_3_candidate_input"] = case["candidate"]
    st.session_state["bleu_score"] = None
    st.session_state["bleu_reference_text"] = ""
    st.session_state["bleu_candidate_text"] = ""


def initialize_bleu_inputs():
    shared_source_text = st.session_state.get("source_text") or DEFAULT_SOURCE_TEXT
    shared_candidate_text = st.session_state.get("nmt_translation") or DEFAULT_CANDIDATE_TEXT

    if "module_3_source_input" not in st.session_state:
        st.session_state["module_3_source_input"] = shared_source_text
        st.session_state["module_3_last_synced_source_text"] = shared_source_text
    elif shared_source_text != st.session_state.get("module_3_last_synced_source_text"):
        st.session_state["module_3_source_input"] = shared_source_text
        st.session_state["module_3_last_synced_source_text"] = shared_source_text

    if "module_3_reference_input" not in st.session_state:
        st.session_state["module_3_reference_input"] = DEFAULT_REFERENCE_TEXT

    if "module_3_candidate_input" not in st.session_state:
        st.session_state["module_3_candidate_input"] = shared_candidate_text
        st.session_state["module_3_last_synced_candidate_text"] = shared_candidate_text
    elif shared_candidate_text != st.session_state.get("module_3_last_synced_candidate_text"):
        st.session_state["module_3_candidate_input"] = shared_candidate_text
        st.session_state["module_3_last_synced_candidate_text"] = shared_candidate_text


def render_experiment_buttons():
    st.caption("观察实验")
    case_columns = st.columns(2)
    for index, case_name in enumerate(EXPERIMENT_CASES):
        with case_columns[index % 2]:
            st.button(
                case_name,
                key=f"module_3_case_{index}",
                on_click=set_experiment_case,
                args=(case_name,),
                use_container_width=True,
            )


def render_bleu_evaluation_tab():
    st.header("模块 3：机器翻译质量自动评测 BLEU Score")
    st.markdown(
        """
        <div class="teaching-panel">
          <span class="kicker">Reading Guide</span>
          <strong>先看 BLEU 总分，再看 token 与 n-gram 表解释分数来源。</strong>
          <br />
          BLEU 是自动评测指标，不是真正的语义理解；请把它当作课堂观察工具，而不是唯一结论。
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        - Reference 是标准参考译文；
        - Candidate 是机器候选译文；
        - BLEU 通过 n-gram 匹配衡量候选译文与参考译文的相似程度；
        - BLEU 分数越高，表示候选译文越接近参考译文；
        - BLEU 不真正理解语义，因此存在局限。
        """
    )

    initialize_bleu_inputs()

    st.markdown(
        """
        <div class="step-heading">
          <span class="step-badge">Step 1</span>
          <div>
            <div class="step-title">设置评测口径</div>
            <div class="step-subtitle">BLEU 类型决定看几阶 n-gram，中文切分方式会影响 token 和匹配率。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    bleu_type = st.selectbox(
        "BLEU 类型",
        list(BLEU_WEIGHT_OPTIONS.keys()),
        index=3,
        key="module_3_bleu_type",
    )

    tokenization_options = ["字符级切分"]
    if jieba is not None:
        tokenization_options.append("jieba 分词")

    tokenization_mode = st.radio(
        "中文切分方式",
        tokenization_options,
        horizontal=True,
        key="module_3_tokenization_mode",
    )

    if jieba is None:
        st.caption("当前环境未检测到 jieba，因此只显示字符级切分。")

    source_text = st.text_area(
        "Source 英文原文",
        key="module_3_source_input",
        height=90,
    )
    reference_text = st.text_area(
        "Reference 中文参考译文",
        key="module_3_reference_input",
        height=90,
    )
    candidate_text = st.text_area(
        "Candidate 机器候选译文",
        key="module_3_candidate_input",
        height=90,
    )

    render_experiment_buttons()

    st.markdown(
        f"""
        <div class="sentence-preview">
          <div class="sentence-label">当前评测样本</div>
          <div><strong>Source</strong>：{escape(source_text) if source_text else "尚未输入英文原文。"}</div>
          <div><strong>Reference</strong>：{escape(reference_text) if reference_text else "尚未输入参考译文。"}</div>
          <div><strong>Candidate</strong>：{escape(candidate_text) if candidate_text else "尚未输入候选译文。"}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    reference_tokens = tokenize_zh(reference_text, tokenization_mode)
    candidate_tokens = tokenize_zh(candidate_text, tokenization_mode)

    if st.button("计算 BLEU 分数", type="primary"):
        if not reference_text.strip() or not candidate_text.strip():
            st.warning("Reference 或 Candidate 为空，请补充后再计算 BLEU 分数。")
        else:
            bleu_score = calculate_bleu(
                reference_text,
                candidate_text,
                BLEU_WEIGHT_OPTIONS[bleu_type],
                tokenization_mode,
            )
            st.session_state["source_text"] = source_text.strip()
            st.session_state["bleu_score"] = bleu_score
            st.session_state["bleu_reference_text"] = reference_text.strip()
            st.session_state["bleu_candidate_text"] = candidate_text.strip()
            st.session_state["bleu_type"] = bleu_type
            st.session_state["bleu_tokenization_mode"] = tokenization_mode

    st.markdown(
        """
        <div class="step-heading">
          <span class="step-badge">Step 2</span>
          <div>
            <div class="step-title">先看分数总览</div>
            <div class="step-subtitle">分数越高表示候选译文与参考译文 n-gram 越接近，但这不等于语义一定正确。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("BLEU 评测结果")
    bleu_score = st.session_state.get("bleu_score")
    score_matches_current_inputs = (
        st.session_state.get("bleu_reference_text") == reference_text.strip()
        and st.session_state.get("bleu_candidate_text") == candidate_text.strip()
        and st.session_state.get("bleu_type") == bleu_type
        and st.session_state.get("bleu_tokenization_mode") == tokenization_mode
    )
    if bleu_score is not None and not score_matches_current_inputs:
        st.session_state["bleu_score"] = None
        bleu_score = None

    if bleu_score is None:
        st.info("尚未计算 BLEU 分数。")
    else:
        st.metric(bleu_type, f"{bleu_score:.4f}", f"{bleu_score * 100:.2f}%")
        st.progress(min(max(bleu_score, 0.0), 1.0))
        st.write("百分制分数：", f"{bleu_score * 100:.2f}")
        st.write("解释：", explain_bleu_score(bleu_score))

    st.markdown(
        """
        <div class="step-heading">
          <span class="step-badge">Step 3</span>
          <div>
            <div class="step-title">再展开 token 与 n-gram 细节</div>
            <div class="step-subtitle">这部分解释 BLEU 为什么给出当前分数，适合用于课堂讨论和实验报告截图。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    token_column, candidate_column = st.columns(2)
    with token_column:
        st.subheader("Reference tokens")
        st.write(reference_tokens)

    with candidate_column:
        st.subheader("Candidate tokens")
        st.write(candidate_tokens)

    st.subheader("n-gram 匹配概览")
    ngram_report = build_ngram_report(reference_tokens, candidate_tokens)
    st.dataframe(ngram_report, use_container_width=True, hide_index=True)

    with st.expander("BLEU 局限性说明", expanded=True):
        st.markdown(
            """
            - BLEU 主要看 n-gram 重合；
            - 语义正确但表达不同，BLEU 可能偏低；
            - 词汇相同但语序较差，BLEU 可能仍有一定分数；
            - BLEU 不能完全替代人工评价。
            """
        )
