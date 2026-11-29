import os
from html.parser import HTMLParser
from pathlib import Path

import django
from docx import Document
from docx.shared import Pt

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "unity_contest.settings")
django.setup()

from core.management.commands.seed_final import PROBLEMS, expected_output


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "li":
            self.parts.append("\n- ")
        elif tag == "br":
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("p", "li", "ol", "ul"):
            self.parts.append("\n")

    def handle_data(self, data):
        self.parts.append(data)


def text(value):
    parser = PlainText()
    parser.feed(value)
    return "\n".join(line.strip() for line in "".join(parser.parts).splitlines() if line.strip())


def main():
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    doc.add_heading("PSC Final Round - Teacher Solutions", 0)
    doc.add_paragraph("15 problems: 10 medium and 5 hard. Teacher copy - contains complete Python solutions. Do not share with contestants before the competition.")
    doc.add_paragraph("Each solution uses the existing course topics. Other correct solutions are also valid. Numeric output may use equivalent integer or decimal forms.")
    for index, p in enumerate(PROBLEMS, 1):
        doc.add_page_break()
        doc.add_heading(f"{index}. {p['title']}", 1)
        doc.add_paragraph(f"Level: {p['level'].title()} | Topic: {p['lesson']}")
        doc.add_heading("Problem", 2)
        for line in text(p["statement"]).splitlines():
            doc.add_paragraph(line)
        doc.add_heading("Input", 2)
        doc.add_paragraph(text(p["input_format"]))
        doc.add_heading("Output", 2)
        doc.add_paragraph(text(p["output_format"]))
        doc.add_heading("Example", 2)
        table = doc.add_table(rows=2, cols=2)
        table.style = "Table Grid"
        table.cell(0, 0).text = "Input"
        table.cell(0, 1).text = "Output"
        table.cell(1, 0).text = p["tests"][0]
        table.cell(1, 1).text = expected_output(p["solution"], p["tests"][0]).rstrip()
        doc.add_heading("Solution idea", 2)
        doc.add_paragraph(text(p["hint"]))
        doc.add_heading("Python solution", 2)
        for line in p["solution"].splitlines():
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(0)
            run = paragraph.add_run(line)
            run.font.name = "Consolas"
            run.font.size = Pt(10)
    path = Path(__file__).with_name("PSC_Final_Solutions.docx")
    doc.save(path)
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
