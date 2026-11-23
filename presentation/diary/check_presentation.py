"""Validate and render a generated deck with locally installed PowerPoint.

Creates a PDF, slide PNGs and a contact sheet. Does not open application data.
Requires python-pptx, Pillow and pywin32. Run after build_presentation.py.
"""

import json
import sys
import zipfile
from pathlib import Path

import win32com.client
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation


def main():
    source = Path(
        sys.argv[1]
        if len(sys.argv) > 1
        else Path(__file__).resolve().parent / "Secret-Diary.pptx"
    ).resolve()
    preview = source.parent / (source.stem + "-preview")
    if preview.exists():
        raise SystemExit(f"Preview already exists: {preview}")
    preview.mkdir()
    with zipfile.ZipFile(source) as archive:
        assert archive.testzip() is None
        assert (
            len(
                [
                    n
                    for n in archive.namelist()
                    if n.startswith("ppt/slides/slide") and n.endswith(".xml")
                ]
            )
            == 14
        )
    deck = Presentation(source)
    assert len(deck.slides) == 14
    all_text = "\n".join(
        shape.text
        for slide in deck.slides
        for shape in slide.shapes
        if shape.has_text_frame
    )
    for expected in (
        "Rio Prasetio",
        "123240136",
        "Naufal Alwi Rizqillah",
        "123240215",
        "146",
    ):
        assert expected in all_text, expected
    assert all(
        slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip()
        for slide in deck.slides
    )
    assert all(
        not shape.is_placeholder for slide in deck.slides for shape in slide.shapes
    )

    app = win32com.client.DispatchEx("PowerPoint.Application")
    document = None
    overflow = []
    horizontal = []
    try:
        app.DisplayAlerts = 1
        document = app.Presentations.Open(
            str(source), ReadOnly=True, Untitled=False, WithWindow=False
        )
        assert document.Slides.Count == 14
        for number in range(1, document.Slides.Count + 1):
            slide = document.Slides.Item(number)
            for index in range(1, slide.Shapes.Count + 1):
                shape = slide.Shapes.Item(index)
                if shape.HasTextFrame and shape.TextFrame2.HasText:
                    tf = shape.TextFrame2
                    height = tf.TextRange.BoundHeight
                    available = shape.Height - tf.MarginTop - tf.MarginBottom
                    if (
                        tf.TextRange.BoundWidth
                        > shape.Width - tf.MarginLeft - tf.MarginRight + 2
                    ):
                        horizontal.append(
                            dict(slide=number, shape=index, text=tf.TextRange.Text[:90])
                        )
                    if height > available + 2:
                        overflow.append(
                            dict(
                                slide=number,
                                shape=index,
                                text=tf.TextRange.Text[:90],
                                height=round(height, 2),
                                available=round(available, 2),
                            )
                        )
            slide.Export(str(preview / f"slide-{number:02d}.png"), "PNG", 1600, 900)
        document.SaveAs(str(source.with_suffix(".pdf")), 32)
    finally:
        if document is not None:
            document.Close()
        app.Quit()

    width, thumb_height = 480, 270
    sheet = Image.new("RGB", (width * 3, (thumb_height + 35) * 5), "#EADCC2")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
    for index, image_path in enumerate(sorted(preview.glob("slide-*.png"))):
        with Image.open(image_path) as image:
            image = image.convert("RGB").resize((width, thumb_height))
            x, y = (index % 3) * width, (index // 3) * (thumb_height + 35)
            sheet.paste(image, (x, y))
            draw.text(
                (x + 14, y + thumb_height + 6),
                f"Slide {index + 1:02d}",
                fill="#4A2F27",
                font=font,
            )
    sheet.save(preview / "overview.jpg", quality=90)
    report = dict(
        slides=14,
        zip_integrity="OK",
        names_and_nim="OK",
        notes="14/14",
        powerpoint_render="OK",
        pdf=str(source.with_suffix(".pdf")),
        vertical_text_overflow=overflow,
        horizontal_text_overflow=horizontal,
    )
    (preview / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    print(f"Overview: {preview / 'overview.jpg'}")


if __name__ == "__main__":
    main()
