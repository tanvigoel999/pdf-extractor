from pypdf import PdfReader
from io import BytesIO

def extract_text_from_pdf(file_content):

    pdf = PdfReader(BytesIO(file_content))

    extracted_text = ""

    for page in pdf.pages:
        text = page.extract_text()

        if text:
            extracted_text += text + "\n"

    return extracted_text