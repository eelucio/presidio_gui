import importlib.metadata
import importlib.util
import random
import re
from pathlib import Path

import streamlit as st
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig
from file_processing import FileProcessor
from ui_config import (
    COLOR_MAP,
    DEFAULT_ENTITY_SELECTION,
    LANGUAGE_LABELS,
    OPERATOR_LABELS,
    SYNTHETIC_REPLACEMENTS,
)

# Page setup
st.set_page_config(page_title="PII Anonymizer", layout="wide")
st.markdown(
    '<h1><abbr title="Personal Identifiable Information">PII</abbr> Anonymizer</h1>',
    unsafe_allow_html=True,
)

# --- SIDEBAR CONFIGURATION ---
st.sidebar.header("Settings")
layout_mode = st.sidebar.radio("Layout Style", ["Two Columns", "One After the Other"])
op_type = st.sidebar.selectbox(
    "De-identification Method",
    ["replace", "redact", "mask", "synthetic"],
    format_func=lambda mode: OPERATOR_LABELS[mode],
)
threshold = st.sidebar.slider(
    "Sensitivity Threshold",
    0.0,
    1.0,
    0.30,
    help=(
        "Lower values catch more possible PII but may create more false positives. "
        "Higher values are stricter and only keep detections the model is more confident about."
    ),
)

from_end = st.sidebar.checkbox("Mask from end", value=True) if op_type == "mask" else True

# --- ENGINES ---
SPACY_MODEL_PATTERN = re.compile(
    r"^(?P<lang_code>[a-z]{2}(?:_[a-z]{2})?)_core_[a-z]+_[a-z0-9]+$"
)
SPACY_MODEL_PRIORITY = {
    "trf": 4,
    "lg": 3,
    "md": 2,
    "sm": 1,
}
DEFAULT_LANGUAGE_FALLBACK = "en"


def get_model_priority(model_name):
    return SPACY_MODEL_PRIORITY.get(model_name.rsplit("_", 1)[-1], 0)


def get_distribution_version(distribution):
    version = distribution.version or ""
    version_parts = []

    for part in re.findall(r"\d+|[a-z]+", version.lower()):
        version_parts.append(int(part) if part.isdigit() else part)

    return tuple(version_parts)


def is_better_model_candidate(candidate, current):
    if current is None:
        return True

    candidate_rank = (
        get_model_priority(candidate["model_name"]),
        candidate["version"],
    )
    current_rank = (
        get_model_priority(current["model_name"]),
        current["version"],
    )
    return candidate_rank > current_rank


def get_installed_language_models():
    best_model_by_language = {}

    for distribution in importlib.metadata.distributions():
        package_name = distribution.metadata.get("Name", "")
        model_name = package_name.replace("-", "_").strip()
        match = SPACY_MODEL_PATTERN.match(model_name)

        if match is None or importlib.util.find_spec(model_name) is None:
            continue

        language_code = match.group("lang_code")
        candidate_model = {
            "lang_code": language_code,
            "model_name": model_name,
            "version": get_distribution_version(distribution),
        }

        if is_better_model_candidate(
            candidate_model,
            best_model_by_language.get(language_code),
        ):
            best_model_by_language[language_code] = candidate_model

    return sorted(
        (
            {
                "lang_code": model["lang_code"],
                "model_name": model["model_name"],
            }
            for model in best_model_by_language.values()
        ),
        key=lambda model: model["lang_code"],
    )


def get_supported_languages(analyzer):
    supported_languages = list(
        getattr(analyzer, "supported_languages", [DEFAULT_LANGUAGE_FALLBACK])
    )
    return supported_languages or [DEFAULT_LANGUAGE_FALLBACK]


def format_model_caption(installed_models):
    if not installed_models:
        return "Loaded spaCy models: Presidio default configuration"

    model_labels = [
        f"{LANGUAGE_LABELS.get(model['lang_code'], model['lang_code'])}: {model['model_name']}"
        for model in installed_models
    ]
    return f"Loaded spaCy models: {', '.join(model_labels)}"


@st.cache_resource
def load_engines():
    installed_models = get_installed_language_models()

    if not installed_models:
        return AnalyzerEngine(), AnonymizerEngine(), []

    nlp_configuration = {
        "nlp_engine_name": "spacy",
        "models": installed_models,
    }
    nlp_engine = NlpEngineProvider(nlp_configuration=nlp_configuration).create_engine()
    supported_languages = [model["lang_code"] for model in installed_models]

    analyzer = AnalyzerEngine(
        nlp_engine=nlp_engine,
        supported_languages=supported_languages,
    )
    return analyzer, AnonymizerEngine(), installed_models


analyzer, anonymizer, installed_models = load_engines()
supported_languages = get_supported_languages(analyzer)
st.sidebar.caption(format_model_caption(installed_models))
selected_language = st.sidebar.selectbox(
    "Language",
    supported_languages,
    index=supported_languages.index("en") if "en" in supported_languages else 0,
    format_func=lambda code: LANGUAGE_LABELS.get(code, code),
    help=(
        "English is the default. Additional languages appear here only if the current "
        "Presidio analyzer is configured with matching NLP models and recognizers."
    ),
)
supported_entities = sorted(analyzer.get_supported_entities(language=selected_language))
default_entities = [
    entity for entity in DEFAULT_ENTITY_SELECTION
    if entity in supported_entities
]
selected_entities = st.sidebar.multiselect(
    "Entity Types",
    supported_entities,
    default=default_entities or supported_entities,
)
TEXT_SAMPLE = "My name is John Doe, my e-mail is john@doe.com and my phone number is 212-555-0199"
README_PATH = Path(__file__).with_name("README.md")

def get_visual_style(entity_type, op_mode):
    color = COLOR_MAP.get(entity_type, COLOR_MAP["DEFAULT"])
    base_style = "padding:0px 4px; border-radius:3px; font-weight:bold; color:black; font-size:inherit;"

    if op_mode == "replace":
        return f'<span style="background-color:{color}; {base_style}">&lt;{entity_type}&gt;</span>'
    if op_mode == "synthetic":
        replacement_text = get_replacement_text(entity_type)
        return f'<span style="background-color:{color}; {base_style}">{replacement_text}</span>'
    if op_mode == "redact":
        return f'<span style="background-color:black; color:black; {base_style}">&nbsp;REDACTED&nbsp;</span>'
    return f'<span style="background-color:#eee; border:1px dashed #999; {base_style}">*******</span>'


def get_replacement_text(entity_type):
    options = SYNTHETIC_REPLACEMENTS.get(entity_type, SYNTHETIC_REPLACEMENTS["DEFAULT"])
    return random.choice(options)


def build_synthetic_outputs(text, results):
    visual_parts = []
    raw_parts = []
    cursor = 0

    for result in sorted(results, key=lambda item: item.start):
        if result.start < cursor:
            continue

        visual_parts.append(text[cursor:result.start])
        raw_parts.append(text[cursor:result.start])

        replacement_text = get_replacement_text(result.entity_type)
        visual_parts.append(
            f'<span style="background-color:{COLOR_MAP.get(result.entity_type, COLOR_MAP["DEFAULT"])}; '
            "padding:0px 4px; border-radius:3px; font-weight:bold; color:black; font-size:inherit;"
            f'">{replacement_text}</span>'
        )
        raw_parts.append(replacement_text)
        cursor = result.end

    visual_parts.append(text[cursor:])
    raw_parts.append(text[cursor:])
    return "".join(visual_parts), "".join(raw_parts)


def load_readme_text():
    if not README_PATH.exists():
        return "README.md not found."
    return README_PATH.read_text(encoding="utf-8")


def analyze_text(text, entities=None):
    return analyzer.analyze(
        text=text,
        language=selected_language,
        score_threshold=threshold,
        entities=entities or None,
    )


def build_raw_operators():
    if op_type == "replace":
        return None
    if op_type == "mask":
        return {
            "DEFAULT": OperatorConfig(
                "mask",
                {
                    "masking_char": "*",
                    "chars_to_mask": 12,
                    "from_end": from_end,
                },
            )
        }
    return {"DEFAULT": OperatorConfig("redact", {})}


def anonymize_text(text, entities=None):
    results = analyze_text(text, entities=entities)

    if op_type == "synthetic":
        visual_output, raw_output = build_synthetic_outputs(text, results)
        return results, visual_output, raw_output

    vis_ops = {
        ent: OperatorConfig("replace", {"new_value": get_visual_style(ent, op_type)})
        for ent in set(result.entity_type for result in results)
    }
    raw_res = anonymizer.anonymize(
        text=text,
        analyzer_results=results,
        operators=build_raw_operators(),
    )
    vis_res = anonymizer.anonymize(text=text, analyzer_results=results, operators=vis_ops)
    return results, vis_res.text, raw_res.text


file_processor = FileProcessor(
    analyze_text_fn=analyze_text,
    anonymize_text_fn=anonymize_text,
    replacement_text_fn=get_replacement_text,
)


text_tab, file_tab, help_tab = st.tabs(["Text Input", "File Upload", "README"])

with text_tab:
    results = []

    if layout_mode == "Two Columns":
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Original (Input)")
            user_input = st.text_area("in", TEXT_SAMPLE, height=400, label_visibility="collapsed")
        with col2:
            st.subheader("De-identified (Output)")
            results, visual_output, raw_output = anonymize_text(
                user_input,
                entities=selected_entities,
            )

            out_tab1, out_tab2 = st.tabs(["✨ Visual Preview", "📋 Raw Text (Copy)"])
            with out_tab1:
                st.markdown(
                    f'<div style="border:1px solid #ccc; padding:15px; border-radius:5px; background-color:white; min-height:335px; color:black; line-height:1.6;">{visual_output}</div>',
                    unsafe_allow_html=True,
                )
            with out_tab2:
                st.code(raw_output, language="text")
    else:
        st.subheader("Original (Input)")
        user_input = st.text_area("in", TEXT_SAMPLE, height=200, label_visibility="collapsed")

        st.subheader("De-identified (Output)")
        results, visual_output, raw_output = anonymize_text(
            user_input,
            entities=selected_entities,
        )

        out_tab1, out_tab2 = st.tabs(["✨ Visual Preview", "📋 Raw Text (Copy)"])
        with out_tab1:
            st.markdown(
                f'<div style="border:1px solid #ccc; padding:15px; border-radius:5px; background-color:white; color:black; line-height:1.6;">{visual_output}</div>',
                unsafe_allow_html=True,
            )
        with out_tab2:
            st.code(raw_output, language="text")

    with st.expander("Detection Meta-data"):
        st.write(results)

with file_tab:
    st.subheader("Upload a file")
    uploaded_file = st.file_uploader(
        "Supported types: txt, md, pdf",
        type=["txt", "md", "pdf"],
    )

    st.caption(
        "Text and Markdown files are anonymized as text. PDF files are redacted in-place to preserve the page layout."
    )

    if uploaded_file is not None:
        file_type = file_processor.detect_file_type(uploaded_file.name)
        file_bytes = uploaded_file.getvalue()

        if file_type == "text":
            original_text = file_processor.decode_text_bytes(file_bytes)
            st.text_area("Original File Content", original_text, height=200, disabled=True)

            if st.button("Redact File", key="process_text_file"):
                file_results, _, file_output = file_processor.process_text_bytes(
                    file_bytes,
                    entities=selected_entities,
                )
                st.code(file_output, language="text")
                st.download_button(
                    "Download Redacted File",
                    data=file_output.encode("utf-8"),
                    file_name=f"redacted_{uploaded_file.name}",
                    mime="text/plain",
                )
                with st.expander("Detection Meta-data"):
                    st.write(file_results)

        elif file_type == "pdf":
            st.info("PDF processing uses coordinate-based redaction overlays and returns a new redacted PDF.")

            if st.button("Redact PDF", key="process_pdf_file"):
                redacted_pdf = file_processor.process_pdf_bytes(
                    file_bytes,
                    mode=op_type,
                    entities=selected_entities,
                )
                st.download_button(
                    "Download Redacted PDF",
                    data=redacted_pdf,
                    file_name=f"redacted_{uploaded_file.name}",
                    mime="application/pdf",
                )
                st.success("PDF processing complete.")

        else:
            st.warning("Unsupported file type.")

with help_tab:
    st.subheader("Project README")
    st.markdown(load_readme_text())
