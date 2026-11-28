"""
Appends an IMU section (ICM-42688-P) to the Telemetry Schematic Report docx.
"""
import copy
import sys
import os

# python-docx approach: manipulate the XML directly via zipfile
from zipfile import ZipFile
import shutil
from lxml import etree

SRC = r"C:\Users\rafae\Development\ADCS-Hardware\report_copy.docx"
DST = r"C:\Users\rafae\Desktop\Telemetry Schematic Report - Updated.docx"
TMP = r"C:\Users\rafae\Development\ADCS-Hardware\report_modified.docx"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14_NS = "http://schemas.microsoft.com/office/word/2010/wordml"

nsmap = {"w": W_NS, "w14": W14_NS}


def make_paragraph(style=None, bold=False, text="", rsid="00AA1122"):
    """Create a w:p element."""
    p = etree.SubElement(etree.Element("dummy"), f"{{{W_NS}}}p")
    # paraId and textId attributes
    p.set(f"{{{W14_NS}}}paraId", "AAAA0001")
    p.set(f"{{{W14_NS}}}textId", "AAAA0002")
    p.set(f"{{{W_NS}}}rsidR", rsid)
    p.set(f"{{{W_NS}}}rsidRDefault", rsid)

    if style:
        pPr = etree.SubElement(p, f"{{{W_NS}}}pPr")
        pStyle = etree.SubElement(pPr, f"{{{W_NS}}}pStyle")
        pStyle.set(f"{{{W_NS}}}val", style)

    if text:
        r = etree.SubElement(p, f"{{{W_NS}}}r")
        if bold:
            rPr = etree.SubElement(r, f"{{{W_NS}}}rPr")
            etree.SubElement(rPr, f"{{{W_NS}}}b")
            etree.SubElement(rPr, f"{{{W_NS}}}bCs")
        t = etree.SubElement(r, f"{{{W_NS}}}t")
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = text

    return p


def make_empty_paragraph(rsid="00AA1122"):
    p = etree.SubElement(etree.Element("dummy"), f"{{{W_NS}}}p")
    p.set(f"{{{W14_NS}}}paraId", "AAAA0003")
    p.set(f"{{{W14_NS}}}textId", "AAAA0004")
    p.set(f"{{{W_NS}}}rsidR", rsid)
    p.set(f"{{{W_NS}}}rsidRDefault", rsid)
    return p


def main():
    # Copy from source
    shutil.copy2(SRC, TMP)

    # Read the docx (zip) and modify document.xml
    import io

    with ZipFile(SRC, 'r') as zin:
        doc_xml = zin.read("word/document.xml")

    # Parse
    tree = etree.fromstring(doc_xml)
    body = tree.find(f"{{{W_NS}}}body")

    # Find the sectPr (must remain last)
    sectPr = body.find(f"{{{W_NS}}}sectPr")

    # Find the last empty paragraph before sectPr - we'll insert after it
    paragraphs = body.findall(f"{{{W_NS}}}p")

    # --- Build new content ---
    rsid = "00BB2233"

    # 1. Empty spacer paragraph
    spacer = make_empty_paragraph(rsid)

    # 2. Bold heading
    heading = make_paragraph(bold=True, text="6-Axis IMU (TDK InvenSense ICM-42688-P)", rsid=rsid)

    # 3. Placeholder text for screenshot
    placeholder = make_paragraph(
        text="[Screenshot placeholder — insert schematic capture of the ICM-42688-P circuit here]",
        rsid=rsid
    )
    # Make it italic and grey to visually distinguish as placeholder
    r_elem = placeholder.find(f"{{{W_NS}}}r")
    rPr = r_elem.find(f"{{{W_NS}}}rPr")
    if rPr is None:
        rPr = etree.SubElement(r_elem, f"{{{W_NS}}}rPr")
        r_elem.insert(0, rPr)
    i_elem = etree.SubElement(rPr, f"{{{W_NS}}}i")
    iCs_elem = etree.SubElement(rPr, f"{{{W_NS}}}iCs")
    color_elem = etree.SubElement(rPr, f"{{{W_NS}}}color")
    color_elem.set(f"{{{W_NS}}}val", "808080")

    # 4. Main description paragraph
    desc_text = (
        "For inertial sensing, the telemetry board uses the TDK InvenSense ICM-42688-P, "
        "a high-performance 6-axis MEMS MotionTracking device that integrates a 3-axis gyroscope "
        "and a 3-axis accelerometer in a compact 2.5\u00d73.0\u00d70.91 mm LGA-14 package. "
        "The gyroscope offers user-selectable full-scale ranges from \u00b115.625 to \u00b12,000 \u00b0/s "
        "with an ultra-low noise density of 2.8 mdps/\u221aHz in low-noise mode, while the accelerometer "
        "provides \u00b12 g to \u00b116 g full-scale ranges with 70 \u03bcg/\u221aHz noise density. "
        "These specifications make the ICM-42688-P well suited for precise angular rate and "
        "linear acceleration measurements required by the ADCS attitude determination algorithms."
    )
    desc = make_paragraph(text=desc_text, rsid=rsid)

    # 5. Second paragraph - interface and power details
    intf_text = (
        "The ICM-42688-P communicates over SPI (up to 24 MHz) using the shared telemetry SPI bus "
        "with a dedicated chip-select line (CS_IMU), alongside the LIS3MDL magnetometer. "
        "It operates from a 1.71 V to 3.6 V supply (VDD) compatible with the board\u2019s 3.3 V rail, "
        "and draws only 0.88 mA in full 6-axis low-noise mode. The device features a 2 kB FIFO "
        "buffer with 20-bit data format support (19-bit gyro, 18-bit accelerometer resolution) "
        "for high-fidelity data capture, and includes the APEX motion processing engine with "
        "on-chip pedometer, tilt detection, and wake-on-motion functions. Two configurable interrupt "
        "outputs (INT1, INT2) are routed to the microcontroller for data-ready and event signaling. "
        "Decoupling capacitors are placed close to both VDD and VDDIO pins per the datasheet "
        "recommendations, and the sensor is rated from \u221240\u00b0C to +85\u00b0C, covering the "
        "expected thermal envelope in low Earth orbit."
    )
    intf = make_paragraph(text=intf_text, rsid=rsid)

    # 6. Trailing empty paragraph
    trailing = make_empty_paragraph(rsid)

    # Insert all new elements before sectPr
    new_elements = [spacer, heading, placeholder, desc, intf, trailing]

    for elem in new_elements:
        body.insert(list(body).index(sectPr), elem)

    # Serialize back
    new_xml = etree.tostring(tree, xml_declaration=True, encoding="UTF-8", standalone=True)

    # Rewrite the zip with the new document.xml
    with ZipFile(SRC, 'r') as zin:
        with ZipFile(TMP, 'w') as zout:
            for item in zin.infolist():
                if item.filename == "word/document.xml":
                    zout.writestr(item, new_xml)
                else:
                    zout.writestr(item, zin.read(item.filename))

    # Replace original with modified
    shutil.copy2(TMP, DST)
    os.remove(TMP)
    print("SUCCESS: IMU section added to", DST)


if __name__ == "__main__":
    main()
