import os
import re
import shutil
from pathlib import Path

import fitz
from PyPDF2 import PdfReader, PdfMerger


DOC_TYPES = ["CLEV", "CRES", "RFCT", "SARF"]

INCLUDE_SARF = False


def normalize(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip()).upper()


def get_desktop() -> Path:
    home = Path.home()

    candidates = [
        home / "Desktop",
        home / "Escritorio",
        home / "OneDrive" / "Desktop",
        home / "OneDrive" / "Escritorio",
    ]

    userprofile = os.environ.get("USERPROFILE")
    if userprofile:
        up = Path(userprofile)
        candidates.extend([up / "Desktop", up / "Escritorio"])

    onedrive = os.environ.get("OneDrive")
    if onedrive:
        od = Path(onedrive)
        candidates.extend([od / "Desktop", od / "Escritorio"])

    for c in candidates:
        if c.exists():
            return c

    return home


def get_base_dir() -> Path:
    base = get_desktop() / "RESTT BP_ARCHIVOS"
    base.mkdir(parents=True, exist_ok=True)
    return base


def get_data_dir() -> Path:
    data = get_base_dir() / "DATOS"
    data.mkdir(parents=True, exist_ok=True)
    return data


def file_signature(path: Path) -> tuple:
    stat = path.stat()
    return (path.name.lower(), stat.st_size)


def safe_copy(src: Path, dst_dir: Path, log):
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name

    if not dst.exists():
        shutil.copy2(src, dst)
        log(f"Copiado: {src.name}")
        return dst

    if src.stat().st_size == dst.stat().st_size:
        log(f"Omitido duplicado: {src.name}")
        return dst

    stem, suffix, i = src.stem, src.suffix, 1
    while True:
        renamed = dst_dir / f"{stem}_{i}{suffix}"
        if not renamed.exists():
            shutil.copy2(src, renamed)
            log(f"Copiado con nuevo nombre: {renamed.name}")
            return renamed
        i += 1


def extract_pdf_text(pdf_path: Path) -> str:
    lines = []
    try:
        doc = fitz.open(pdf_path)
        for page in doc:
            lines.append(page.get_text("text"))
        doc.close()
    except Exception:
        pass
    return "\n".join(lines)


def count_pages(pdf_path: Path) -> int:
    try:
        return len(PdfReader(str(pdf_path)).pages)
    except Exception:
        return 0


def find_vin(text: str) -> str | None:
    text = (text or "").upper()
    matches = re.findall(r"\b[A-HJ-NPR-Z0-9]{17}\b", text)
    return matches[0] if matches else None


def extract_nup(filename: str) -> str | None:
    m = re.search(r"FDV\s+NUP\s+(\d+)", filename.upper())
    return m.group(1) if m else None


def classify_doc(filename: str) -> str | None:
    name = filename.upper()
    for t in DOC_TYPES:
        if t in name:
            return t
    if "ACTONOTARIAL" in name.replace(" ", ""):
        return "ACTONOTARIAL"
    return None


def get_pdfs(folder: Path) -> list[Path]:
    return [p for p in folder.glob("*.pdf") if p.is_file()]


def build_cases(base_dir: Path, log) -> dict:
    pdfs = get_pdfs(base_dir)
    cases = {}

    for pdf in pdfs:
        name = pdf.name.upper()
        nup = extract_nup(name)
        doc_type = classify_doc(name)

        if nup and doc_type in DOC_TYPES:
            cases.setdefault(nup, {"nup": nup, "vin": None, "folder": None, "docs": {}})
            if doc_type not in cases[nup]["docs"]:
                cases[nup]["docs"][doc_type] = pdf

    for nup, case in cases.items():
        clev = case["docs"].get("CLEV")
        if clev:
            vin = find_vin(extract_pdf_text(clev))
            case["vin"] = vin
            log(f"NUP {nup} | Chasis detectado: {vin}")

    for nup, case in cases.items():
        vin = case["vin"] or "CHASIS_NO_ENCONTRADO"
        folder = base_dir / f"{nup} - {vin}"
        folder.mkdir(exist_ok=True)
        case["folder"] = folder

        for doc_type, pdf in case["docs"].items():
            safe_copy(pdf, folder, log)

    return cases


def link_untagged_docs(base_dir: Path, cases: dict, log):
    pdfs = get_pdfs(base_dir)
    vin_map = {c["vin"]: c for c in cases.values() if c["vin"]}

    for pdf in pdfs:
        if extract_nup(pdf.name.upper()):
            continue

        text = extract_pdf_text(pdf).upper()
        if not text.strip():
            continue

        linked = False
        for vin, case in vin_map.items():
            if vin in text:
                safe_copy(pdf, case["folder"], log)
                doc_type = classify_doc(pdf.name)
                if doc_type == "ACTONOTARIAL" or "ACTONOTARIAL" in text.replace(" ", ""):
                    case["docs"]["ACTONOTARIAL"] = case["folder"] / pdf.name
                linked = True
                log(f"Archivo asociado por chasis: {pdf.name} -> {case['folder'].name}")
                break

        if not linked:
            log(f"No se pudo asociar por chasis: {pdf.name}")


def scan_case_folder(case_folder: Path) -> dict:
    docs = {}
    for pdf in case_folder.glob("*.pdf"):
        doc_type = classify_doc(pdf.name)
        if doc_type and doc_type not in docs:
            docs[doc_type] = pdf
    return docs


def append_with_spacing(merger: PdfMerger, pdf_path: Path, spacer: Path, log):
    if not pdf_path or not pdf_path.exists():
        return

    merger.append(str(pdf_path))
    pages = count_pages(pdf_path)
    log(f"Agregado a impresión: {pdf_path.name} ({pages} páginas)")

    if pages % 2 == 1 and spacer.exists():
        merger.append(str(spacer))
        log("Se agregó ESPACIADO.pdf por cantidad impar de páginas")


def build_print_pdf(case: dict, data_dir: Path, log):
    biometric = data_dir / "BIOMETRICO.pdf"
    spacer = data_dir / "ESPACIADO.pdf"

    if not biometric.exists():
        log("Falta DATOS/BIOMETRICO.pdf")
    if not spacer.exists():
        log("Falta DATOS/ESPACIADO.pdf")

    folder = case["folder"]
    docs = scan_case_folder(folder)
    output = folder / f"{folder.name} - IMPRESION.pdf"
    merger = PdfMerger()

    try:
        for doc_type in ["CLEV", "CRES", "RFCT", "ACTONOTARIAL"]:
            if doc_type in docs:
                append_with_spacing(merger, docs[doc_type], spacer, log)

        if INCLUDE_SARF and "SARF" in docs:
            append_with_spacing(merger, docs["SARF"], spacer, log)

        if biometric.exists():
            append_with_spacing(merger, biometric, spacer, log)

        merger.write(str(output))
        merger.close()
        log(f"PDF final generado: {output.name}")

    except Exception:
        merger.close()
        raise


def run_process(base_dir: Path, log):
    data_dir = get_data_dir()
    cases = build_cases(base_dir, log)
    link_untagged_docs(base_dir, cases, log)

    for case in cases.values():
        build_print_pdf(case, data_dir, log)

    log("Procesamiento finalizado.")