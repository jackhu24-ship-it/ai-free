import os
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

template_path = r"C:\Users\user\Downloads\[PUB] Future Health Digital Innovation Challenge _ Submission Template.pptx"
prs = Presentation(template_path)

print(f"Total slides: {len(prs.slides)}")
for idx, slide in enumerate(prs.slides, 1):
    print(f"\n--- Slide {idx} ---")
    for s_idx, shape in enumerate(slide.shapes):
        t = ""
        if shape.has_text_frame:
            t = shape.text_frame.text[:50].replace("\n", " ")
        elif shape.has_table:
            t = f"Table {len(shape.table.rows)}x{len(shape.table.columns)}"
        print(f"  Shape {s_idx}: name='{shape.name}', left={shape.left}, top={shape.top}, width={shape.width}, height={shape.height}, text='{t}'")
