import time
from html import escape
from pathlib import Path

import streamlit as st

try:
    import torch
except ImportError:
    torch = None

try:
    from transformers import pipeline
except ImportError:
    pipeline = None


MODEL_NAME = "Helsinki-NLP/opus-mt-en-zh"
LOCAL_MODEL_PATH = Path(__file__).resolve().parent / "local_models" / "opus-mt-en-zh-safetensors"
DEFAULT_SOURCE_TEXT = "It rains cats and dogs."

EXAMPLE_SENTENCES = [
    "It rains cats and dogs.",
    "The pen is in the box.",
    "The box is in the pen.",
    "Although the model is small, it can still capture some contextual information.",
]

MOCK_TRANSLATIONS = {
    "It rains cats and dogs.": "下着倾盆大雨。",
    "The pen is in the box.": "笔在盒子里。",
    "The box is in the pen.": "盒子在围栏里。",
}


def mock_translate(source_text: str) -> str:
    normalized_text = source_text.strip()
    return MOCK_TRANSLATIONS.get(
        normalized_text,
        "这是一个神经机器翻译模块的占位译文。",
    )


def get_device_settings() -> tuple[str, int]:
    if torch is not None and torch.cuda.is_available():
        return "CUDA GPU", 0
    return "CPU", -1


@st.cache_resource(show_spinner=False)
def load_nmt_pipeline(device: int, model_source: str):
    if pipeline is None:
        raise RuntimeError("未安装 transformers，无法加载 Hugging Face 翻译模型。")
    if torch is None:
        raise RuntimeError("未安装 torch，无法运行当前 Hugging Face 翻译模型。")

    return pipeline(
        task="translation",
        model=model_source,
        tokenizer=model_source,
        device=device,
    )


def translate_with_hugging_face(source_text: str, device: int) -> str:
    model_source = str(LOCAL_MODEL_PATH) if LOCAL_MODEL_PATH.exists() else MODEL_NAME
    translator = load_nmt_pipeline(device, model_source)
    result = translator(source_text, max_length=256)

    if not result:
        raise RuntimeError("模型没有返回翻译结果。")

    first_result = result[0]
    return first_result.get("translation_text") or first_result.get("generated_text", "")


def set_example_sentence(sentence: str):
    st.session_state["module_1_source_input"] = sentence


def save_translation(source_text: str, translation: str, mode: str, elapsed_seconds: float):
    previous_source = st.session_state.get("source_text", "")
    previous_translation = st.session_state.get("nmt_translation", "")

    st.session_state["source_text"] = source_text
    st.session_state["nmt_translation"] = translation
    st.session_state["nmt_mode"] = mode
    st.session_state["nmt_inference_time"] = elapsed_seconds

    if source_text != previous_source or translation != previous_translation:
        st.session_state["rule_translation"] = ""
        st.session_state["rule_translation_source"] = ""
        st.session_state["bleu_score"] = None
        st.session_state["bleu_reference_text"] = ""
        st.session_state["bleu_candidate_text"] = ""


def render_theory_intro():
    st.markdown(
        """
        - 神经机器翻译通常采用端到端建模；
        - 给定源语言句子，模型直接生成目标语言句子；
        - 相比基于规则的方法，NMT 更依赖数据和上下文表示。
        """
    )


def render_example_buttons():
    st.caption("示例句子")
    example_columns = st.columns(2)
    for index, sentence in enumerate(EXAMPLE_SENTENCES):
        with example_columns[index % 2]:
            st.button(
                sentence,
                key=f"module_1_example_{index}",
                on_click=set_example_sentence,
                args=(sentence,),
                use_container_width=True,
            )


def render_nmt_engine_tab():
    st.header("模块 1：神经机器翻译引擎 NMT Engine")
    st.markdown(
        """
        <div class="teaching-panel">
          <span class="kicker">Reading Guide</span>
          <strong>先看输入句子中的语言现象，再看模型译文是否保持了原句含义。</strong>
          <br />
          本页默认使用真实 NMT 模型；如果模型环境异常，可切换到 Mock 模式完成课堂闭环。
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_theory_intro()

    st.markdown(
        """
        <div class="step-heading">
          <span class="step-badge">Step 1</span>
          <div>
            <div class="step-title">准备输入与模型设置</div>
            <div class="step-subtitle">先确认设备与模型来源，再输入英文句子。真实模型首次加载会稍慢。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    device_label, pipeline_device = get_device_settings()
    st.write("**设备信息**", device_label)
    if LOCAL_MODEL_PATH.exists():
        st.caption(f"真实模型来源：本地缓存 `{LOCAL_MODEL_PATH}`")
    else:
        st.caption(f"真实模型来源：Hugging Face `{MODEL_NAME}`")

    if torch is None:
        st.warning("未检测到 torch。Mock 模式仍可使用，真实模型模式需要安装 torch。")
    if pipeline is None:
        st.warning("未检测到 transformers。Mock 模式仍可使用，真实模型模式需要安装 transformers。")

    translation_mode = st.radio(
        "翻译模式",
        ["Mock 快速演示模式", "Hugging Face 真实模型模式"],
        index=1,
        horizontal=True,
        key="module_1_translation_mode",
    )

    if "module_1_source_input" not in st.session_state:
        st.session_state["module_1_source_input"] = (
            st.session_state.get("source_text") or DEFAULT_SOURCE_TEXT
        )

    st.subheader("输入英文句子")
    source_text = st.text_area(
        "Source",
        key="module_1_source_input",
        height=120,
    )

    render_example_buttons()

    st.markdown(
        f"""
        <div class="sentence-preview">
          <div class="sentence-label">当前输入句子</div>
          <div>{escape(source_text) if source_text else "尚未输入英文句子。"}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("开始翻译 MVP", type="primary"):
        if not source_text.strip():
            st.warning("请输入英文句子后再开始翻译。")
        elif translation_mode == "Mock 快速演示模式":
            with st.spinner("正在模拟神经机器翻译生成过程..."):
                start_time = time.perf_counter()
                time.sleep(0.5)
                translation = mock_translate(source_text)
                elapsed_seconds = time.perf_counter() - start_time

            save_translation(
                source_text.strip(),
                translation,
                "Mock 快速演示模式",
                elapsed_seconds,
            )
        else:
            with st.spinner("模型正在加载或生成译文……"):
                try:
                    start_time = time.perf_counter()
                    translation = translate_with_hugging_face(
                        source_text.strip(),
                        pipeline_device,
                    )
                    elapsed_seconds = time.perf_counter() - start_time
                except Exception as error:
                    st.error(f"模型加载或翻译失败：{error}")
                    st.info("可以切换回 Mock 快速演示模式继续课堂演示。")
                else:
                    save_translation(
                        source_text.strip(),
                        translation,
                        "Hugging Face 真实模型模式",
                        elapsed_seconds,
                    )

    st.markdown(
        """
        <div class="step-heading">
          <span class="step-badge">Step 2</span>
          <div>
            <div class="step-title">先看译文总览</div>
            <div class="step-subtitle">重点观察译文是否保留原句含义，以及是否能处理习语、多义词和长距离上下文。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("翻译结果")
    st.write("**Source**")
    st.write(st.session_state.get("source_text", ""))

    st.write("**NMT Translation**")
    st.write(st.session_state.get("nmt_translation", ""))

    st.write("**当前模式**")
    active_mode = st.session_state.get("nmt_mode", translation_mode)
    st.info(active_mode)

    inference_time = st.session_state.get("nmt_inference_time")
    if inference_time is not None:
        st.write(f"**推理耗时** {inference_time:.2f} 秒")

    with st.expander("观察任务"):
        st.markdown(
            """
            请观察以下现象：

            - 习语是否能被直译，例如 `It rains cats and dogs.`
            - 一词多义是否依赖上下文，例如 `pen` 可以表示“笔”或“围栏”。
            - 复杂长句中，模型是否需要理解更长范围的上下文信息。
            """
        )

    with st.expander("NMT 机制说明"):
        st.markdown(
            """
            - **Seq2Seq**：把源语言句子作为输入序列，再生成目标语言句子作为输出序列。
            - **编码器**：读取源语言句子，并把词序列转换为上下文表示。
            - **解码器**：根据编码器表示逐步生成目标语言译文。
            - **注意力机制或 Transformer**：帮助模型在生成每个目标词时关注源句中更相关的位置。
            - **上下文建模**：NMT 不只是逐词查词典，而是利用句子整体表示，因此更擅长处理语序、习语和一词多义。
            """
        )
