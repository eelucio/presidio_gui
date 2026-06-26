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
    *   **Other languages when installed**: Additional languages such as German or Spanish appear in the UI automatically when compatible spaCy model packages are installed in the active environment.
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

### Why use the Large (`lg`) model?
By default, spaCy's small model (`sm`) is only about 12MB and misses many 
nuances in names and addresses. The `en_core_web_lg` model is ~560MB and 
includes **word vectors**, which allow the AI to recognize that a word is a 
"Name" based on its mathematical relationship to other names, even if it 
hasn't seen that specific name before.


### What does "Sensitivity Threshold" mean?

Presidio gives each detection a confidence score between `0.0` and `1.0`.
The sensitivity threshold is the minimum score required for a match to be kept.

*   **Lower threshold** (for example `0.20`): More aggressive. You will usually catch more possible PII, but you may also see more false positives.
*   **Higher threshold** (for example `0.70`): More conservative. You will usually see fewer false positives, but some borderline PII may be missed.

If you are reviewing messy text and want broader coverage, start lower.  
If you are getting too many incorrect matches, raise the threshold.

### Language support

Presidio works in English out of the box. Multi-language detection is possible when the matching spaCy model packages are installed in the same environment as the app.

The app inspects installed spaCy model packages and configures Presidio from the models it finds. If more than one model exists for a language, it prefers larger and more capable pipelines such as `trf` or `lg`.

Practical requirements:

*   spaCy NLP models for the target language
*   Presidio recognizers which support that language and its context words

Trained pipelines for spaCy in multiple languages: https://spacy.io/models/

The language selector only shows languages that are actually available from the current environment.

### Resources and related tools

Core libraries used in this app:

*   **Microsoft Presidio docs**: https://microsoft.github.io/presidio/
*   **Microsoft Presidio GitHub**: https://github.com/microsoft/presidio
*   **spaCy English models**: https://spacy.io/models/en
*   **PyMuPDF docs**: https://pymupdf.readthedocs.io/en/latest/

Other known libraries and projects in a similar space:

*   **scrubadub**: A Python library focused on scrubbing PII from text. Docs: https://scrubadub.readthedocs.io/en/stable/ GitHub: https://github.com/LeapBeyond/scrubadub
*   **GLiNER**: A flexible NER framework that can also be used for PII detection and multilingual entity extraction. GitHub: https://github.com/urchade/GLiNER

---

## 🚀 Quick Launch
1. **Activate Environment**: `conda activate presidio_gui`
2. **Run App**: `streamlit run app.py`</PERSON>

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

3.  **Install the spaCy language models you want to use:**  
    *The app will detect them automatically on startup.*  
    ```bash
    python -m spacy download en_core_web_lg de_core_news_lg es_core_news_lg
    ```

4.  **Launch the App:**
    Place your `app.py` code in the same folder and run:  
    ```bash
    streamlit run app.py
    ```

---

### Detection caveat and a practical way to improve it

If detection quality is weak, there are two very different kinds of "pools" to think about:

*   **Replacement pool**: Used after detection. Example: when `PERSON` is found, replace it with a random name from a list. This improves synthetic output quality, but it does **not** improve detection.
*   **Detection pool**: Used before anonymization. Example: a list of company names, doctor names, internal product names, client names, cities, or account prefixes. This is what helps when the app "fails a lot" by missing entities.

If the main problem is missed detections, the better fix is usually custom Presidio recognizers, especially:

*   **Deny-list recognizers** for known names or terms
*   **Regex recognizers** for structured IDs and codes
*   **Context enhancement** for domain-specific surrounding words
*   **Allow-lists** to reduce false positives

Presidio documentation for this area:

*   **Docs home**: https://microsoft.github.io/presidio/
*   **Multi-language and custom recognizer guidance**: https://microsoft.github.io/presidio/analyzer/languages/

A practical design for this repo would be:

*   **Replacement pools** in files such as:
    *   `config/replacements/person.txt`
    *   `config/replacements/location.txt`
    *   `config/replacements/money.txt`
*   **Detection pools** in files such as:
    *   `config/recognizers/client_names.txt`
    *   `config/recognizers/internal_projects.txt`
    *   `config/recognizers/hospitals.txt`

In other words: bigger replacement lists make fake data look better, but custom recognizer pools are the part that actually improves what gets detected.

### Roadmap ideas

Possible future directions for this app:

*   **Reversible pseudonymization for LLM workflows**: Replace detected PII with stable placeholders or tokens before sending text to a chatbot, then restore the original values locally after the response returns.
*   **Broader document support**: Add formats such as DOCX, CSV, and OCR-backed image or scanned PDF processing.
*   **Better multilingual setup**: Provide guided installation for additional Presidio language models and recognizers.
*   **Custom detection pools and recognizers**: Load file-based pools of names, organizations, or internal identifiers and register them as custom Presidio recognizers to improve detection in domain-specific text.
*   **Entity-specific replacement packs**: Expand synthetic replacements with configurable domains such as healthcare, finance, or support conversations.
*   **Audit and export improvements**: Save detection reports, structured JSON output, and side-by-side redaction summaries.

