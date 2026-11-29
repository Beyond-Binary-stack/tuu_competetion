"""Export the problems from core/management/commands/seed.py into a Word document.

Usage: python export_problems_docx.py  ->  writes PSC_Problems.docx next to this file.
"""
import html
import os
import re

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "unity_contest.settings")

import django

django.setup()

from docx import Document
from docx.shared import Pt, RGBColor

from core.management.commands.seed import PROBLEMS, expected_output


def strip_html(text):
    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"</(p|li|ul)>", "\n", text)
    text = re.sub(r"<li>", "- ", text)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


LEVEL_TITLES = {"easy": "Easy Problems", "medium": "Medium Problems", "hard": "Hard Problems"}

doc = Document()
doc.add_heading("PSC Python Contest - Problem Set", 0)
doc.add_paragraph("The full problem set: 10 easy, 5 medium, 5 hard.")

current_level = None
number = 0
for p in PROBLEMS:
    if p["level"] != current_level:
        current_level = p["level"]
        doc.add_heading(LEVEL_TITLES[current_level], 1)
        number = 0
    number += 1

    doc.add_heading(f"{number}. {p['title']}", 2)

    for line in strip_html(p["statement"]).split("\n"):
        line = line.strip()
        if line:
            doc.add_paragraph(line)

    inp = doc.add_paragraph()
    inp.add_run("Input: ").bold = True
    inp.add_run(strip_html(p["input_format"]))
    out = doc.add_paragraph()
    out.add_run("Output: ").bold = True
    out.add_run(strip_html(p["output_format"]))

    if p["tests"]:
        sample_in = p["tests"][0]
        sample_out = expected_output(p["solution"], sample_in)
        doc.add_paragraph().add_run("Example").bold = True
        table = doc.add_table(rows=1, cols=2)
        table.style = "Table Grid"
        hdr = table.rows[0].cells
        hdr[0].text = "Input"
        hdr[1].text = "Output"
        row = table.add_row().cells
        row[0].text = sample_in
        row[1].text = sample_out.rstrip("\n")

    if p.get("hint"):
        hint = doc.add_paragraph()
        run = hint.add_run("Hint: ")
        run.bold = True
        hint.add_run(strip_html(p["hint"]))

    if p["starter"].strip() and p["starter"].strip() != "# Write your code here":
        doc.add_paragraph().add_run("Starting code:").bold = True
        code = doc.add_paragraph()
        run = code.add_run(p["starter"].rstrip("\n"))
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

    doc.add_paragraph()

doc.save("PSC_Problems.docx")
print("Wrote PSC_Problems.docx")
