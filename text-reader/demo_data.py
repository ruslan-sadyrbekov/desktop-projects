from pathlib import Path

from docx import Document
from PyPDF2 import PdfWriter
from PyPDF2.generic import DecodedStreamObject, DictionaryObject, NameObject


DEMO_TEXT = "Python and SQL.\npython document exercise."


def create_demo_files(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    txt = folder / "demo.txt"
    txt.write_text(DEMO_TEXT, encoding="utf-8")
    docx = folder / "demo.docx"
    document = Document()
    for line in DEMO_TEXT.splitlines():
        document.add_paragraph(line)
    document.save(docx)

    pdf = folder / "demo.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=400, height=300)
    page = writer.pages[0]
    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica")
    })
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})
    })
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 14 Tf 40 245 Td (Python and SQL.) Tj "
                    b"0 -22 Td (python document exercise.) Tj ET")
    page[NameObject("/Contents")] = stream
    with pdf.open("wb") as file:
        writer.write(file)
    return txt, docx, pdf
