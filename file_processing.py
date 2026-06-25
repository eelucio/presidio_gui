from pathlib import Path

import fitz  # PyMuPDF


class FileProcessor:
    def __init__(self, analyze_text_fn, anonymize_text_fn):
        self._analyze_text = analyze_text_fn
        self._anonymize_text = anonymize_text_fn

    @staticmethod
    def detect_file_type(filename):
        suffix = Path(filename).suffix.lower()
        if suffix in {".txt", ".md"}:
            return "text"
        if suffix == ".pdf":
            return "pdf"
        return "unsupported"

    @staticmethod
    def decode_text_bytes(file_bytes):
        return file_bytes.decode("utf-8", errors="replace")

    def process_text_bytes(self, file_bytes, entities=None):
        source_text = self.decode_text_bytes(file_bytes)
        return self._anonymize_text(source_text, entities=entities)

    def redact_pdf(self, file_bytes, entities=None):
        doc = fitz.open(stream=file_bytes, filetype="pdf")

        for page in doc:
            page_text = page.get_text()
            page_results = self._analyze_text(page_text, entities=entities)

            for result in page_results:
                pii_text = page_text[result.start:result.end].strip()
                if not pii_text:
                    continue

                for rect in page.search_for(pii_text):
                    page.add_redact_annot(rect, fill=(0, 0, 0))

            page.apply_redactions()

        output_bytes = doc.tobytes()
        doc.close()
        return output_bytes
