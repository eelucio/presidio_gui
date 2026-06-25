# PII De-identification Tool

The **PII Anonymizer GUI** is a local web application designed to detect and protect sensitive Personal Identifiable Information (PII) within unstructured text. It combines the robust detection power of **Microsoft Presidio** with a streamlined **Streamlit** user interface.

---

## 🛠 Key Features

*   **Three De-identification Methods**: 
    *   **Replace**: Swaps sensitive data for entity labels (e.g., `John Doe` → `<PERSON>`).
    *   **Redact**: Completely blacks out or removes the text.
    *   **Mask**: Obscures characters using asterisks (e.g., `555-0123` → `*******`).
*   **File Processing**:
    *   **TXT / MD**: Upload plain text or Markdown files, de-identify them, and download the processed result.
    *   **PDF**: Upload a PDF and generate a redacted PDF with the original page layout preserved.
*   **Language Selection**:
    *   **English by default**: The app starts in English.
    *   **Other languages when configured**: Additional languages such as German or Spanish appear in the UI only if the current Presidio analyzer has matching Natural Language Processing (NLP) models and recognizers configured.
*   **Adaptive Layouts**: Users can toggle between a **Two-Column** view (side-by-side comparison) or a **One After the Other** vertical stack.
*   **Visual Auditing**: A color-coded "Visual View" highlights different PII types (Names, Emails, Locations) with distinct background colors for quick human verification.
*   **Copy-Ready Raw Output**: A secondary "Raw Text" tab provides the final result in a monospace, wrapped text format specifically optimized for easy highlighting and copying.
*   **Granular Sensitivity Control**: A confidence threshold slider allows users to adjust how strictly the NLP engine flags potential PII. Lower values are more aggressive and may catch more possible PII, while higher values are more conservative and only keep detections with stronger confidence.

---

## ⚙️ Technical Foundation

*   **Backend Engines**: Powered by the Microsoft Presidio Analyzer and Anonymizer.
*   **PDF Engine**: Uses **PyMuPDF** to locate text on the page and apply permanent redaction annotations.
*   **NLP Model**: Utilizes the high-accuracy `en_core_web_lg` (Large) spaCy model, which uses word vectors to identify entities based on context.
*   **Infrastructure**: Managed via a Python 3.10 Conda environment for easy setup and reproducibility.
*   **Audit Trail**: Includes an expandable section to view raw JSON meta-data, including detection scores and character offsets for every flagged entity.

### Language support

Presidio works in English out of the box. Multi-language detection is possible, but it requires configuring:

*   NLP models for the target language
*   Recognizers which support that language and its context words

The app reads the languages available from the current `AnalyzerEngine` configuration and only shows selectable languages that are actually configured in your environment.

---

## 🚀 Quick Launch
1. **Activate Environment**: `conda activate presidio_gui`
2. **Run App**: `streamlit run app.py`</PERSON>

### What does "Sensitivity Threshold" mean?

Presidio gives each detection a confidence score between `0.0` and `1.0`.
The sensitivity threshold is the minimum score required for a match to be kept.

*   **Lower threshold** (for example `0.20`): More aggressive. You will usually catch more possible PII, but you may also see more false positives.
*   **Higher threshold** (for example `0.70`): More conservative. You will usually see fewer false positives, but some borderline PII may be missed.

If you are reviewing messy text and want broader coverage, start lower.  
If you are getting too many incorrect matches, raise the threshold.

### Installation Instructions (Quick Summary)

Follow these steps in your terminal or Anaconda Prompt:

1.  **Create the environment from the file:**  
    ```bash
    conda env create -f environment.yml
    ```

2.  **Activate your new environment:**  
    ```bash
    conda activate presidio_gui
    ```

3.  **Download the "Large" NLP Model:**  
    *This is crucial for the high accuracy you requested.*  
    ```bash
    python -m spacy download en_core_web_lg
    ```

4.  **Launch the App:**
    Place your `app.py` code in the same folder and run:  
    ```bash
    streamlit run app.py
    ```

### Why use the Large (`lg`) model?
By default, spaCy's small model (`sm`) is only about 12MB and misses many 
nuances in names and addresses. The `en_core_web_lg` model is ~560MB and 
includes **word vectors**, which allow the AI to recognize that a word is a 
"Name" based on its mathematical relationship to other names, even if it 
hasn't seen that specific name before.
