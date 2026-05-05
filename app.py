import streamlit as st
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# Page setup
st.set_page_config(page_title="PII Anonymizer", layout="wide")
st.title("PII Anonymizer")

# --- SIDEBAR CONFIGURATION ---
st.sidebar.header("Settings")
layout_mode = st.sidebar.radio("Layout Style", ["Two Columns", "One After the Other"])
op_type = st.sidebar.selectbox("De-identification Method", ["replace", "redact", "mask"])
threshold = st.sidebar.slider("Sensitivity Threshold", 0.0, 1.0, 0.30)

# --- ENGINES ---
@st.cache_resource
def load_engines():
    return AnalyzerEngine(), AnonymizerEngine()

analyzer, anonymizer = load_engines()

# Color Mapping for Visuals
COLOR_MAP = {
    "PERSON": "#85C1E9", "EMAIL_ADDRESS": "#82E0AA", 
    "PHONE_NUMBER": "#F9E79F", "LOCATION": "#F5B7B1", "DEFAULT": "#D5DBDB"
}

TEXT_SAMPLE = "My name is John Doe, my e-mail is john@doe.com and my phone number is 212-555-0199"
def get_visual_style(entity_type, op_mode):
    color = COLOR_MAP.get(entity_type, COLOR_MAP["DEFAULT"])
    base_style = "padding:0px 4px; border-radius:3px; font-weight:bold; color:black; font-size:inherit;"
    
    if op_mode == "replace":
        return f'<span style="background-color:{color}; {base_style}">&lt;{entity_type}&gt;</span>'
    elif op_mode == "redact":
        return f'<span style="background-color:black; color:black; {base_style}">&nbsp;REDACTED&nbsp;</span>'
    else: # mask
        return f'<span style="background-color:#eee; border:1px dashed #999; {base_style}">*******</span>'

# --- THE 1 INPUT / 1 OUTPUT LOGIC ---
if layout_mode == "Two Columns":
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Original (Input)")
        user_input = st.text_area("in", TEXT_SAMPLE, height=400, label_visibility="collapsed")
    with col2:
        st.subheader("De-identified (Output)")
        # Process logic
        results = analyzer.analyze(text=user_input, language='en', score_threshold=threshold)
        
        # Create Visual & Raw outputs
        vis_ops = {res.entity_type: OperatorConfig("replace", {"new_value": get_visual_style(res.entity_type, op_type)}) for res in results}
        raw_ops = None if op_type == "replace" else {"DEFAULT": OperatorConfig(op_type, {"masking_char": "*", "chars_to_mask": 12} if op_type == "mask" else {})}
        
        vis_res = anonymizer.anonymize(text=user_input, analyzer_results=results, operators=vis_ops)
        raw_res = anonymizer.anonymize(text=user_input, analyzer_results=results, operators=raw_ops)
        
        # Tabs inside the single Output box
        out_tab1, out_tab2 = st.tabs(["✨ Visual Preview", "📋 Raw Text (Copy)"])
        with out_tab1:
            st.markdown(f'<div style="border:1px solid #ccc; padding:15px; border-radius:5px; background-color:white; min-height:335px; color:black; line-height:1.6;">{vis_res.text}</div>', unsafe_allow_html=True)
        with out_tab2:
            st.code(raw_res.text, language="text")

else:
    # One After the Other
    st.subheader("Original (Input)")
    user_input = st.text_area("in", TEXT_SAMPLE, height=200, label_visibility="collapsed")
    
    st.subheader("De-identified (Output)")
    results = analyzer.analyze(text=user_input, language='en', score_threshold=threshold)
    vis_ops = {res.entity_type: OperatorConfig("replace", {"new_value": get_visual_style(res.entity_type, op_type)}) for res in results}
    raw_ops = None if op_type == "replace" else {"DEFAULT": OperatorConfig(op_type, {"masking_char": "*", "chars_to_mask": 12} if op_type == "mask" else {})}
    
    vis_res = anonymizer.anonymize(text=user_input, analyzer_results=results, operators=vis_ops)
    raw_res = anonymizer.anonymize(text=user_input, analyzer_results=results, operators=raw_ops)
    
    out_tab1, out_tab2 = st.tabs(["✨ Visual Preview", "📋 Raw Text (Copy)"])
    with out_tab1:
        st.markdown(f'<div style="border:1px solid #ccc; padding:15px; border-radius:5px; background-color:white; color:black; line-height:1.6;">{vis_res.text}</div>', unsafe_allow_html=True)
    with out_tab2:
        st.code(raw_res.text, language="text")

# Hidden audit trail
with st.expander("Detection Meta-data"):
    st.write(results)
