from __future__ import annotations

import json
import math
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception as exc:  # pragma: no cover
    raise SystemExit(f"Pillow is required to build diagrams: {exc}")


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path(r"C:\Users\HP\Pictures\Template Jurnal Sisfokom 2020 (1).docx")
OUT_DIR = ROOT / "docs" / "jurnal_sisfokom"
OUT_DOCX = OUT_DIR / "Jurnal_ETL_Data_Mart_ERP_Forecasting_MA_ES_Sovia_Wahyuningtyas.docx"
SNAPSHOT = ROOT / "docs" / "dashboard_snapshot.json"


TITLE = (
    "Implementasi ETL dan Data Mart ERP Project Management untuk Analisis Tren Biaya "
    "Menggunakan Forecasting Moving Average dan Exponential Smoothing pada PostgreSQL"
)


REFERENCES = [
    ("M. J. Mazlan, N. M. Sharef, A. A. Mutlag, S. N. A. M. Noor, and M. A. Al-Garadi, "
     "\"Towards a conceptual framework for data management in business intelligence,\" "
     "Information, vol. 14, no. 10, 547, 2023. https://www.mdpi.com/2078-2489/14/10/547"),
    ("S. Bimonte, E. Gallinucci, P. Marcel, and S. Rizzi, \"Logical design of multi-model data "
     "warehouses,\" Knowledge and Information Systems, vol. 65, pp. 1067-1103, 2023. "
     "https://doi.org/10.1007/s10115-022-01788-0"),
    ("N. Silva, J. Barros, M. Y. Santos, C. Costa, P. Cortez, M. S. Carvalho, and J. N. C. "
     "Goncalves, \"Advancing logistics 4.0 with the implementation of a big data warehouse: "
     "A demonstration case for the automotive industry,\" Electronics, vol. 10, no. 18, 2221, "
     "2021. https://www.mdpi.com/2079-9292/10/18/2221"),
    ("M. Kricke, S. Heinzl, J. Hartmann, M. Prokosch, and H. U. Prokosch, \"Tracking provenance "
     "in clinical data warehouses for quality management,\" International Journal of Medical "
     "Informatics, vol. 193, 105690, 2025. https://doi.org/10.1016/j.ijmedinf.2024.105690"),
    ("N. Jahnke and B. Otto, \"Data catalogs in the enterprise: Applications and integration,\" "
     "Datenbank-Spektrum, vol. 23, pp. 89-96, 2023. https://doi.org/10.1007/s13222-023-00445-2"),
    ("D. Taniar and W. Rahayu, Data Warehousing and Analytics: Fueling the Data Engine. "
     "Springer, 2022. https://doi.org/10.1007/978-3-030-81979-8"),
    ("H. Mallek, F. Ghozzi, and F. Gargouri, \"Conceptual modeling of big data extraction phase,\" "
     "Human Systems Management, 2023. https://journals.sagepub.com/doi/10.3233/HIS-230008"),
    ("S. N. Ismael and O. Mohd, \"Beyond dashboard: How AI shaping business intelligence,\" "
     "International Journal of Academic Research in Business and Social Sciences, vol. 15, no. 10, "
     "2025. https://kwpublications.com/papers/detail/IJARBSS/19157/Beyond-Dashboard-How-Ai-Shaping-Business-Intelligence"),
    ("L. G. Zegarra Chamorro and A. G. Ormeno Audante, \"Dashboards en SAP Business Intelligence "
     "para la toma de decisiones en la industria automotriz: Una revision sistematica,\" "
     "Epistemia Revista Cientifica, vol. 9, e2863, 2025. https://doi.org/10.26495/erc.2863"),
    ("A. Alkhanifer and A. A. AlZubi, \"Big data-based query optimization for business intelligence,\" "
     "Journal of Organizational and End User Computing, 2025. https://journals.sagepub.com/doi/10.1177/1088467X251331665"),
    ("C. Burnay, M. Lega, and S. Bouraga, \"Business intelligence and cognitive loads: Proposition "
     "of a dashboard adoption model,\" Data & Knowledge Engineering, vol. 152, 102310, 2024. "
     "https://doi.org/10.1016/j.datak.2024.102310"),
    ("P. Eichmann, D. Salas, and D. Florescu, \"Lightweight materialization for fast dashboards over "
     "joins,\" arXiv, 2023. https://arxiv.org/abs/2308.12480"),
    ("A. Abouzid, A. Hassanein, and A. Shaheen, \"Time series-based project cost forecasting "
     "framework,\" Procedia Computer Science, vol. 239, pp. 105-113, 2024. "
     "https://www.sciencedirect.com/science/article/pii/S1877050924013954"),
    ("M. M. Draz, O. Emam, and S. Azzam, \"Software cost estimation prediction using a "
     "convolutional neural network and particle swarm optimization algorithm,\" Scientific Reports, "
     "vol. 14, 13129, 2024. https://www.nature.com/articles/s41598-024-63025-8"),
    ("X. Li, J. Wu, and Y. Chen, \"Construction project cost prediction method based on improved "
     "BiLSTM,\" Applied Sciences, vol. 14, no. 3, 978, 2024. https://www.mdpi.com/2076-3417/14/3/978"),
    ("A. Alzahrani and A. A. Alahmadi, \"Enhancing project performance forecasting using machine "
     "learning techniques,\" arXiv, 2024. https://arxiv.org/abs/2411.17914"),
    ("C. Rostami, \"Stochastic earned duration analysis for project schedule management,\" arXiv, "
     "2024. https://arxiv.org/abs/2406.01614"),
    ("R. J. Hyndman and G. Athanasopoulos, Forecasting: Principles and Practice, 3rd ed. OTexts, "
     "2021. https://otexts.com/fpp3/"),
    ("S. L. Wickramasuriya, R. J. Hyndman, and G. Athanasopoulos, \"Optimal hierarchical EWMA "
     "forecasting,\" International Journal of Forecasting, 2023. https://doi.org/10.1016/j.ijforecast.2022.12.008"),
    ("M. A. Woo, S. Liu, and S. H. Hong, \"ETSformer: Exponential smoothing transformers for "
     "time-series forecasting,\" arXiv, 2022. https://arxiv.org/abs/2202.01381"),
    ("A. Rosyid and G. Prasetiyo, \"Analisa nilai akurasi metode single exponential smoothing untuk "
     "peramalan permintaan produk low aromatic white spirit,\" Jurnal Kompetensi Ilmu Sosial, "
     "vol. 2, no. 2, pp. 41-54, 2024. https://doi.org/10.29138/jkis.v2i2.40"),
    ("E. S. D. Gulo, T. H. S. Hulu, S. M. Kakisina, and M. S. D. Mendrofa, \"Analisis peramalan "
     "persediaan barang menggunakan metode moving average dan exponential smoothing pada CV. Sanjaya "
     "Bangun Pratama,\" Jurnal Ekonomi Bisnis, Manajemen dan Akuntansi, vol. 4, no. 3, pp. 1703-1716, "
     "2024. https://doi.org/10.47709/jebma.v4i3.4788"),
    ("\"Peramalan jumlah ekspor batubara negara Tiongkok menggunakan metode double moving average "
     "dan double exponential smoothing,\" JIIP - Jurnal Ilmiah Ilmu Pendidikan, vol. 7, no. 7, "
     "pp. 7329-7335, 2024. https://doi.org/10.54371/jiip.v7i7.5350"),
    ("A. D. Ardianto, M. Jufriyanto, and A. W. Rizqi, \"Forecasting moving average dan exponential "
     "smoothing di Usaha Erina, Payakumbuh,\" Jurnal Riset Teknik Industri, 2024. "
     "https://journals.unisba.ac.id/index.php/JRTI/article/view/4752"),
    ("The PostgreSQL Global Development Group, \"PostgreSQL 18 Documentation,\" 2026. "
     "https://www.postgresql.org/docs/18/"),
]


def load_snapshot() -> dict:
    if SNAPSHOT.exists():
        with SNAPSHOT.open("r", encoding="utf-8-sig") as f:
            return json.load(f)
    return {
        "kpi": {
            "total_proyek": "55",
            "total_karyawan_aktif": "149",
            "total_tugas": "274",
            "total_timesheet": "5000",
            "total_jam_kerja": "37441.43",
            "total_biaya_aktual": "9329581430.00",
            "pct_budget_terpakai": "10.88",
        },
        "forecasting": {
            "bestModel": "Exponential Smoothing",
            "nextForecast": 776102823,
            "comparison": [
                {"model": "Exponential Smoothing", "mae": 33829522.78576763, "mape": 4.435469136392141},
                {"model": "Moving Average", "mae": 41336877.121212125, "mape": 5.3901786267433955},
            ],
        },
    }


def clear_document(doc: Document) -> None:
    body = doc._body._element
    for child in list(body):
        if child.tag == qn("w:sectPr"):
            continue
        body.remove(child)


def set_margins(section) -> None:
    section.top_margin = Cm(1.9)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(1.3)
    section.right_margin = Cm(1.3)


def set_columns(section, num: int) -> None:
    sect_pr = section._sectPr
    cols = sect_pr.xpath("./w:cols")
    if cols:
        cols = cols[0]
    else:
        cols = OxmlElement("w:cols")
        sect_pr.append(cols)
    cols.set(qn("w:num"), str(num))
    cols.set(qn("w:space"), "720")


def set_run(run, size=9, bold=False, italic=False, color=None, font="Times New Roman") -> None:
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def p(doc, text="", style=None, align=None, size=9.5, bold=False, italic=False, before=0, after=4):
    para = doc.add_paragraph(style=style)
    para.paragraph_format.space_before = Pt(before)
    para.paragraph_format.space_after = Pt(after)
    para.paragraph_format.line_spacing = 1.08
    if align is not None:
        para.alignment = align
    if text:
        run = para.add_run(text)
        set_run(run, size=size, bold=bold, italic=italic)
    return para


def heading(doc, text: str, level: int = 1):
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(8 if level == 1 else 5)
    para.paragraph_format.space_after = Pt(3)
    run = para.add_run(text)
    set_run(run, size=10.5 if level == 1 else 9.7, bold=True)
    return para


def equation(doc, text: str, number: str):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(3)
    para.paragraph_format.space_after = Pt(3)
    run = para.add_run(text)
    set_run(run, size=9.5, font="Cambria Math")
    run2 = para.add_run(f"     ({number})")
    set_run(run2, size=9)


def caption(doc, text: str):
    return p(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, size=8, italic=True, after=5)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        rr = hdr[i].paragraphs[0].add_run(h)
        set_run(rr, size=7.9, bold=True)
        hdr[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            rr = cells[i].paragraphs[0].add_run(str(val))
            set_run(rr, size=7.8)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if widths:
        for row in table.rows:
            for cell, width in zip(row.cells, widths):
                cell.width = Cm(width)
    p(doc, "", after=2)
    return table


def font_path():
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\times.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    return None


def make_diagram(path: Path, title: str, boxes, edges, size=(1700, 950)):
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(img)
    fp = font_path()
    title_font = ImageFont.truetype(fp, 44) if fp else ImageFont.load_default()
    box_font = ImageFont.truetype(fp, 28) if fp else ImageFont.load_default()
    small_font = ImageFont.truetype(fp, 22) if fp else ImageFont.load_default()
    draw.text((size[0] // 2, 38), title, fill=(20, 35, 55), anchor="ma", font=title_font)

    for a, b in edges:
        x1, y1, w1, h1 = boxes[a]["xy"]
        x2, y2, w2, h2 = boxes[b]["xy"]
        start = (x1 + w1, y1 + h1 // 2)
        end = (x2, y2 + h2 // 2)
        draw.line([start, end], fill=(70, 85, 105), width=4)
        ang = math.atan2(end[1] - start[1], end[0] - start[0])
        ah = 18
        pts = [
            end,
            (end[0] - ah * math.cos(ang - 0.45), end[1] - ah * math.sin(ang - 0.45)),
            (end[0] - ah * math.cos(ang + 0.45), end[1] - ah * math.sin(ang + 0.45)),
        ]
        draw.polygon(pts, fill=(70, 85, 105))

    for key, item in boxes.items():
        x, y, w, h = item["xy"]
        fill = item.get("fill", (232, 240, 250))
        draw.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=fill, outline=(45, 75, 110), width=3)
        lines = item["text"].split("\n")
        total_h = len(lines) * 33
        yy = y + (h - total_h) / 2
        for line in lines:
            draw.text((x + w / 2, yy), line, fill=(15, 30, 50), anchor="ma", font=box_font if len(line) < 24 else small_font)
            yy += 33

    img.save(path)


def make_figures() -> tuple[Path, Path, Path]:
    fig1 = OUT_DIR / "forecasting_blok_diagram_penelitian.png"
    boxes1 = {
        "oltp": {"xy": (80, 220, 260, 130), "text": "PostgreSQL OLTP\nERP Project"},
        "extract": {"xy": (430, 220, 230, 130), "text": "Extract\nSQL Query"},
        "transform": {"xy": (750, 220, 260, 130), "text": "Transform\nCleaning & Rules"},
        "load": {"xy": (1100, 220, 230, 130), "text": "Load\nData Mart"},
        "views": {"xy": (1100, 500, 230, 130), "text": "Views\nAnalytic Layer", "fill": (240, 247, 231)},
        "api": {"xy": (750, 500, 260, 130), "text": "Node.js API\nForecasting MA/ES", "fill": (240, 247, 231)},
        "dash": {"xy": (430, 500, 230, 130), "text": "Next.js\nDashboard", "fill": (240, 247, 231)},
    }
    edges1 = [("oltp", "extract"), ("extract", "transform"), ("transform", "load"), ("load", "views"), ("views", "api"), ("api", "dash")]
    make_diagram(fig1, "Blok Diagram Penelitian", boxes1, edges1)

    fig2 = OUT_DIR / "forecasting_star_schema.png"
    boxes2 = {
        "fact": {"xy": (650, 370, 360, 170), "text": "fact_project_cost\nhours_worked\nactual_cost\nbudget_used"},
        "date": {"xy": (90, 150, 300, 120), "text": "dim_date\nmonth, quarter, year"},
        "project": {"xy": (90, 610, 300, 120), "text": "dim_project\nstatus, client, PM"},
        "employee": {"xy": (1260, 150, 300, 120), "text": "dim_employee\ndepartment, role"},
        "task": {"xy": (1260, 610, 300, 120), "text": "dim_task\nstatus, priority"},
    }
    edges2 = [("date", "fact"), ("project", "fact"), ("employee", "fact"), ("task", "fact")]
    make_diagram(fig2, "Desain Data Mart Star Schema", boxes2, edges2)

    fig3 = OUT_DIR / "forecasting_workflow_ma_es.png"
    boxes3 = {
        "series": {"xy": (80, 310, 310, 130), "text": "Monthly Cost\nY_t"},
        "ma": {"xy": (500, 180, 300, 120), "text": "Moving Average\nwindow = 3"},
        "es": {"xy": (500, 460, 300, 120), "text": "Exp. Smoothing\nalpha = 0.4"},
        "eval": {"xy": (930, 310, 300, 130), "text": "Evaluation\nMAE & MAPE"},
        "best": {"xy": (1340, 310, 300, 130), "text": "Best Model\nLowest Error"},
    }
    edges3 = [("series", "ma"), ("series", "es"), ("ma", "eval"), ("es", "eval"), ("eval", "best")]
    make_diagram(fig3, "Alur Pemilihan Model Forecasting", boxes3, edges3)
    return fig1, fig2, fig3


def fmt_money(x) -> str:
    try:
        return f"Rp {float(x):,.0f}".replace(",", ".")
    except Exception:
        return str(x)


def build() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = load_snapshot()
    kpi = data["kpi"]
    forecasting = data["forecasting"]
    comp = forecasting["comparison"]
    best = forecasting.get("bestModel", comp[0]["model"])
    best_row = next((r for r in comp if r["model"] == best), comp[0])
    figs = make_figures()

    doc = Document(str(TEMPLATE))
    clear_document(doc)
    for s in doc.sections:
        set_margins(s)
        set_columns(s, 1)

    title_p = p(doc, TITLE, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True, after=8)
    title_p.paragraph_format.line_spacing = 1.05
    p(doc, "Sovia Wahyuningtyas", align=WD_ALIGN_PARAGRAPH.CENTER, size=10, bold=True, after=2)
    p(doc, "Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia", align=WD_ALIGN_PARAGRAPH.CENTER, size=9, after=1)
    p(doc, "soviawahyuningtyas@ds.student.pens.ac.id", align=WD_ALIGN_PARAGRAPH.CENTER, size=9, after=10)

    p(doc, "Abstract--Enterprise Resource Planning (ERP) project management data contains operational records "
           "related to clients, departments, employees, projects, tasks, assignments, and timesheets. Direct analysis "
           "over normalized OLTP tables is less efficient for dashboard consumption because analytical questions require "
           "aggregated cost and workload metrics. This study implements an ETL pipeline and a PostgreSQL-based data mart "
           "to support project cost trend analysis. The analytical layer is exposed through SQL views and a Node.js "
           "microservice API, while the dashboard is implemented using Next.js and Chart.js. Forecasting is performed "
           "using Moving Average and Exponential Smoothing on monthly actual cost data. Both models are evaluated using "
           "MAE and MAPE, and the best model is selected automatically based on the smallest error. The implementation "
           f"processed {kpi['total_timesheet']} timesheet records, {kpi['total_proyek']} projects, and "
           f"{kpi['total_karyawan_aktif']} active employees. The best forecasting model in the dashboard snapshot is "
           f"{best} with MAE {float(best_row['mae']):,.2f} and MAPE {float(best_row['mape']):.2f}%.",
      size=8.7, after=4)
    p(doc, "Keywords--ETL; Data Mart; PostgreSQL; ERP Project Management; Moving Average; Exponential Smoothing; "
           "MAE; MAPE; Business Intelligence", size=8.7, italic=True, after=8)

    p(doc, "Abstrak--Data ERP Project Management menyimpan catatan operasional terkait client, department, employee, "
           "project, task, assignment, dan timesheet. Analisis langsung pada tabel OLTP yang ternormalisasi kurang "
           "efisien untuk kebutuhan dashboard karena pertanyaan analitik membutuhkan metrik biaya dan beban kerja yang "
           "telah diagregasi. Penelitian ini mengimplementasikan pipeline ETL dan data mart berbasis PostgreSQL untuk "
           "mendukung analisis tren biaya proyek. Lapisan analitik disediakan melalui SQL view dan microservice API "
           "Node.js, sedangkan dashboard dibuat menggunakan Next.js dan Chart.js. Forecasting dilakukan dengan metode "
           "Moving Average dan Exponential Smoothing pada data biaya aktual bulanan. Kedua model dievaluasi menggunakan "
           "MAE dan MAPE, kemudian model terbaik dipilih otomatis berdasarkan error terkecil. Implementasi memproses "
           f"{kpi['total_timesheet']} record timesheet, {kpi['total_proyek']} proyek, dan "
           f"{kpi['total_karyawan_aktif']} karyawan aktif. Pada snapshot dashboard, model terbaik adalah {best} "
           f"dengan MAE {float(best_row['mae']):,.2f} dan MAPE {float(best_row['mape']):.2f}%.",
      size=8.7, after=4)
    p(doc, "Kata Kunci--ETL; Data Mart; PostgreSQL; ERP Project Management; Moving Average; Exponential Smoothing; "
           "MAE; MAPE; Business Intelligence", size=8.7, italic=True, after=6)

    body_section = doc.add_section(WD_SECTION.CONTINUOUS)
    set_margins(body_section)
    set_columns(body_section, 2)

    heading(doc, "I. PENDAHULUAN")
    for text in [
        "Transformasi digital mendorong organisasi menggunakan sistem ERP untuk mengintegrasikan proses bisnis, "
        "termasuk manajemen proyek, pengelolaan karyawan, pencatatan task, dan pencatatan jam kerja. Dalam konteks "
        "project management, transaksi timesheet dan task menghasilkan data historis yang penting untuk memantau "
        "realisasi biaya, efektivitas sumber daya, serta potensi pembengkakan anggaran. Akan tetapi, tabel OLTP yang "
        "dirancang untuk transaksi harian sering kali tidak langsung sesuai untuk kebutuhan analitik karena struktur "
        "relasionalnya tersebar ke banyak entitas dan membutuhkan join berulang.",
        "Data warehouse dan data mart memberikan pendekatan yang lebih sesuai untuk kebutuhan Business Intelligence "
        "(BI). Literatur terbaru menekankan bahwa BI membutuhkan lapisan data yang bersih, terintegrasi, dan mudah "
        "dikonsumsi agar dashboard tidak membebani sistem operasional [1], [2]. Data mart berbasis star schema juga "
        "sering dipilih karena memisahkan tabel fakta dan dimensi sehingga agregasi biaya, jam kerja, status task, dan "
        "atribut proyek dapat dibaca dengan lebih cepat [3], [6].",
        "Selain agregasi historis, manajemen proyek membutuhkan kemampuan membaca kecenderungan biaya periode "
        "berikutnya. Forecasting menjadi relevan karena biaya aktual proyek bersifat time-series: nilai bulan berjalan "
        "dipengaruhi oleh intensitas timesheet, jumlah task aktif, tarif karyawan, dan progress pekerjaan. Penelitian "
        "terkini menunjukkan bahwa peramalan biaya proyek dan performa proyek semakin banyak dikaitkan dengan data "
        "historis, dashboard, dan pemilihan model berdasarkan error [13]-[17].",
        "Penelitian ini menggunakan dua metode forecasting yang sederhana, transparan, dan sesuai untuk demo akademik, "
        "yaitu Moving Average (MA) dan Exponential Smoothing (ES). "
        "Moving Average digunakan sebagai baseline yang merata-ratakan beberapa periode terakhir, sedangkan Exponential "
        "Smoothing memberi bobot lebih besar pada data terbaru. Keduanya dievaluasi menggunakan Mean Absolute Error "
        "(MAE) dan Mean Absolute Percentage Error (MAPE), lalu sistem memilih model terbaik secara otomatis. Kontribusi "
        "penelitian ini adalah integrasi ETL, data mart PostgreSQL, SQL view, microservice API, dashboard Next.js, dan "
        "forecasting biaya proyek dalam satu alur implementasi yang dapat didemonstrasikan.",
        "Permasalahan utama yang dijawab dalam penelitian ini meliputi tiga aspek. Pertama, bagaimana membentuk data "
        "operasional ERP yang semula tersebar menjadi data mart yang siap dibaca dashboard. Kedua, bagaimana memastikan "
        "angka biaya aktual, jam kerja, dan status task tetap konsisten setelah proses transformasi. Ketiga, bagaimana "
        "menyediakan model peramalan yang mudah dijelaskan, dapat dibandingkan secara kuantitatif, dan relevan untuk "
        "mendukung keputusan manajemen proyek. Dengan demikian, penelitian tidak hanya berfokus pada pembuatan tampilan "
        "dashboard, tetapi juga pada kesiapan data dan alasan pemilihan metode analitik.",
        "Batasan penelitian ditetapkan agar implementasi tetap fokus. Forecasting dilakukan pada agregasi biaya bulanan, "
        "bukan pada setiap proyek secara individual. Pendekatan ini dipilih karena data timesheet dalam penelitian "
        "digunakan untuk membaca kecenderungan umum biaya portofolio proyek. Selain itu, model yang digunakan adalah "
        "metode statistik dasar agar proses perhitungan dapat dijelaskan secara transparan pada saat demo UAS. Model "
        "yang lebih kompleks seperti ARIMA, Holt-Winters, atau machine learning dapat menjadi pengembangan lanjutan "
        "apabila histori data lebih panjang dan pola musiman telah teridentifikasi.",
        "Dari sisi manfaat, dashboard yang dibangun dapat digunakan untuk membaca kondisi biaya proyek secara cepat. "
        "KPI cards memberikan ringkasan portofolio, line chart memperlihatkan tren biaya dan forecast, bar chart "
        "membantu membandingkan budget, doughnut chart menunjukkan komposisi status task, bubble chart mengungkap "
        "utilisasi karyawan, sedangkan blocked task list memberi daftar masalah yang dapat segera ditindaklanjuti. "
        "Kombinasi visual tersebut dipilih agar dosen atau pengguna bisnis dapat melihat hubungan antara data ETL, "
        "view database, forecasting, dan insight manajerial dalam satu dashboard."
    ]:
        p(doc, text)

    heading(doc, "II. METODOLOGI")
    heading(doc, "A. Desain Penelitian", 2)
    p(doc, "Penelitian menggunakan pendekatan rekayasa data terapan. Data operasional ERP diekstraksi dari schema "
           "OLTP PostgreSQL, ditransformasi menjadi metrik analitik, dimuat ke data mart, lalu dikonsumsi oleh "
           "microservice API dan dashboard. Model forecasting dijalankan pada layer API agar backend perhitungan dan "
           "frontend visualisasi tetap terpisah.")
    doc.add_picture(str(figs[0]), width=Inches(3.0))
    caption(doc, "Gambar 1. Blok diagram penelitian ETL, Data Mart, API forecasting, dan dashboard.")

    heading(doc, "B. Sumber Data dan Lingkungan Implementasi", 2)
    p(doc, "Sumber data berasal dari database PostgreSQL 18 dengan nama erp_project_oltp_new. Entitas OLTP mengacu "
           "pada ERD ERP Project Management, yaitu department, employee, client, project, project_assignment, task, "
           "dan timesheet. Implementasi menggunakan PostgreSQL sebagai penyimpanan, SQL view sebagai analytical layer, "
           "Node.js sebagai microservice API, Next.js sebagai frontend, Chart.js sebagai library grafik, dan CSS custom "
           "untuk mode terang serta dark mode.")

    heading(doc, "C. Proses ETL", 2)
    p(doc, "Tahap Extract mengambil data project, employee, task, dan timesheet. Tahap Transform melakukan validasi "
           "foreign key, normalisasi status task, perhitungan biaya aktual, pengelompokan bulan, serta pembuatan "
           "atribut analitik seperti status budget dan kategori risiko blocked task. Tahap Load memuat hasil "
           "transformasi ke dimensi dan tabel fakta. Setelah proses load, view digunakan sebagai kontrak data agar "
           "dashboard membaca hasil analitik secara konsisten tanpa melakukan join kompleks di frontend.")
    p(doc, "Validasi dilakukan pada setiap tahapan ETL. Pada tahap ekstraksi, jumlah record sumber dibandingkan dengan "
           "jumlah record yang masuk ke staging. Pada tahap transformasi, data diperiksa agar tidak ada nilai jam kerja "
           "negatif, task tanpa project, employee tanpa department, dan project tanpa client. Pada tahap loading, "
           "dimensi dimuat terlebih dahulu sebelum tabel fakta agar foreign key dapat dipenuhi. Validasi ini penting "
           "karena kesalahan kecil pada tabel timesheet dapat memengaruhi total biaya aktual dan nilai forecast.")
    p(doc, "Transformasi biaya aktual mengikuti prinsip bahwa biaya proyek berasal dari aktivitas kerja. Setiap record "
           "timesheet menyimpan jam kerja, lalu jam tersebut dikalikan dengan tarif karyawan atau nilai biaya yang "
           "telah ditentukan pada data operasional. Hasil transformasi kemudian diagregasi berdasarkan bulan untuk "
           "membentuk deret waktu. Dengan cara ini, forecasting tidak membaca data mentah yang terlalu granular, "
           "melainkan membaca pola biaya bulanan yang lebih stabil.")

    heading(doc, "D. Desain Data Mart", 2)
    p(doc, "Data mart dirancang menggunakan star schema. Tabel fakta menyimpan metrik kuantitatif seperti jam kerja, "
           "biaya aktual, dan penggunaan budget. Dimensi menyimpan konteks analisis seperti waktu, proyek, karyawan, "
           "task, client, dan department. Desain ini dipilih karena sesuai untuk analisis periodik, perbandingan antar "
           "proyek, dan drill-down berdasarkan dimensi organisasi.")
    doc.add_picture(str(figs[1]), width=Inches(3.0))
    caption(doc, "Gambar 2. Desain Data Mart berbasis star schema untuk analisis biaya proyek.")

    add_table(
        doc,
        ["Komponen", "Isi", "Fungsi Analitik"],
        [
            ["dim_date", "tanggal, bulan, kuartal, tahun", "Membentuk time-series biaya bulanan"],
            ["dim_project", "nama proyek, client, manager, budget", "Membandingkan realisasi biaya dan anggaran"],
            ["dim_employee", "nama, departemen, job title", "Menganalisis utilisasi dan kontribusi biaya"],
            ["dim_task", "status, priority, project", "Mengukur progress dan risiko blocked task"],
            ["fact_project_cost", "hours_worked, actual_cost", "Menyimpan metrik inti biaya dan jam kerja"],
        ],
        widths=[1.8, 2.3, 2.8],
    )
    caption(doc, "Tabel 1. Komponen utama data mart.")

    heading(doc, "E. View Analitik yang Digunakan", 2)
    p(doc, "View digunakan untuk menyederhanakan akses dashboard. Dengan view, perubahan join atau formula dapat "
           "dikelola di database/backend tanpa mengubah seluruh komponen frontend.")
    add_table(
        doc,
        ["View/API Data", "Variabel Utama", "Visualisasi"],
        [
            ["vw_dashboard_kpi", "total proyek, total karyawan, total jam, biaya aktual", "KPI cards"],
            ["vw_monthly_cost_trend", "periode_bulan, total_biaya", "Line chart aktual vs forecast"],
            ["vw_task_status_summary", "status_tugas, jumlah_tugas, total_jam", "Doughnut status task"],
            ["vw_project_budget_usage", "nama_proyek, budget, total_biaya", "Horizontal bar budget"],
            ["vw_employee_utilization", "jumlah_tugas, total_jam, total_biaya", "Bubble chart utilisasi"],
            ["vw_blocked_task_detail", "task, project, assigned_to, jam_terhambat", "Blocked task list"],
        ],
        widths=[2.1, 2.7, 2.1],
    )
    caption(doc, "Tabel 2. View dan data yang dikonsumsi dashboard.")
    p(doc, "Flow pipeline dashboard dimulai dari PostgreSQL sebagai sumber data, dilanjutkan SQL view sebagai lapisan "
           "agregasi, kemudian Node.js API sebagai service yang mengambil data, menghitung forecasting, dan mengirim "
           "JSON ke frontend. Frontend Next.js tidak melakukan perhitungan utama; frontend hanya mengatur state, mode "
           "tampilan, slider/sidebar, dan komponen Chart.js. Pemisahan ini membuat sistem lebih mudah dijelaskan: "
           "database bertanggung jawab pada data, API bertanggung jawab pada logika analitik, dan frontend bertanggung "
           "jawab pada pengalaman pengguna.")
    p(doc, "Pemilihan microservice juga membantu ketika dosen meminta perubahan view atau penambahan grafik saat demo. "
           "View baru dapat dibuat di PostgreSQL, endpoint API dapat ditambah untuk mengambil hasil view tersebut, "
           "lalu frontend cukup menambahkan chart atau tabel baru. Alur ini lebih terstruktur dibandingkan menaruh "
           "query SQL, perhitungan forecasting, dan rendering grafik dalam satu file frontend.")

    heading(doc, "F. Forecasting Moving Average dan Exponential Smoothing", 2)
    p(doc, "Data forecasting dibentuk dari total biaya aktual per bulan. Jika Y_t menyatakan biaya aktual pada bulan "
           "ke-t dan F_t menyatakan nilai forecast, maka Moving Average menghitung rata-rata beberapa periode terakhir. "
           "Dalam implementasi dashboard digunakan window tiga periode agar grafik tetap mudah dijelaskan saat demo.")
    equation(doc, "MA_t = (Y_(t-1) + Y_(t-2) + ... + Y_(t-k)) / k", "1")
    p(doc, "Exponential Smoothing menggunakan parameter alpha untuk mengatur bobot data terbaru. Semakin besar alpha, "
           "semakin responsif model terhadap perubahan biaya bulan terakhir.")
    equation(doc, "F_(t+1) = alpha * Y_t + (1 - alpha) * F_t", "2")
    p(doc, "Evaluasi model dilakukan menggunakan MAE dan MAPE. MAE menunjukkan rata-rata selisih absolut dalam satuan "
           "rupiah, sedangkan MAPE menunjukkan rata-rata persentase error terhadap biaya aktual.")
    equation(doc, "MAE = (1 / n) * SUM |Y_t - F_t|", "3")
    equation(doc, "MAPE = (100 / n) * SUM |(Y_t - F_t) / Y_t|", "4")
    p(doc, "Model terbaik dipilih otomatis dengan aturan error terkecil. Prioritas pertama adalah MAE karena langsung "
           "mengukur besarnya kesalahan biaya dalam rupiah. Jika MAE sama atau sangat dekat, MAPE digunakan sebagai "
           "pembanding persentase.")
    equation(doc, "BestModel = arg min(Model_i) [MAE_i, MAPE_i]", "5")
    doc.add_picture(str(figs[2]), width=Inches(3.0))
    caption(doc, "Gambar 3. Alur pemilihan model terbaik MA dan ES berdasarkan MAE dan MAPE.")
    p(doc, "Pada implementasi backend, nilai forecast dari MA dan ES dibuat dalam array yang sejajar dengan label bulan. "
           "Nilai forecast awal dapat bernilai kosong karena model membutuhkan data historis. Setelah forecast kedua "
           "metode terbentuk, sistem menghitung selisih absolut antara aktual dan forecast pada periode yang memiliki "
           "data pembanding. Nilai error tersebut kemudian dirata-ratakan menjadi MAE dan MAPE. Model dengan error "
           "terkecil menjadi garis forecast utama pada dashboard, sedangkan model lain tetap ditampilkan pada tabel "
           "perbandingan agar proses pemilihan model transparan.")

    heading(doc, "III. HASIL DAN PEMBAHASAN")
    heading(doc, "A. Hasil Implementasi ETL dan Data Mart", 2)
    p(doc, f"Pipeline ETL berhasil menyiapkan data dashboard dari {kpi['total_timesheet']} record timesheet, "
           f"{kpi['total_proyek']} proyek, {kpi['total_tugas']} task, dan {kpi['total_karyawan_aktif']} karyawan aktif. "
           f"Total jam kerja aktual yang tercatat adalah {float(kpi['total_jam_kerja']):,.2f} jam dengan total biaya "
           f"aktual sebesar {fmt_money(kpi['total_biaya_aktual'])}. Persentase budget terpakai sebesar "
           f"{float(kpi['pct_budget_terpakai']):.2f}% menunjukkan bahwa data mart dapat memberikan ringkasan biaya "
           "lintas proyek secara langsung.")
    add_table(
        doc,
        ["Metrik", "Nilai"],
        [
            ["Total proyek", kpi["total_proyek"]],
            ["Karyawan aktif", kpi["total_karyawan_aktif"]],
            ["Total task", kpi["total_tugas"]],
            ["Record timesheet", kpi["total_timesheet"]],
            ["Total jam kerja", f"{float(kpi['total_jam_kerja']):,.2f} jam"],
            ["Total biaya aktual", fmt_money(kpi["total_biaya_aktual"])],
            ["Budget terpakai", f"{float(kpi['pct_budget_terpakai']):.2f}%"],
        ],
        widths=[3.2, 3.2],
    )
    caption(doc, "Tabel 3. Ringkasan hasil load data mart.")
    p(doc, "Angka pada Tabel 3 menunjukkan bahwa data mart telah siap digunakan untuk analisis portofolio proyek. Total "
           "jam kerja dan biaya aktual berasal dari fact table, sedangkan total proyek, task, dan karyawan aktif "
           "berasal dari dimensi yang telah dibersihkan. Nilai budget terpakai tidak hanya menunjukkan pengeluaran, "
           "tetapi juga memberi sinyal apakah suatu portofolio masih berada dalam batas wajar. Jika persentase budget "
           "mendekati batas tertentu, pengguna dapat melihat grafik project budget usage dan blocked task list untuk "
           "mencari penyebab biaya meningkat.")

    heading(doc, "B. Validasi Referensi dan Dasar Teori", 2)
    p(doc, "Referensi yang digunakan dipilih dari jurnal, prosiding, buku akademik, dan dokumentasi teknis yang relevan. "
           "Kelompok referensi data warehouse dan ETL digunakan untuk mendukung desain data mart dan pemisahan layer "
           "analitik [1]-[7]. Referensi dashboard dan BI digunakan untuk menjelaskan mengapa visualisasi perlu dibuat "
           "ringkas, interaktif, dan sesuai kebutuhan pengambilan keputusan [8]-[12]. Referensi forecasting biaya "
           "proyek dan manajemen proyek digunakan untuk menguatkan bahwa data historis dapat digunakan sebagai dasar "
           "estimasi performa biaya [13]-[17]. Referensi time-series dan peramalan MA/ES digunakan untuk menjelaskan "
           "formula, evaluasi error, serta alasan pemilihan MAE dan MAPE [18]-[24]. Dokumentasi PostgreSQL digunakan "
           "sebagai rujukan teknis implementasi database [25].")
    add_table(
        doc,
        ["Kelompok Referensi", "Nomor", "Kegunaan dalam Jurnal"],
        [
            ["ETL dan Data Mart", "[1]-[7]", "Mendukung desain star schema, extraction, transform, load, dan view analitik"],
            ["BI dan Dashboard", "[8]-[12]", "Mendukung pemilihan visualisasi, dashboard adoption, dan query untuk analitik"],
            ["Forecasting Biaya Proyek", "[13]-[17]", "Mendukung konteks peramalan biaya dan performa project management"],
            ["Metode Forecasting", "[18]-[24]", "Mendukung MA, ES, MAE, MAPE, dan evaluasi model"],
            ["Teknis PostgreSQL", "[25]", "Mendukung implementasi database dan SQL view"],
        ],
        widths=[2.0, 1.2, 3.5],
    )
    caption(doc, "Tabel 4. Validasi keterkaitan referensi terhadap isi penelitian.")

    heading(doc, "C. Hasil Forecasting", 2)
    p(doc, "Perbandingan model dilakukan pada data total biaya bulanan. Hasil evaluasi menunjukkan bahwa sistem dapat "
           "menghasilkan nilai forecast dari dua metode sekaligus, menghitung error, lalu memilih model terbaik yang "
           "dipakai untuk garis forecast utama pada dashboard.")
    forecast_rows = []
    for row in comp:
        forecast_rows.append([
            row["model"],
            f"{float(row['mae']):,.2f}",
            f"{float(row['mape']):.2f}%",
            "Terpilih" if row["model"] == best else "Pembanding",
        ])
    add_table(doc, ["Model", "MAE", "MAPE", "Status"], forecast_rows, widths=[2.2, 1.7, 1.3, 1.3])
    caption(doc, "Tabel 5. Evaluasi model forecasting.")
    p(doc, f"Berdasarkan snapshot API, model terbaik adalah {best}. Prediksi biaya periode berikutnya adalah "
           f"{fmt_money(forecasting.get('nextForecast'))}. Nilai ini tidak dimaksudkan sebagai angka final anggaran, "
           "melainkan indikator awal untuk membaca kecenderungan biaya sehingga manajemen dapat memeriksa proyek "
           "yang mulai mendekati batas budget.")

    p(doc, "Hasil MAE dan MAPE perlu dibaca bersama. MAE menunjukkan rata-rata kesalahan dalam satuan rupiah sehingga "
           "mudah dikaitkan dengan dampak finansial. MAPE menunjukkan error dalam persentase sehingga dapat dibandingkan "
           "walaupun skala biaya berubah. Jika dua model memiliki MAE yang mirip, MAPE membantu melihat model mana "
           "yang relatif lebih stabil terhadap nilai aktual. Oleh karena itu, dashboard tidak hanya memberi prediksi "
           "periode berikutnya, tetapi juga menampilkan alasan numerik mengapa model tersebut dipilih.")

    heading(doc, "D. Interpretasi Visualisasi Dashboard", 2)
    p(doc, "KPI cards digunakan untuk menampilkan angka utama secara cepat, yaitu total proyek, total karyawan aktif, "
           "total task, total jam kerja, total biaya aktual, dan persentase budget terpakai. Visual ini dipilih karena "
           "metrik ringkas lebih mudah dipahami dalam bentuk angka besar dibandingkan grafik.")
    p(doc, "Line chart aktual vs forecast digunakan untuk membaca tren biaya bulanan. Garis aktual menunjukkan biaya "
           "yang benar-benar terjadi, sedangkan garis forecast dari best model menunjukkan estimasi berdasarkan pola "
           "historis. Visual ini sesuai karena data biaya berbentuk time-series.")
    p(doc, "Doughnut chart status task digunakan untuk melihat komposisi To Do, In Progress, Done, dan Blocked. Status "
           "Blocked menjadi indikator risiko karena menggambarkan pekerjaan yang tertahan. Horizontal bar chart budget "
           "membantu membandingkan biaya aktual dan budget proyek, terutama ketika nama proyek cukup panjang. Bubble "
           "chart utilisasi karyawan menampilkan tiga variabel sekaligus: jumlah task pada sumbu X, total jam kerja "
           "pada sumbu Y, dan total biaya sebagai ukuran bubble. Blocked task list tidak dibuat sebagai chart karena "
           "data tersebut membutuhkan detail nama task, proyek, penanggung jawab, dan jam terhambat agar langsung "
           "actionable.")
    p(doc, "Dari sisi bisnis, dashboard digunakan untuk membantu pengambilan keputusan pada tiga level. Level pertama "
           "adalah monitoring ringkas melalui KPI cards. Level kedua adalah analisis tren dan perbandingan melalui "
           "line chart, bar chart, doughnut chart, dan bubble chart. Level ketiga adalah tindakan operasional melalui "
           "blocked task list. Dengan pembagian ini, pengguna dapat bergerak dari pertanyaan umum seperti \"berapa "
           "total biaya aktual\" menuju pertanyaan tindakan seperti \"task mana yang harus diselesaikan terlebih "
           "dahulu agar biaya tidak terus meningkat\".")
    p(doc, "Mode gelap dan terang pada dashboard bukan hanya elemen estetika. Dalam konteks presentasi dan demo kelas, "
           "dark mode membantu keterbacaan pada layar proyektor, sedangkan light mode memudahkan dokumentasi dan "
           "screenshot. Sidebar/slider digunakan agar dashboard tidak terlalu panjang dan pengguna dapat berpindah "
           "antar bagian visualisasi tanpa kehilangan konteks. Keputusan desain ini mendukung usability dashboard, "
           "terutama ketika banyak metrik perlu ditampilkan dalam satu halaman.")

    heading(doc, "E. Pembahasan", 2)
    p(doc, "Hasil implementasi menunjukkan bahwa pemisahan backend perhitungan dan frontend visualisasi membuat sistem "
           "lebih mudah dipelihara. Ketika parameter atau metode forecasting perlu disesuaikan, perubahan utama dapat "
           "dilakukan pada microservice API, sedangkan komponen frontend tetap menggunakan "
           "struktur dashboard yang sama. Hal ini menunjukkan manfaat arsitektur microservice ringan untuk proyek "
           "akademik karena logika ETL, forecasting, dan tampilan tidak tercampur.")
    p(doc, "Pemilihan MA dan ES juga sesuai untuk kebutuhan demo UAS karena formula mudah dijelaskan, parameter sedikit, "
           "dan hasilnya dapat dievaluasi menggunakan MAE serta MAPE. Moving Average cocok sebagai baseline stabil "
           "ketika data tidak memiliki pola musiman yang kuat. Exponential Smoothing cocok ketika biaya terbaru perlu "
           "diberi bobot lebih besar. Dengan membandingkan keduanya, dashboard tidak hanya menampilkan grafik, tetapi "
           "juga memberikan alasan kuantitatif mengapa satu model dipilih sebagai best model.")
    p(doc, "Kelebihan pendekatan ini adalah keterjelasan alur dari data mentah sampai insight. Setiap grafik memiliki "
           "sumber variabel yang dapat ditelusuri ke view atau tabel fakta. Hal ini penting dalam proyek data warehouse "
           "karena dashboard yang menarik tetapi tidak dapat dijelaskan sumber datanya akan sulit dipertanggungjawabkan. "
           "Dengan adanya view, formula, dan evaluasi model, pengguna dapat menelusuri mengapa suatu angka muncul dan "
           "bagaimana angka forecast dihitung.")
    p(doc, "Keterbatasan penelitian terletak pada jumlah periode data yang masih terbatas. Moving Average dan Exponential "
           "Smoothing dapat bekerja pada data pendek, tetapi performanya akan lebih kuat apabila tersedia histori yang "
           "lebih panjang. Selain itu, penelitian ini belum memisahkan forecast per proyek atau per client. Analisis "
           "per proyek akan lebih detail, namun membutuhkan jumlah data yang cukup pada setiap proyek agar nilai error "
           "tidak bias. Oleh sebab itu, penelitian ini menempatkan forecasting sebagai indikator tren portofolio, bukan "
           "sebagai satu-satunya dasar keputusan anggaran.")

    heading(doc, "F. Kesiapan Replikasi dan Demo Sistem", 2)
    p(doc, "Agar penelitian dapat direplikasi, implementasi disusun dalam alur yang dapat dijalankan kembali dari "
           "database sampai dashboard. Demonstrasi dimulai dengan membuka PostgreSQL, memastikan database "
           "erp_project_oltp_new aktif, lalu memeriksa tabel OLTP dan data mart. Setelah itu, pengguna dapat menjalankan "
           "query view bulanan untuk membuktikan bahwa data biaya aktual memang berasal dari hasil agregasi timesheet. "
           "Langkah berikutnya adalah menjalankan API pada port 4000 dan frontend pada port 3005. Jika endpoint "
           "/api/dashboard mengembalikan JSON berisi kpi, monthly, forecasting, dan blockedTasks, maka pipeline data "
           "sudah siap dikonsumsi dashboard.")
    p(doc, "Skenario demo yang disarankan adalah menjelaskan dashboard dari kiri ke kanan sesuai alur bisnis. Pertama, "
           "tunjukkan KPI cards sebagai ringkasan kondisi portofolio. Kedua, buka grafik tren biaya untuk menjelaskan "
           "bahwa data bulanan dipakai sebagai input forecasting. Ketiga, tampilkan tabel perbandingan MA dan ES untuk "
           "menjelaskan bahwa sistem tidak memilih model secara manual, tetapi menggunakan MAE dan MAPE. Keempat, "
           "hubungkan hasil forecast dengan grafik budget proyek dan blocked task list agar insight bisnisnya jelas. "
           "Dengan skenario ini, dashboard tidak terlihat sebagai tampilan visual saja, melainkan sebagai hasil akhir "
           "dari proses ETL, data mart, view, API, dan metode forecasting.")
    add_table(
        doc,
        ["Tahap Demo", "Bukti yang Ditunjukkan", "Tujuan"],
        [
            ["Database", "Tabel OLTP, data mart, dan view", "Membuktikan sumber data dan hasil ETL"],
            ["API", "/health dan /api/dashboard", "Membuktikan backend perhitungan berjalan"],
            ["Forecasting", "MAE, MAPE, best model", "Membuktikan model dipilih otomatis"],
            ["Dashboard", "KPI, line chart, bar, bubble, blocked list", "Membuktikan insight bisnis tersaji"],
        ],
        widths=[1.7, 2.7, 2.1],
    )
    caption(doc, "Tabel 6. Skenario demo sistem dari database sampai dashboard.")
    p(doc, "Jika dosen meminta penambahan view baru, prosesnya dapat dilakukan tanpa mengubah keseluruhan sistem. "
           "Pertama, buat query agregasi di PostgreSQL sesuai kebutuhan analisis, misalnya biaya per department atau "
           "forecast per client. Kedua, simpan query tersebut sebagai view agar struktur output stabil. Ketiga, tambah "
           "endpoint API untuk membaca view baru dan melakukan formatting data. Keempat, tambahkan komponen chart atau "
           "table pada frontend. Pendekatan ini menunjukkan bahwa sistem memiliki modularitas yang baik karena setiap "
           "layer memiliki tanggung jawab yang jelas.")

    heading(doc, "IV. KESIMPULAN")
    p(doc, "Penelitian ini berhasil mengimplementasikan pipeline ETL dan data mart ERP Project Management pada "
           "PostgreSQL untuk mendukung analisis tren biaya proyek. Data operasional dari OLTP ditransformasi menjadi "
           "view analitik dan dikonsumsi oleh microservice API serta dashboard Next.js. Metode forecasting yang "
           "digunakan adalah Moving Average dan Exponential Smoothing, dengan evaluasi MAE dan MAPE untuk menentukan "
           "model terbaik secara otomatis. Hasil implementasi menunjukkan bahwa arsitektur terpisah antara database, "
           "backend perhitungan, dan frontend visualisasi memudahkan revisi metode sekaligus menjaga dashboard tetap "
           "siap digunakan untuk analisis bisnis.")
    p(doc, "Pengembangan selanjutnya dapat menambahkan parameter window dan alpha yang dapat diubah dari dashboard, "
           "menguji metode time-series lain seperti Holt-Winters atau ARIMA, serta menambahkan data historis lebih "
           "panjang agar evaluasi model lebih stabil.")

    heading(doc, "DAFTAR PUSTAKA")
    for i, ref in enumerate(REFERENCES, 1):
        para = doc.add_paragraph()
        para.paragraph_format.space_after = Pt(2)
        para.paragraph_format.line_spacing = 1.0
        r = para.add_run(f"[{i}] {ref}")
        set_run(r, size=7.4)

    for section in doc.sections:
        section.footer.paragraphs[0].text = "Created by Sovia Wahyuningtyas"
        section.footer.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in section.footer.paragraphs[0].runs:
            set_run(run, size=8, italic=True)

    doc.core_properties.title = TITLE
    doc.core_properties.author = "Sovia Wahyuningtyas"
    doc.core_properties.subject = "ETL, Data Mart, ERP Project Management, Forecasting MA ES"
    doc.save(str(OUT_DOCX))
    print(OUT_DOCX)


if __name__ == "__main__":
    build()
