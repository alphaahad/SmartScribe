import streamlit as st
from PIL import Image
import time
from src.gemini_client import (
    get_general_handwriting, 
    get_prescription_analysis, 
    get_exam_grade
)

st.set_page_config(page_title="SmartScribe", layout="wide")

# --- CUSTOM CSS FOR NEW-GEN DARK AESTHETIC ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@400;500;700&display=swap');

/* --- Keyframes for animated gradient --- */
@keyframes gradientAnimation {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

html, body, [class*="st-"] {
    font-family: 'Quicksand', sans-serif;
    color: #E0E0FF; /* Light lavender text */
}

/* Page Background */
.stApp {
    background: linear-gradient(270deg, #1a1a2e, #2a2185, #1a1a2e);
    background-size: 600% 600%;
    animation: gradientAnimation 16s ease infinite;
}

/* Main Text Color */
h1, h2, h3, h4, h5, h6, p, .stMarkdown, .st-emotion-cache-16idsys p {
    color: #E0E0FF; /* Light lavender text */
}

/* Title Styling */
h1 {
    font-weight: 700;
    text-align: center;
    color: #FFFFFF;
    text-shadow: 0 0 15px rgba(0, 191, 255, 0.7), 0 0 5px rgba(255, 255, 255, 0.5); /* Electric blue glow */
}
.st-emotion-cache-z5fcl4 { /* Main app description markdown */
    text-align: center;
    font-size: 1.1em;
    color: #B0B0E0; /* Lighter shade for subtitle */
}

/* Button Styling */
.stButton>button {
    background: linear-gradient(90deg, #00BFFF 0%, #8A2BE2 100%); /* DeepSkyBlue to BlueViolet */
    color: #FFFFFF;
    border: none;
    border-radius: 12px;
    padding: 12px 24px;
    font-weight: 700;
    transition: all 0.3s ease;
    box-shadow: 0 4px 14px 0 rgba(0,0,0,0.2);
}
.stButton>button:hover {
    box-shadow: 0 0 20px #00BFFF; /* Electric blue glow on hover */
    transform: translateY(-2px);
}
.stButton>button:active {
    box-shadow: 0 0 5px #00BFFF;
    transform: translateY(0px);
}

/* Download Button Styling */
.stDownloadButton>button {
    background: linear-gradient(90deg, #32CD32 0%, #00BFFF 100%); /* LimeGreen to DeepSkyBlue */
    color: #FFFFFF;
    border: none;
    border-radius: 12px;
    padding: 10px 20px;
    font-weight: 500;
    transition: all 0.3s ease;
}
.stDownloadButton>button:hover {
    box-shadow: 0 0 15px #32CD32; /* Lime glow on hover */
}

/* Tab Styling (Glassmorphism) */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    width: 100%; /* <-- CHANGED: Makes tabs fill the width */
    justify-content: center; /* <-- CHANGED: Distributes tabs */
}
.stTabs [data-baseweb="tab"] {
    flex-grow: 1; /* <-- CHANGED: Each tab grows to fill space */
    text-align: center; /* <-- CHANGED: Center text in tab */
    background-color: rgba(255, 255, 255, 0.05); /* Semi-transparent white */
    border-radius: 12px 12px 0 0;
    padding: 12px 24px;
    border: 1px solid rgba(0, 191, 255, 0.3); /* Faint blue border */
    color: #B0B0E0;
    font-weight: 500;
    transition: all 0.3s ease;
    backdrop-filter: blur(5px);
}
.stTabs [aria-selected="true"] {
    background-color: rgba(255, 255, 255, 0.1); /* Brighter glass */
    color: #FFFFFF;
    border-bottom: 2px solid #00BFFF; /* Active tab electric blue */
    box-shadow: 0 -2px 5px 0 rgba(0,0,0,0.1);
}

/* Widget Styling (Uploader, Text Area) */
.stTextArea textarea {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(0, 191, 255, 0.5);
    color: #E0E0FF;
    border-radius: 12px;
}
.stFileUploader>div {
    border-radius: 12px;
    border: 2px dashed #00BFFF;
    background-color: rgba(255, 255, 255, 0.05);
}

/* --- Expander Styling & Icon Fix --- */
[data-testid="stExpander"] {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(0, 191, 255, 0.3);
    border-radius: 12px;
    backdrop-filter: blur(5px);
    margin-bottom: 1rem; /* Add some space */
}

[data-testid="stExpander"] summary {
    font-size: 1.1em;
    font-weight: 500;
    color: #E0E0FF;
    padding: 10px 15px;
}

/* --- CSS FIX --- */
/* Hide the broken default icon (which can be an svg or a text span) */
[data-testid="stExpander"] summary svg {
    display: none;
}
/* This rule now ONLY hides spans that are NOT the title */
[data-testid="stExpander"] summary span:not([data-testid="stExpanderDetails"]) {
    display: none; 
}
/* --- END CSS FIX --- */


/* Add our own custom icon */
[data-testid="stExpander"] summary::after {
    content: '►'; /* Collapsed state icon */
    color: #00BFFF;
    font-size: 0.9em;
    float: right;
    transition: transform 0.2s ease;
    margin-top: 4px; /* Align vertically */
}

/* Change icon when expander is open */
[data-testid="stExpander"][aria-expanded="true"] summary::after {
    content: '▼'; /* Expanded state icon */
}

/* Ensure instruction text inside is styled correctly */
[data-testid="stExpander"] .stMarkdown p {
    color: #E0E0FF;
    font-size: 1em;
}

/* --- Camera CSS Removed --- */

</style>
""", unsafe_allow_html=True)
# --- END OF CSS ---


st.title("SmartScribe") # Emoji removed
st.markdown("Your AI-powered handwriting digitization and analysis tool.")

# ---------------- Tabs ----------------
tab1, tab2, tab3 = st.tabs(["Exam Evaluation", "Doctor's Prescription", "General Handwriting"])

# ---------------- General Handwriting (Tab 3) ----------------
with tab3:
    st.header("General Handwriting Evaluation")
    
    # --- ADDED DESCRIPTION ---
    with st.expander("How to Use"):
        st.markdown("""
        1.  Upload a clear image of any handwritten text.
        2.  Click **"Extract Text"** to digitize it.
        3.  Download the result as a text file.
        """)
    
    # --- REMOVED CAMERA & COLUMNS ---
    uploaded_file = st.file_uploader("Upload image", type=["png","jpg","jpeg"], key="gen_upload")
    
    image_file = uploaded_file # No more 'captured_image'
    
    if image_file:
        pil_image = Image.open(image_file).convert("RGB")
        st.image(pil_image, caption="Your Uploaded Image", width=300)

        if st.button("Extract Text", key="gen_extract"):
            with st.spinner("Processing your image..."):
                
                text = get_general_handwriting(image_file)
                
                st.success("Text extracted!")
                st.text_area("Extracted Text", text, height=300)
                
                st.download_button(
                    label="Download as .txt",
                    data=text,
                    file_name="general_handwriting.txt",
                    mime="text/plain"
                )

# ---------------- Exam Evaluation (Tab 1) ----------------
with tab1:
    st.header("Exam Evaluation")
    
    # --- ADDED DESCRIPTION ---
    with st.expander("How to Use"):
        st.markdown("""
        1.  Upload a clear image of the **Question Paper**.
        2.  Upload a clear image of the student's **Answer Sheet**.
        3.  In the text box, list the questions to grade, including their max marks.
            *(e.g., Q1: Explain photosynthesis (10 marks))*
        4.  Click **"Grade Exam"** to get a full report.
        """)

    # --- REMOVED CAMERA & COLUMNS ---
    q_file = st.file_uploader("1. Upload Question Paper", type=["png","jpg","jpeg"], key="exam_q_upload")
    a_file = st.file_uploader("2. Upload Answer Sheet", type=["png","jpg","jpeg"], key="exam_a_upload")
    
    questions_text = st.text_area("3. Enter Questions to Grade (e.g., 'Q1: Explain photosynthesis (10 marks)')", height=150)
    
    if q_file and a_file and questions_text:
        
        col3, col4 = st.columns(2)
        with col3:
            st.image(q_file, caption="Question Paper", use_column_width=True)
        with col4:
            st.image(a_file, caption="Answer Sheet", use_column_width=True)

        if st.button("Grade Exam", key="exam_eval"):
            with st.spinner(f"Grading with the advanced model..."):
                
                report = get_exam_grade(q_file, a_file, questions_text)

                st.success(f"Exam Graded!")
                st.markdown("### Grading Report")
                st.markdown(report)
                
                st.download_button(
                    label="Download Report as .txt",
                    data=report,
                    file_name="exam_report.txt",
                    mime="text/plain"
                )

# ---------------- Doctor's Prescription (Tab 2) ----------------
with tab2:
    st.header("Doctor's Prescription Evaluation")
    
    # --- ADDED DESCRIPTION ---
    with st.expander("How to Use"):
        st.markdown("""
        1.  Upload a clear image of a doctor's prescription.
        2.  Click **"Evaluate Prescription"** to extract medicines, dosage, and duration.
        3.  Download the analysis as a text file.
        """)

    # --- REMOVED CAMERA & COLUMNS ---
    uploaded_file = st.file_uploader("Upload prescription", type=["png","jpg","jpeg"], key="pres_upload")

    image_file = uploaded_file # No more 'captured_image'
    
    if image_file:
        pil_image = Image.open(image_file).convert("RGB")
        st.image(pil_image, caption="Uploaded Prescription", width=300)

        if st.button("Evaluate Prescription", key="pres_eval"):
            with st.spinner("Analyzing prescription..."):
                
                analysis = get_prescription_analysis(image_file)
                
                st.success("Prescription analyzed!")
                st.markdown("### Analysis Result")
                st.markdown(analysis)
                
                st.download_button(
                    label="Download Analysis as .txt",
                    data=analysis,
                    file_name="prescription_analysis.txt",
                    mime="text/plain"
                )

