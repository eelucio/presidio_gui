from pathlib import Path

import fitz  # PyMuPDF


class FileProcessor:
    def __init__(self, analyze_text_fn, anonymize_text_fn, replacement_text_fn):
        self._analyze_text = analyze_text_fn
        self._anonymize_text = anonymize_text_fn
        self._replacement_text = replacement_text_fn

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

    def process_pdf_bytes(self, file_bytes, mode, entities=None):
        doc = fitz.open(stream=file_bytes, filetype="pdf")

        for page in doc:
            page_text = page.get_text()
            page_results = self._analyze_text(page_text, entities=entities)

            for result in page_results:
                pii_text = page_text[result.start:result.end].strip()
                if not pii_text:
                    continue

                for rect in page.search_for(pii_text):
                    self._add_pdf_annotation(page, rect, result.entity_type, mode)

            page.apply_redactions()

        output_bytes = doc.tobytes()
        doc.close()
        return output_bytes

    def _add_pdf_annotation(self, page, rect, entity_type, mode):
        replacement_text = self._replacement_text(entity_type)

        if mode == "redact":
            page.add_redact_annot(rect, fill=(0, 0, 0))
            return

        overlay_text = {
            "replace": f"<{entity_type}>",
            "mask": "******",
            "synthetic": replacement_text,
        }.get(mode, replacement_text)

        try:
            page.add_redact_annot(
                rect,
                text=overlay_text,
                fill=(1, 1, 1),
                text_color=(0, 0, 0),
            )
        except TypeError:
            page.add_redact_annot(rect, fill=(0, 0, 0))
