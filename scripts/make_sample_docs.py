"""Generates two FICTIONAL sample policy PDFs (a bill and an amended version) for demos and tests."""
import sys
from pathlib import Path

from fpdf import FPDF

V1 = [
    ["SECTION 1. SHORT TITLE.", "This Act may be cited as the Riverside Community Clean Water Act (a fictional example for software testing).",
     "SECTION 2. DEFINITIONS.", "In this Act, a covered facility means any facility that discharges treated wastewater into the Riverside watershed."],
    ["SECTION 3. MONITORING.", "Each covered facility shall test its discharge for nitrogen and phosphorus once every month and shall report the results to the Water Board within 30 days.",
     "SECTION 4. PENALTIES.", "A covered facility that fails to report required test results shall pay a fine of 5,000 dollars for each violation."],
    ["SECTION 5. FUNDING.", "There is appropriated 2 million dollars for fiscal year 2028 to support facility upgrades under this Act.",
     "SECTION 6. EFFECTIVE DATE.", "This Act takes effect on January 1, 2028."],
]
V2 = [
    V1[0],
    ["SECTION 3. MONITORING.", "Each covered facility shall test its discharge for nitrogen, phosphorus and lead once every two weeks and shall report the results to the Water Board within 14 days.",
     "SECTION 4. PENALTIES.", "A covered facility that fails to report required test results shall pay a fine of 5,000 dollars for each violation."],
    ["SECTION 5. FUNDING.", "There is appropriated 3 million dollars for fiscal year 2028 to support facility upgrades under this Act.",
     "SECTION 6. EFFECTIVE DATE.", "This Act takes effect on July 1, 2028.", "SECTION 7. PUBLIC REPORTING.", "The Water Board shall publish all reported test results on a public website each quarter."],
]


def build(pages, path):
    pdf = FPDF()
    for blocks in pages:
        pdf.add_page()
        pdf.set_font("Helvetica", size=12)
        for b in blocks:
            pdf.multi_cell(0, 7, b, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(3)
    pdf.output(str(path))


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "sample_docs")
    out.mkdir(exist_ok=True)
    build(V1, out / "fictional_clean_water_act_v1.pdf")
    build(V2, out / "fictional_clean_water_act_v2_amended.pdf")
    print("wrote sample PDFs to", out)
