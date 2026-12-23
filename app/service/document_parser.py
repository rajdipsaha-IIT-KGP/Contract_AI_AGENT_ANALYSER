
import os
from PyPDF2 import PdfReader


def extract_text_from_txt(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"

    return text


def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return extract_text_from_pdf(file_path)

    elif ext == ".txt":
        return extract_text_from_txt(file_path)

    raise ValueError("Unsupported file format")




def get_page_count(file_path: str) -> int:
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        reader = PdfReader(file_path)
        return len(reader.pages)

    elif ext == ".txt":
        text = extract_text_from_txt(file_path)
        word_count = len(text.split())

        return max(1, (word_count + 499) // 500)

    return 0
