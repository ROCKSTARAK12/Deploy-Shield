"""Assembles HTML sources, compiles all 3 PDFs via Edge headless, verifies page counts, and exports preview PNGs."""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, r"E:\TerraformTemp\pypkgs")

import pymupdf
from part1_foundations import build_part1
from part2_aws_cicd import build_part2
from part3_ops_code import build_part3
from part4_questions_a import build_questions_a
from part4_questions_b import build_questions_b
from part5_mock_end import build_part5
from book_revision import build_revision_html
from book_demo import build_demo_html

SOURCES_DIR = r"E:\DevOps\DeployShield\docs\sources"
DOCS_DIR = r"E:\DevOps\DeployShield\docs"
PREVIEW_DIR = r"E:\TerraformTemp\pdf_preview"
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

os.makedirs(SOURCES_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

def build_masterbook_html() -> str:
    body = "\n".join([
        build_part1(),
        build_part2(),
        build_part3(),
        build_questions_a(),
        build_questions_b(),
        build_part5(),
    ])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>DeployShield — Complete AWS DevOps Project & Viva Masterbook</title>
<link rel="stylesheet" href="styles.css">
</head>
<body>
{body}
</body>
</html>
"""

def render_pdf(html_path: str, pdf_path: str, prof_dir: str):
    import time
    os.makedirs(prof_dir, exist_ok=True)
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    uri = "file:///" + html_path.replace("\\", "/")
    cmd = [
        "powershell", "-NoProfile", "-Command",
        f"Start-Process -FilePath '{EDGE_EXE}' -ArgumentList '--headless=new','--disable-gpu','--no-sandbox','--user-data-dir={prof_dir}','--print-to-pdf={pdf_path}','{uri}' -Wait"
    ]
    subprocess.run(cmd, check=True)
    for _ in range(20):
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
            return
        time.sleep(0.5)
    raise RuntimeError(f"PDF not created: {pdf_path}")

def inspect_pdf(pdf_path: str, prefix: str, sample_indices: list):
    doc = pymupdf.open(pdf_path)
    total = len(doc)
    print(f"{os.path.basename(pdf_path)} -> {total} pages ({os.path.getsize(pdf_path)//1024} KB)")
    for idx in sample_indices:
        if 0 <= idx < total:
            pix = doc[idx].get_pixmap(dpi=130)
            out_png = os.path.join(PREVIEW_DIR, f"{prefix}_p{idx+1}.png")
            pix.save(out_png)
    doc.close()
    return total

def main():
    master_html = os.path.join(SOURCES_DIR, "masterbook.html")
    rev_html = os.path.join(SOURCES_DIR, "revision.html")
    demo_html = os.path.join(SOURCES_DIR, "demo_guide.html")

    with open(master_html, "w", encoding="utf-8") as f:
        f.write(build_masterbook_html())
    with open(rev_html, "w", encoding="utf-8") as f:
        f.write(build_revision_html())
    with open(demo_html, "w", encoding="utf-8") as f:
        f.write(build_demo_html())

    master_pdf = os.path.join(DOCS_DIR, "DeployShield_Complete_Viva_Masterbook.pdf")
    rev_pdf = os.path.join(DOCS_DIR, "DeployShield_Last_Minute_Revision.pdf")
    demo_pdf = os.path.join(DOCS_DIR, "DeployShield_Live_Demo_Guide.pdf")

    render_pdf(master_html, master_pdf, r"E:\TerraformTemp\edge-prof-m")
    render_pdf(rev_html, rev_pdf, r"E:\TerraformTemp\edge-prof-r")
    render_pdf(demo_html, demo_pdf, r"E:\TerraformTemp\edge-prof-d")

    m_pages = inspect_pdf(master_pdf, "master", [0, 1, 2, 4, 8, 12, 20, 35, 50])
    r_pages = inspect_pdf(rev_pdf, "rev", [0, 2, 4])
    d_pages = inspect_pdf(demo_pdf, "demo", [0, 2, 4])
    print("DONE:", m_pages, r_pages, d_pages)

if __name__ == "__main__":
    main()
