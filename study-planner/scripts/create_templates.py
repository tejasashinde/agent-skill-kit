#!/usr/bin/env python3
"""Create the checked-in DOCX starter template using OOXML only."""
from __future__ import annotations

import argparse
import html
import zipfile
from pathlib import Path

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def wp(text: str, style: str | None = None) -> str:
    style_xml = f'<w:pStyle w:val="{style}"/>' if style else ""
    return f'<w:p><w:pPr>{style_xml}</w:pPr><w:r><w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'


def wtable(rows: list[list[str]]) -> str:
    out = ['<w:tbl><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="4" w:color="D9D9D9"/><w:left w:val="single" w:sz="4" w:color="D9D9D9"/><w:bottom w:val="single" w:sz="4" w:color="D9D9D9"/><w:right w:val="single" w:sz="4" w:color="D9D9D9"/><w:insideH w:val="single" w:sz="4" w:color="D9D9D9"/><w:insideV w:val="single" w:sz="4" w:color="D9D9D9"/></w:tblBorders></w:tblPr>']
    for r_index, row in enumerate(rows):
        cells = []
        for value in row:
            shade = '<w:shd w:fill="D9EAF7"/>' if r_index == 0 else ''
            cells.append(f'<w:tc><w:tcPr>{shade}<w:tcMar><w:top w:w="100" w:type="dxa"/><w:start w:w="100" w:type="dxa"/><w:bottom w:w="100" w:type="dxa"/><w:end w:w="100" w:type="dxa"/></w:tcMar></w:tcPr>{wp(value)}</w:tc>')
        out.append('<w:tr>' + ''.join(cells) + '</w:tr>')
    out.append('</w:tbl>')
    return ''.join(out)


def create_docx(path: Path) -> None:
    body = [wp("Study Plan", "Title"), wp("Reusable template for an evidence-based adaptive learning plan."),
            wp("Overview", "Heading1"), wp("Subject: [enter subject] | Outcome: [enter measurable outcome] | Duration: [enter duration/deadline]"),
            wp("Learning objectives", "Heading1"), wtable([["Objective", "Evidence of learning"], ["[objective 1]", "[observable evidence]"], ["[objective 2]", "[observable evidence]"], ["[objective 3]", "[observable evidence]"]]),
            wp("Assumptions and constraints", "Heading1"), wp("Record baseline, available study days/minutes, excluded dates, accessibility, budget, and unknowns. Explicit user constraints take precedence."),
            wp("Capacity and feasibility", "Heading1"), wtable([["Measure", "Value"], ["Gross minutes", "[calculated]"], ["Review allocation", "[calculated]"], ["Recovery buffer", "[calculated]"], ["Net minutes", "[calculated]"], ["Feasibility warnings", "[list or none]"]]),
            wp("High-level roadmap", "Heading1"), wtable([["Phase/week", "Topics", "Intended outcome", "Minutes", "Checkpoint"], ["[phase 1]", "[topics]", "[outcome]", "[minutes]", "[evidence]"], ["[phase 2]", "[topics]", "[outcome]", "[minutes]", "[evidence]"]]),
            wp("Weekly and daily schedule", "Heading1"), wtable([["Date/session", "Topic", "Actionable task", "Primary study material", "Minutes", "Deliverable/check"], ["[date]", "[topic]", "[what learner does and why]", "[verified video or other material with locator]", "[minutes]", "[criterion]"], ["[date]", "[topic]", "[what learner does and why]", "[verified video or other material with locator]", "[minutes]", "[criterion]"]]),
            wp("Daily study template", "Heading1"), wp("Use a session budget that sums exactly: new material [minutes]; guided practice [minutes]; independent practice [minutes]; retrieval [minutes]; feedback/error correction [minutes]; break/recovery [minutes]."),
            wp("Plan Pulse session ladder", "Heading1"), wtable([["Variant", "Use when", "Minutes", "Deliverable"], ["Full", "Planned time and readiness are available", "[planned]", "[full evidence]"], ["Compressed", "Less time or medium energy", "[shorter]", "[essential evidence]"], ["Recovery", "Low energy, interruption, or unstable prerequisite", "[short]", "[re-entry evidence]"]]),
            wp("Assessments and milestones", "Heading1"), wtable([["When", "Objective", "Method and evidence", "Success criterion", "Follow-up"], ["[diagnostic]", "[objective]", "[method]", "[criterion]", "[action]"], ["[milestone]", "[objective]", "[method]", "[criterion]", "[action]"]]),
            wp("Revision and recovery strategy", "Heading1"), wp("Record how missed work, repeated errors, partial completion, and review intervals change the remaining plan without exceeding stated capacity."),
            wp("Final assessment", "Heading1"), wp("[Goal-matched mock, demonstration, project, explanation, or cumulative review. State evidence, criteria, and minutes. A capstone is optional.]"),
            wp("Resources and supplementary materials", "Heading1"), wp("Every topic or lesson needs a primary study material. Search for a verified free YouTube video first, then a verified free video elsewhere, then a verified free book, article, official documentation, course lesson, paper, or practice source. State why a lower-priority source was used. Include title, type, creator/publisher, platform, stable locator, free-access status, session purpose, estimated time, and verification status. If a reference cannot be found or verified, keep the lesson scheduled and add a friendly notice naming the topic, the reason, and the next action; mark the plan resource-incomplete. Never leave a blank or silent TBD entry or invent a link. List genuinely extra materials separately under Supplementary materials."),
            wp("Adaptation notes", "Heading1"), wp("[State triggers, preserved mastery, scope trade-offs, and the next review point.]"),
            '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080"/></w:sectPr>']
    document = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="{W}"><w:body>{''.join(body)}</w:body></w:document>'''
    styles = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="{W}"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:sz w:val="22"/></w:rPr></w:rPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:rPr><w:b/><w:sz w:val="34"/><w:color w:val="000000"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="280" w:after="100"/></w:pPr><w:rPr><w:b/><w:sz w:val="28"/><w:color w:val="000000"/></w:rPr></w:style></w:styles>'''
    rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'''
    content = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>'''
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("word/document.xml", document)
        archive.writestr("word/styles.xml", styles)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create the study-planner DOCX template")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "templates")
    args = parser.parse_args()
    create_docx(args.output / "study-plan.docx")
    print(f"Created {args.output / 'study-plan.docx'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
