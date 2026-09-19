from __future__ import annotations

import re
import ssl
import urllib.request
from pathlib import Path

from docx import Document


DOCX = Path(r"C:\Project DW ETL\docs\jurnal_sisfokom\Jurnal_ETL_Data_Mart_ERP_Forecasting_MA_ES_Sovia_Wahyuningtyas.docx")
OUT = Path(r"C:\Project DW ETL\docs\jurnal_sisfokom\validasi_referensi_forecasting.txt")


def check_url(url: str) -> tuple[str, str]:
    ctx = ssl.create_default_context()
    headers = {"User-Agent": "Mozilla/5.0"}
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, headers=headers, method=method)
            with urllib.request.urlopen(req, timeout=15, context=ctx) as response:
                return str(response.status), response.geturl()
        except Exception as exc:
            last = f"{type(exc).__name__}: {str(exc)[:120]}"
    return "ERROR", last


def main() -> None:
    doc = Document(str(DOCX))
    refs = [p.text.strip() for p in doc.paragraphs if p.text.strip().startswith("[")]
    lines = []
    for idx, ref in enumerate(refs, 1):
        urls = re.findall(r"https?://\S+", ref)
        url = urls[0] if urls else "-"
        status, final = check_url(url) if url != "-" else ("NO_URL", "-")
        lines.append(f"{idx:02d}\t{status}\t{url}\t{final}")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(OUT)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
