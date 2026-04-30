import string
from html import escape

import streamlit as st


DEFAULT_SOURCE_TEXT = "The box is in the pen."

CASE_SENTENCES = [
    "The pen is in the box.",
    "The box is in the pen.",
    "It rains cats and dogs.",
    "Machine translation is difficult because language has context.",
]

RULE_DICTIONARY = {
    "i": "我",
    "you": "你",
    "it": "它",
    "the": "这个",
    "a": "一个",
    "an": "一个",
    "pen": "笔",
    "box": "盒子",
    "in": "在……里面",
    "is": "是",
    "rains": "下雨",
    "cats": "猫",
    "dogs": "狗",
    "machine": "机器",
    "translation": "翻译",
    "neural": "神经",
    "network": "网络",
    "model": "模型",
    "language": "语言",
    "source": "源",
    "target": "目标",
    "word": "单词",
    "sentence": "句子",
    "context": "上下文",
}

PHRASE_RULES = {
    ("rains", "cats", "and", "dogs"): "下倾盆大雨",
    ("machine", "translation"): "机器翻译",
    ("natural", "language", "processing"): "自然语言处理",
    ("neural", "network"): "神经网络",
    ("deep", "learning"): "深度学习",
    ("source", "language"): "源语言",
    ("target", "language"): "目标语言",
}


def tokenize_text(text: str) -> list[str]:
    punctuation_table = str.maketrans(
        {punctuation: " " for punctuation in string.punctuation}
    )
    cleaned_text = text.lower().translate(punctuation_table)
    return cleaned_text.split()


def rule_based_translate(text: str) -> str:
    tokens = tokenize_text(text)
    translated_tokens = [RULE_DICTIONARY.get(token, token) for token in tokens]
    return " ".join(translated_tokens)


def phrase_enhanced_translate(text: str) -> str:
    tokens = tokenize_text(text)
    translated_tokens = []
    index = 0
    max_phrase_length = max(len(phrase) for phrase in PHRASE_RULES)

    while index < len(tokens):
        matched_translation = None
        matched_length = 0

        for phrase_length in range(max_phrase_length, 1, -1):
            candidate = tuple(tokens[index:index + phrase_length])
            if candidate in PHRASE_RULES:
                matched_translation = PHRASE_RULES[candidate]
                matched_length = phrase_length
                break

        if matched_translation:
            translated_tokens.append(matched_translation)
            index += matched_length
        else:
            token = tokens[index]
            translated_tokens.append(RULE_DICTIONARY.get(token, token))
            index += 1

    return " ".join(translated_tokens)


def find_matched_phrases(text: str) -> list[str]:
    tokens = tokenize_text(text)
    matched_phrases = []

    for phrase_tokens in PHRASE_RULES:
        phrase_length = len(phrase_tokens)
        for index in range(len(tokens) - phrase_length + 1):
            if tuple(tokens[index:index + phrase_length]) == phrase_tokens:
                matched_phrases.append(" ".join(phrase_tokens))

    return matched_phrases


def build_token_report(text: str) -> list[dict[str, str]]:
    report = []
    for token in tokenize_text(text):
        is_hit = token in RULE_DICTIONARY
        report.append(
            {
                "token": token,
                "是否命中词典": "是" if is_hit else "否",
                "替换结果": RULE_DICTIONARY.get(token, token),
            }
        )
    return report


def find_oov_tokens(text: str) -> list[str]:
    return [token for token in tokenize_text(text) if token not in RULE_DICTIONARY]


def set_case_sentence(sentence: str):
    st.session_state["module_2_source_input"] = sentence


def sync_source_input_from_session_state():
    shared_source_text = st.session_state.get("source_text") or DEFAULT_SOURCE_TEXT
    last_synced_text = st.session_state.get("module_2_last_synced_source_text")

    if "module_2_source_input" not in st.session_state:
        st.session_state["module_2_source_input"] = shared_source_text
        st.session_state["module_2_last_synced_source_text"] = shared_source_text
    elif shared_source_text != last_synced_text:
        st.session_state["module_2_source_input"] = shared_source_text
        st.session_state["module_2_last_synced_source_text"] = shared_source_text


def build_error_cards(text: str, phrase_translation: str) -> list[tuple[str, str, str]]:
    tokens = tokenize_text(text)
    token_sequence = " ".join(tokens)
    oov_tokens = sorted(set(find_oov_tokens(text)))
    matched_phrases = find_matched_phrases(text)
    cards = []

    if "cats and dogs" in token_sequence:
        cards.append(
            (
                "习语问题",
                "触发",
                "`cats and dogs` 如果逐词翻译成“猫和狗”，会丢失“倾盆大雨”的习语意义。",
            )
        )
    else:
        cards.append(("习语问题", "未触发", "当前句子没有命中预设习语案例。"))

    if "pen" in tokens:
        cards.append(
            (
                "一词多义问题",
                "触发",
                "`pen` 可能表示“笔”，也可能表示“围栏”，需要上下文判断。",
            )
        )
    else:
        cards.append(("一词多义问题", "未触发", "当前句子没有命中预设多义词案例。"))

    if len(tokens) >= 5:
        cards.append(
            (
                "语序问题",
                "可能触发",
                "逐词替换通常保留英文语序，中文表达可能不自然。",
            )
        )
    else:
        cards.append(("语序问题", "较弱", "短句中语序问题不明显，但规则系统仍没有真正重排句子。"))

    if oov_tokens:
        cards.append(("未登录词 OOV", "触发", f"词典未覆盖：{', '.join(oov_tokens)}。"))
    else:
        cards.append(("未登录词 OOV", "未触发", "当前 token 都命中了逐词词典。"))

    if "pen" in tokens or len(tokens) >= 6 or "cats and dogs" in token_sequence:
        cards.append(
            (
                "缺乏上下文建模",
                "触发",
                "规则系统没有学习句子整体表示，只能按人工词典和短语表处理。",
            )
        )
    else:
        cards.append(("缺乏上下文建模", "存在风险", "即使当前句子简单，规则系统仍不能真正理解上下文。"))

    if matched_phrases:
        cards.append(
            (
                "规则覆盖不足",
                "部分缓解",
                f"短语规则命中：{', '.join(matched_phrases)}；但未写入规则的表达仍无法处理。",
            )
        )
    elif phrase_translation == rule_based_translate(text):
        cards.append(
            (
                "规则覆盖不足",
                "触发",
                "没有命中任何短语规则，增强规则没有带来变化。",
            )
        )
    else:
        cards.append(("规则覆盖不足", "存在风险", "规则只覆盖少量课堂案例，无法泛化到开放文本。"))

    return cards


def render_case_buttons():
    st.caption("课件案例")
    case_columns = st.columns(2)
    for index, sentence in enumerate(CASE_SENTENCES):
        with case_columns[index % 2]:
            st.button(
                sentence,
                key=f"module_2_case_{index}",
                on_click=set_case_sentence,
                args=(sentence,),
                use_container_width=True,
            )


def render_error_analysis(text: str, phrase_translation: str):
    st.subheader("错误分析卡片")

    cards = build_error_cards(text, phrase_translation)
    card_columns = st.columns(2)
    for index, (title, status, detail) in enumerate(cards):
        with card_columns[index % 2]:
            with st.container(border=True):
                st.markdown(f"**{title}**")
                st.caption(status)
                st.write(detail)


def render_rule_vs_nmt_tab():
    st.header("模块 2：基于规则的直译 vs 神经网络意译")
    st.markdown(
        """
        <div class="teaching-panel">
          <span class="kicker">Reading Guide</span>
          <strong>先比较三列译文，再回到错误分析卡片解释差异。</strong>
          <br />
          本页的重点不是让规则系统翻译得最好，而是观察规则覆盖、上下文和语序对翻译质量的影响。
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        - 基于规则的机器翻译依赖人工词典和规则；
        - 最简单的直接机器翻译可以看作词对词替换；
        - 这种方式缺乏上下文建模，因此容易在一词多义、习语、语序变化中失败。
        """
    )

    sync_source_input_from_session_state()

    st.markdown(
        """
        <div class="step-heading">
          <span class="step-badge">Step 1</span>
          <div>
            <div class="step-title">选择规则系统的复杂度</div>
            <div class="step-subtitle">从纯逐词直译开始，再打开少量短语规则，观察规则增强是否真的解决了语言现象。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    translation_mode = st.radio(
        "规则翻译模式",
        ["纯逐词直译", "启用少量短语规则"],
        horizontal=True,
        key="module_2_rule_mode",
    )

    source_text = st.text_area(
        "待直译英文句子",
        key="module_2_source_input",
        height=120,
    )

    render_case_buttons()

    st.markdown(
        f"""
        <div class="sentence-preview">
          <div class="sentence-label">当前待比较句子</div>
          <div>{escape(source_text) if source_text else "尚未输入英文句子。"}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pure_translation = rule_based_translate(source_text)
    phrase_translation = phrase_enhanced_translate(source_text)
    selected_translation = (
        phrase_translation if translation_mode == "启用少量短语规则" else pure_translation
    )

    if st.button("生成并保存规则翻译", type="primary"):
        if not source_text.strip():
            st.warning("请输入英文句子后再生成规则翻译。")
        else:
            source_text = source_text.strip()
            st.session_state["source_text"] = source_text
            st.session_state["module_2_last_synced_source_text"] = source_text
            st.session_state["rule_translation"] = selected_translation
            st.session_state["rule_translation_source"] = source_text
            st.session_state["rule_translation_mode"] = translation_mode
            st.success(f"已保存：{translation_mode}")

    st.markdown(
        """
        <div class="step-heading">
          <span class="step-badge">Step 2</span>
          <div>
            <div class="step-title">先看三列结果总览</div>
            <div class="step-subtitle">左侧看词典替换，中间看短语规则是否补救，右侧看 NMT 是否生成更自然的表达。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pure_column, phrase_column, nmt_column = st.columns(3)

    with pure_column:
        st.subheader("纯规则逐词直译")
        if source_text.strip():
            st.write(pure_translation)
        else:
            st.info("请输入英文句子。")

    with phrase_column:
        st.subheader("短语规则增强翻译")
        if source_text.strip():
            st.write(phrase_translation)
        else:
            st.info("请输入英文句子。")

    with nmt_column:
        st.subheader("NMT 译文")
        nmt_translation = st.session_state.get("nmt_translation", "")
        if nmt_translation:
            st.write(nmt_translation)
        else:
            st.info("尚未生成 NMT 译文，请先完成模块 1。")

    saved_rule_translation = st.session_state.get("rule_translation", "")
    saved_rule_source = st.session_state.get("rule_translation_source", "")
    if saved_rule_translation and saved_rule_source == source_text.strip():
        st.info(
            f"当前保存到 session_state['rule_translation'] 的结果：{saved_rule_translation}"
        )
    elif source_text.strip():
        st.info("当前输入尚未保存规则翻译结果，请点击“生成并保存规则翻译”。")

    st.markdown(
        """
        <div class="step-heading">
          <span class="step-badge">Step 3</span>
          <div>
            <div class="step-title">再看细节与失效原因</div>
            <div class="step-subtitle">错误卡片和 token 表帮助解释规则翻译为什么可解释但难以泛化。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_error_analysis(source_text, phrase_translation)

    st.subheader("Token 命中情况")
    token_report = build_token_report(source_text)
    if token_report:
        st.dataframe(token_report, use_container_width=True, hide_index=True)
    else:
        st.info("请输入英文句子以查看 token 命中情况。")

    st.subheader("实验观察问题")
    st.markdown(
        """
        - 为什么逐词直译无法处理习语？
        - 为什么 `pen` 在不同上下文中可能翻译不同？
        - 为什么规则越多系统越难维护？
        - NMT 的优势是否意味着它一定正确？
        """
    )
