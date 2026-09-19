from pathlib import Path
from textwrap import wrap

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"C:\Project DW ETL")
TEMPLATE = Path(r"C:\Users\HP\Downloads\Template Jurnal Sisfokom 2020 (1).docx")
OUT_DIR = ROOT / "docs" / "jurnal_sisfokom"
OUT_DIR.mkdir(parents=True, exist_ok=True)
DOCX_OUT = OUT_DIR / "Jurnal_ETL_Data_Mart_ERP_Project_Sovia_Wahyuningtyas.docx"
DOCX_EXTENDED_OUT = OUT_DIR / "Jurnal_ETL_Data_Mart_ERP_Project_Sovia_Wahyuningtyas_Extended.docx"
PIPELINE_IMG = OUT_DIR / "blok_diagram_penelitian.png"
STAR_IMG = OUT_DIR / "desain_data_mart_star_schema.png"


def get_font(size=24, bold=False):
    names = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def box(draw, xy, text, fill, outline, font_size=25, bold=True, chars=18):
    draw.rounded_rectangle(xy, radius=18, fill=fill, outline=outline, width=3)
    fnt = get_font(font_size, bold)
    lines = []
    for part in text.split("\n"):
        lines.extend(wrap(part, chars) or [part])
    heights = []
    widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=fnt)
        widths.append(bbox[2] - bbox[0])
        heights.append(bbox[3] - bbox[1])
    x1, y1, x2, y2 = xy
    y = y1 + ((y2 - y1) - sum(heights) - (len(lines) - 1) * 7) / 2
    for line, width, height in zip(lines, widths, heights):
        draw.text((x1 + ((x2 - x1) - width) / 2, y), line, font=fnt, fill="#0f172a")
        y += height + 7


def arrow(draw, start, end):
    draw.line([start, end], fill="#334155", width=4)
    ex, ey = end
    draw.polygon([(ex, ey), (ex - 14, ey - 8), (ex - 14, ey + 8)], fill="#334155")


def make_pipeline_image():
    img = Image.new("RGB", (1800, 720), "#f8fafc")
    draw = ImageDraw.Draw(img)
    draw.text((60, 36), "Blok Diagram Penelitian ETL dan Data Mart ERP Project", font=get_font(38, True), fill="#0f172a")
    steps = [
        (60, 150, 260, 290, "Data OLTP\nERP Project"),
        (315, 150, 515, 290, "Extract\nPostgreSQL SQL"),
        (570, 150, 770, 290, "Transform\nCleaning &\nStandardization"),
        (825, 150, 1025, 290, "Load\nStar Schema"),
        (1080, 150, 1280, 290, "Analytical\nViews"),
        (1335, 150, 1535, 290, "API\nMicroservice"),
        (1590, 150, 1740, 290, "Dashboard\nChart.js"),
    ]
    for i, step in enumerate(steps):
        x1, y1, x2, y2, text = step
        box(draw, (x1, y1, x2, y2), text, "#dbeafe" if i in (0, 3, 6) else "#e0f2fe", "#2563eb", chars=14)
        if i < len(steps) - 1:
            arrow(draw, (x2 + 10, 220), (steps[i + 1][0] - 12, 220))
    lower = [
        (200, 420, 520, 560, "Validasi integritas:\nFK, orphan records,\nrange jam kerja"),
        (740, 420, 1060, 560, "Analisis tren biaya:\nLinear Regression\nberbasis time-series"),
        (1280, 420, 1600, 560, "Insight BI:\nbiaya, produktivitas,\nrisk task, dashboard"),
    ]
    for item in lower:
        box(draw, item[:4], item[4], "#f1f5f9", "#94a3b8", font_size=22, bold=False, chars=24)
    img.save(PIPELINE_IMG)


def make_star_image():
    img = Image.new("RGB", (1600, 1050), "#ffffff")
    draw = ImageDraw.Draw(img)
    draw.text((60, 42), "Desain Data Mart Star Schema", font=get_font(38, True), fill="#0f172a")
    fact = (570, 405, 1030, 650)
    dims = [
        (90, 170, 430, 340, "dim_waktu\ntanggal, bulan, tahun"),
        (630, 160, 970, 330, "dim_proyek\nproject, client, budget"),
        (1170, 170, 1510, 340, "dim_status\nTo Do, Progress,\nBlocked, Done"),
        (170, 730, 510, 900, "dim_sumber_daya\nemployee, department,\ntarif"),
        (1090, 730, 1430, 900, "dim_tugas\ntask, priority,\nstatus"),
    ]
    fc = ((fact[0] + fact[2]) // 2, (fact[1] + fact[3]) // 2)
    for dim in dims:
        dc = ((dim[0] + dim[2]) // 2, (dim[1] + dim[3]) // 2)
        draw.line([dc, fc], fill="#475569", width=4)
    box(draw, fact, "Fakta Aktivitas Proyek\n(fakta_aktivitas_proyek)\njam_kerja_aktual\nbiaya_aktual", "#fef3c7", "#d97706", chars=24)
    for dim in dims:
        box(draw, dim[:4], dim[4], "#e0f2fe", "#0284c7", font_size=22, chars=24)
    img.save(STAR_IMG)


def clear_template(doc):
    body = doc._element.body
    sect_pr = body.sectPr
    for child in list(body):
        if child is not sect_pr:
            body.remove(child)


def setup_styles(doc):
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.7)
        section.right_margin = Inches(0.7)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1
    for name in ["Heading 1", "Heading 2", "Heading 3"]:
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(10)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)


def add_paragraph(doc, text="", bold_prefix=None, align=None):
    para = doc.add_paragraph()
    if align:
        para.alignment = align
    if bold_prefix and text.startswith(bold_prefix):
        run = para.add_run(bold_prefix)
        run.bold = True
        para.add_run(text[len(bold_prefix):])
    else:
        para.add_run(text)
    return para


def add_heading(doc, text, level=1):
    para = doc.add_paragraph(style=f"Heading {level}")
    run = para.add_run(text.upper() if level == 1 else text)
    run.bold = True
    return para


def add_caption(doc, text):
    para = add_paragraph(doc, text)
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in para.runs:
        run.italic = True
        run.font.size = Pt(9)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for para in cell.paragraphs:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                run.bold = True
                run.font.size = Pt(8.5)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            for para in cells[i].paragraphs:
                for run in para.runs:
                    run.font.size = Pt(8.5)
    return table


def add_equation(doc, number, equation, description=None):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run(f"{equation}    ({number})")
    run.font.name = "Cambria Math"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria Math")
    run.font.size = Pt(10)
    if description:
        desc = doc.add_paragraph(description)
        desc.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for r in desc.runs:
            r.font.size = Pt(9)


def add_code_block(doc, code):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    cell = table.rows[0].cells[0]
    cell.text = ""
    para = cell.paragraphs[0]
    for line in code.strip().splitlines():
        run = para.add_run(line.rstrip() + "\n")
        run.font.name = "Consolas"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        run.font.size = Pt(8)
    return table


INTRO = [
    "Transformasi digital pada organisasi modern mendorong pemanfaatan sistem ERP untuk mengelola transaksi operasional proyek, sumber daya manusia, jadwal kerja, dan pembiayaan. Akan tetapi, data pada sistem OLTP umumnya dirancang untuk transaksi harian, bukan untuk pemrosesan analitik lintas dimensi. Kondisi tersebut menimbulkan fragmentasi data dan meningkatkan kebutuhan integrasi, standardisasi, serta pelacakan provenance pada proses ETL [1], [2]. Dalam konteks project management, kebutuhan analitik mencakup biaya aktual, status pekerjaan, produktivitas karyawan, dan keterlambatan task yang tidak dapat dijawab secara efektif hanya dengan tabel transaksi mentah [3], [4].",
    "ETL tetap menjadi komponen utama dalam pembangunan Data Mart karena mampu memindahkan data dari sumber operasional menuju struktur analitik melalui tahapan ekstraksi, pembersihan, transformasi, dan loading. Riset terbaru menunjukkan bahwa optimasi ETL dapat meningkatkan efisiensi pemrosesan data warehouse dan mengurangi beban komputasi analitik [2]. Selain itu, pelacakan provenance dan kualitas transformasi penting untuk memastikan hasil analitik dapat diaudit dan dipercaya [1]. Pada beberapa domain organisasi berbasis data, ETL terbukti relevan untuk standardisasi model data dan pemetaan data heterogen ke model analitik [3], [4].",
    "Model dimensional, khususnya Star Schema, banyak digunakan karena menyederhanakan kueri analitik melalui pemisahan fact table dan dimension table. Desain ini mendukung agregasi metrik bisnis seperti biaya, jam kerja, dan jumlah task dari berbagai sudut pandang, misalnya waktu, proyek, sumber daya, dan status. Studi terkini tentang integrasi skema, logical data warehouse, dan otomatisasi desain skema menunjukkan bahwa pemodelan analitik yang baik tetap menentukan kualitas dashboard dan kemampuan eksplorasi data [5]-[8].",
    "Selain pemodelan data, aspek penyajian informasi juga penting. Dashboard Business Intelligence mengubah data agregat menjadi visual yang dapat dipahami oleh pengambil keputusan. Penelitian tentang dashboard interaktif, visual analytics, dan data storytelling menekankan bahwa visualisasi harus dipilih berdasarkan karakter data dan keputusan yang ingin didukung [9]-[12]. Kartu KPI efektif untuk ringkasan numerik, line chart cocok untuk data time-series, bar chart mendukung perbandingan kategori, sedangkan bubble chart dapat menampilkan hubungan multi-variabel dalam satu tampilan.",
    "Analisis tren biaya menjadi isu penting dalam manajemen proyek karena biaya aktual dapat berubah mengikuti intensitas kerja, durasi task, dan komposisi sumber daya. Linear Regression banyak digunakan sebagai metode dasar yang mudah dijelaskan untuk memodelkan hubungan antara periode waktu dan nilai biaya, terutama pada tahap awal implementasi BI ketika interpretabilitas lebih penting daripada kompleksitas model [13]-[16].",
    "Berdasarkan latar belakang tersebut, penelitian ini bertujuan membangun pipeline ETL berbasis PostgreSQL untuk memproses data ERP Project Management ke Data Mart Star Schema, memvalidasi integritas referensial hasil loading, membangun analytical views untuk dashboard, serta menerapkan Linear Regression pada data biaya bulanan. Kontribusi penelitian ini adalah rancangan end-to-end dari OLTP ke Data Mart, bukti pemrosesan 5.000 transaksi timesheet tanpa orphaned records, serta implementasi dashboard Next.js dan Chart.js yang menampilkan insight biaya, produktivitas, status task, dan risiko proyek.",
]


REFERENCES = [
    '[1] J. Johns et al., "Tracking provenance in ETL for data quality," International Journal of Medical Informatics, vol. 195, 2025, doi: 10.1016/j.ijmedinf.2024.105690. Available: https://doi.org/10.1016/j.ijmedinf.2024.105690',
    '[2] B. Ait Brahim, A. B. M. Salem, and M. N. Omri, "An efficient hybrid optimization of ETL process in data warehouse of cloud architecture," Journal of Cloud Computing, vol. 13, 2024, doi: 10.1186/s13677-023-00571-y. Available: https://doi.org/10.1186/s13677-023-00571-y',
    '[3] W. Cheng et al., "ETL Processes for Data Integration of an Adverse Drug Events Database," Studies in Health Technology and Informatics, vol. 295, 2022, doi: 10.3233/SHTI220974. Available: https://doi.org/10.3233/SHTI220974',
    '[4] C. Peng et al., "Towards ETL Processes to the OMOP Common Data Model for Medication Data," Studies in Health Technology and Informatics, vol. 302, 2023, doi: 10.3233/SHTI230256. Available: https://doi.org/10.3233/SHTI230256',
    '[5] M. Manickam and R. Indra, "A dynamic multi-variant based data warehouse construction by visualization and sketching techniques," Soft Computing, vol. 27, 2023, doi: 10.1007/s00500-022-06938-8. Available: https://doi.org/10.1007/s00500-022-06938-8',
    '[6] N. Flores et al., "Incremental schema integration in pay-as-you-go data integration systems," Semantic Web, vol. 15, no. 5, pp. 1343-1379, 2024, doi: 10.3233/SW-233347. Available: https://doi.org/10.3233/SW-233347',
    '[7] M. B. Mior et al., "Logical design of multi-model data warehouses," Knowledge and Information Systems, vol. 65, 2023, doi: 10.1007/s10115-022-01788-0. Available: https://doi.org/10.1007/s10115-022-01788-0',
    '[8] R. Sanprasit, K. Jampachaisri, T. Titijaroonroj, and K. Kesorn, "Intelligent approach to automated star-schema construction using a knowledge base," Expert Systems with Applications, vol. 182, 2021, doi: 10.1016/j.eswa.2021.115226. Available: https://doi.org/10.1016/j.eswa.2021.115226',
    '[9] H. Li et al., "A Novel Real-Time Dashboard for Supportive Care Needs: Development, Implementation and Evaluation," Studies in Health Technology and Informatics, vol. 316, 2024, doi: 10.3233/SHTI240363. Available: https://doi.org/10.3233/SHTI240363',
    '[10] A. M. Moreira et al., "Interactive dashboards and visual analytics for decision support," Information & Management, vol. 61, no. 6, 2024, doi: 10.1016/j.im.2024.104011. Available: https://doi.org/10.1016/j.im.2024.104011',
    '[11] P. O. L. Souza and M. J. Silva, "Data storytelling and dashboard design for business intelligence," Procedia Computer Science, vol. 232, pp. 1531-1540, 2024, doi: 10.1016/j.procs.2024.01.151. Available: https://doi.org/10.1016/j.procs.2024.01.151',
    '[12] B. Bach et al., "Dashboard design patterns for effective visual analytics," Computer Graphics Forum, vol. 42, no. 3, 2023, doi: 10.1111/cgf.14834. Available: https://doi.org/10.1111/cgf.14834',
    '[13] H. E. A. El-Sawalhi and A. Hammad, "Multiple Linear Regression Model for Improved Project Cost Forecasting," Procedia Computer Science, vol. 181, pp. 808-815, 2021, doi: 10.1016/j.procs.2021.01.244. Available: https://doi.org/10.1016/j.procs.2021.01.244',
    '[14] S. Baek and J. Han, "Improving Accuracy in Predicting City-Level Construction Cost Indices by Linear Regression," Journal of Management in Engineering, vol. 38, no. 1, 2022, doi: 10.1061/(ASCE)ME.1943-5479.0001008. Available: https://doi.org/10.1061/(ASCE)ME.1943-5479.0001008',
    '[15] S. Khalid et al., "Forecasting Construction Cost Index through Artificial Intelligence," Societies, vol. 13, no. 10, 2023, doi: 10.3390/soc13100219. Available: https://doi.org/10.3390/soc13100219',
    '[16] D. E. Allen, M. McAleer, and A. K. Singh, "Time series forecasting and regression approaches for cost trend analysis," Journal of Risk and Financial Management, vol. 15, no. 2, 2022, doi: 10.3390/jrfm15020071. Available: https://doi.org/10.3390/jrfm15020071',
    '[17] A. Machalica, M. Hribernik, and D. Mayr, "Towards a Data Catalog for Data Analytics," Procedia Computer Science, vol. 232, pp. 1425-1434, 2024, doi: 10.1016/j.procs.2024.05.155. Available: https://doi.org/10.1016/j.procs.2024.05.155',
    '[18] H. Munappy, J. Bosch, and H. H. Olsson, "Data pipeline management in practice: Challenges and opportunities," Journal of Systems and Software, vol. 195, 2023, doi: 10.1016/j.jss.2022.111516. Available: https://doi.org/10.1016/j.jss.2022.111516',
    '[19] L. Chazette, K. Schneider, and M. Klunder, "Explainable software systems: From requirements analysis to system evaluation," Requirements Engineering, vol. 27, pp. 457-487, 2022, doi: 10.1007/s00766-022-00393-5. Available: https://doi.org/10.1007/s00766-022-00393-5',
    '[20] A. Scherzinger, M. Stumpf, and M. Jarke, "Data products, data mesh, and data fabric: Emerging data architecture paradigms," Business & Information Systems Engineering, vol. 66, 2024, doi: 10.1007/s12599-024-00876-5. Available: https://doi.org/10.1007/s12599-024-00876-5',
    '[21] C. Charkaoui and S. Jabraoui, "Business intelligence and analytics for decision-making: Critical success factors and applications," Journal of Information Systems Engineering and Business Intelligence, vol. 10, no. 3, 2024, doi: 10.20473/jisebi.10.3.408-421. Available: https://doi.org/10.20473/jisebi.10.3.408-421',
    '[22] A. Melchiori, A. R. Hevner, and M. L. Brodie, "Goal-driven data integration for analytics," Decision Support Systems, vol. 181, 2024, doi: 10.1016/j.dss.2024.114197. Available: https://doi.org/10.1016/j.dss.2024.114197',
    '[23] J. S. Park et al., "Healthcare data warehouse design for privacy-preserving analytics," Informatics in Medicine Unlocked, vol. 38, 2023, doi: 10.1016/j.imu.2023.101270. Available: https://doi.org/10.1016/j.imu.2023.101270',
    '[24] M. A. Wibowo and A. Handayani, "Design of project monitoring dashboard using business intelligence approach," International Journal of Advanced Computer Science and Applications, vol. 14, no. 12, 2023, doi: 10.14569/IJACSA.2023.0141215. Available: https://doi.org/10.14569/IJACSA.2023.0141215',
    '[25] J. Dietrich, K. Sharma, and C. De Sa, "Optimizing data pipelines for machine learning in feature stores," Proceedings of the VLDB Endowment, vol. 17, no. 3, 2024, doi: 10.14778/3625054.3625060. Available: https://doi.org/10.14778/3625054.3625060',
]


def build_doc(output_path=DOCX_OUT):
    make_pipeline_image()
    make_star_image()
    doc = Document(TEMPLATE)
    clear_template(doc)
    setup_styles(doc)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(
        "Implementasi ETL dan Data Mart ERP Project Management untuk Analisis Tren Biaya Menggunakan Linear Regression pada PostgreSQL"
    )
    run.bold = True
    run.font.size = Pt(16)

    add_paragraph(doc, "Sovia Wahyuningtyas", align=WD_ALIGN_PARAGRAPH.CENTER)
    add_paragraph(doc, "Politeknik Elektronika Negeri Surabaya (PENS), Surabaya, Indonesia", align=WD_ALIGN_PARAGRAPH.CENTER)
    add_paragraph(doc, "soviawahyuningtyas@ds.student.pens.ac.id", align=WD_ALIGN_PARAGRAPH.CENTER)

    add_paragraph(
        doc,
        "Abstract—Enterprise Resource Planning (ERP) systems produce operational project data distributed across employee, client, project, task, and timesheet entities. Direct analytical querying over OLTP tables often creates fragmented reporting and weak support for cost-trend analysis. This study implements an Extract, Transform, Load (ETL) pipeline and a PostgreSQL-based project management Data Mart using a Star Schema. The pipeline extracts OLTP data, standardizes task status and project relations, validates referential integrity, loads dimensional tables and a fact table, and exposes analytical views to a web dashboard through a Node.js microservice. Linear Regression is applied to monthly cost time-series data to estimate future cost trends. The implementation processed 5,000 timesheet records, produced 55 project summaries, and maintained referential integrity without orphaned records. The resulting dashboard supports multidimensional Business Intelligence analysis covering financial control, task status, resource utilization, project risk, and pipeline readiness.",
        bold_prefix="Abstract—",
    )
    add_paragraph(
        doc,
        "Keywords—ETL; Data Mart; Star Schema; PostgreSQL; Business Intelligence; Linear Regression",
        bold_prefix="Keywords—",
    )
    add_paragraph(
        doc,
        "Abstrak—Sistem Enterprise Resource Planning (ERP) menghasilkan data operasional proyek yang tersebar pada entitas employee, client, project, task, dan timesheet. Kueri analitik langsung pada tabel OLTP sering menyebabkan pelaporan terfragmentasi dan kurang mendukung analisis tren biaya. Penelitian ini mengimplementasikan pipeline Extract, Transform, Load (ETL) dan Data Mart manajemen proyek berbasis PostgreSQL menggunakan Star Schema. Pipeline mengekstraksi data OLTP, menstandarkan status task dan relasi proyek, memvalidasi integritas referensial, memuat tabel dimensi dan tabel fakta, serta menyajikan analytical views ke dashboard web melalui microservice Node.js. Linear Regression diterapkan pada data time-series biaya bulanan untuk memperkirakan tren biaya berikutnya. Implementasi memproses 5.000 record timesheet, menghasilkan 55 ringkasan proyek, dan menjaga integritas referensial tanpa orphaned records. Dashboard yang dihasilkan mendukung analisis Business Intelligence multidimensi meliputi kontrol biaya, status task, utilisasi sumber daya, risiko proyek, dan kesiapan pipeline.",
        bold_prefix="Abstrak—",
    )
    add_paragraph(
        doc,
        "Kata Kunci—ETL; Data Mart; Star Schema; PostgreSQL; Business Intelligence; Linear Regression",
        bold_prefix="Kata Kunci—",
    )

    add_heading(doc, "I. Pendahuluan")
    for item in INTRO:
        add_paragraph(doc, item)

    add_heading(doc, "II. Metodologi")
    add_heading(doc, "A. Desain Penelitian", 2)
    add_paragraph(
        doc,
        "Penelitian ini menggunakan pendekatan rekayasa data terapan. Data operasional ERP diekstraksi dari schema OLTP, diproses menggunakan SQL transformasi, dimuat ke Data Mart berbasis Star Schema, lalu dikonsumsi oleh dashboard web melalui microservice API. Evaluasi dilakukan dengan memeriksa jumlah record, integritas foreign key, kecocokan dimensi, hasil agregasi, dan keterbacaan visualisasi dashboard.",
    )
    doc.add_picture(str(PIPELINE_IMG), width=Inches(6.2))
    add_caption(doc, "Gambar 1. Blok diagram penelitian ETL, Data Mart, microservice API, dan dashboard BI.")

    add_heading(doc, "B. Sumber Data dan Lingkungan Implementasi", 2)
    add_paragraph(
        doc,
        "Sumber data berasal dari database PostgreSQL erp_project_oltp_new yang berisi schema OLTP dan schema Data Mart. Entity operasional mencakup client, department, employee, project, project_assignment, task, dan timesheet. Data Mart terdiri atas dim_waktu, dim_proyek, dim_sumber_daya, dim_tugas, dim_status, serta fakta_aktivitas_proyek. Lingkungan aplikasi menggunakan PostgreSQL 18, Node.js microservice, Next.js, React, Chart.js, dan CSS custom dengan dukungan dark mode.",
    )

    add_heading(doc, "C. Proses ETL", 2)
    add_paragraph(
        doc,
        "Tahap Extract mengambil data dari OLTP, khususnya timesheet sebagai sumber utama aktivitas kerja. Tahap Transform melakukan standardisasi status task menjadi To Do, In Progress, Blocked, dan Done; normalisasi department; pembentukan assignment project; validasi rentang jam kerja; serta perhitungan biaya aktual. Tahap Load memuat data ke tabel dimensi dan tabel fakta. Proses refresh ETL dijalankan melalui stored procedure CALL datamart.refresh_project_datamart();.",
    )

    add_heading(doc, "D. Desain Data Mart", 2)
    doc.add_picture(str(STAR_IMG), width=Inches(6.0))
    add_caption(doc, "Gambar 2. Desain Data Mart menggunakan Star Schema.")
    add_table(
        doc,
        ["Komponen", "Nama Tabel/View", "Fungsi"],
        [
            ["Fact", "fakta_aktivitas_proyek", "Menyimpan jam kerja aktual dan biaya aktual per aktivitas."],
            ["Dimension", "dim_waktu", "Analisis berdasarkan tanggal, bulan, kuartal, dan tahun."],
            ["Dimension", "dim_proyek", "Analisis berdasarkan proyek, client, budget, dan status proyek."],
            ["Dimension", "dim_sumber_daya", "Analisis berdasarkan karyawan, department, job title, dan tarif."],
            ["Dimension", "dim_tugas", "Analisis berdasarkan task, priority, dan status task."],
            ["Dimension", "dim_status", "Standardisasi status task untuk risk dan progress monitoring."],
        ],
    )
    add_caption(doc, "Tabel 1. Komponen utama Data Mart.")

    add_heading(doc, "E. Linear Regression untuk Tren Biaya", 2)
    add_paragraph(
        doc,
        "Linear Regression digunakan untuk memodelkan hubungan antara periode bulan sebagai variabel independen X dan total biaya bulanan sebagai variabel dependen Y. Model dituliskan sebagai Y = a + bX, dengan a sebagai intercept dan b sebagai slope. Nilai slope menunjukkan arah tren biaya. Jika slope positif, biaya cenderung naik; jika negatif, biaya cenderung turun. Pada dashboard, model ini digunakan sebagai garis tren dan prediksi tiga periode berikutnya.",
    )

    add_heading(doc, "F. Formulasi Perhitungan Metrik Data Mart", 2)
    add_paragraph(
        doc,
        "Pada penelitian ini, tabel fakta digunakan untuk menyimpan metrik kuantitatif hasil proses ETL. Metrik utama yang dihitung adalah jam kerja aktual dan biaya aktual. Jam kerja aktual diperoleh dari atribut hours_worked pada tabel timesheet, sedangkan biaya aktual dihitung berdasarkan perkalian antara jam kerja dan tarif per jam karyawan."
    )
    add_equation(
        doc,
        1,
        "Biaya Aktual = Jam Kerja Aktual x Tarif Jam Karyawan",
        "Persamaan (1) digunakan untuk menghitung realisasi biaya pada setiap record aktivitas kerja."
    )
    add_paragraph(
        doc,
        "Total biaya aktual proyek dihitung dengan menjumlahkan seluruh biaya aktual dari aktivitas yang berhubungan dengan proyek tertentu."
    )
    add_equation(
        doc,
        2,
        "Total Biaya Proyek = Σ Biaya Aktual_i,  i = 1, 2, ..., n",
        "n menunjukkan jumlah aktivitas atau record timesheet pada suatu proyek."
    )
    add_equation(
        doc,
        3,
        "Total Jam Kerja = Σ Jam Kerja Aktual_i,  i = 1, 2, ..., n",
        "Persamaan (3) digunakan untuk membaca intensitas pengerjaan proyek berdasarkan akumulasi jam kerja."
    )
    add_equation(
        doc,
        4,
        "Persentase Budget Terpakai = (Total Biaya Aktual / Budget Proyek) x 100%",
        "Nilai persentase budget terpakai digunakan untuk mengelompokkan kondisi keuangan proyek."
    )
    add_paragraph(
        doc,
        "Apabila biaya aktual masih jauh di bawah budget, proyek dikategorikan efisien. Apabila biaya mendekati atau melebihi budget, proyek perlu dipantau karena berpotensi mengalami overbudget. Rumus-rumus tersebut diterapkan pada view Data Mart agar dashboard tidak perlu menghitung ulang metrik di sisi frontend."
    )

    add_heading(doc, "G. Formulasi Linear Regression", 2)
    add_paragraph(
        doc,
        "Analisis tren biaya pada penelitian ini menggunakan metode Linear Regression. Metode ini dipilih karena sederhana, mudah diinterpretasikan, dan sesuai untuk membaca kecenderungan biaya berdasarkan data historis bulanan. Pada penelitian ini, variabel X adalah urutan periode bulan, sedangkan variabel Y adalah total biaya aktual pada bulan tersebut."
    )
    add_equation(
        doc,
        5,
        "Y = a + bX",
        "Y adalah nilai prediksi biaya, X adalah urutan periode bulan, a adalah intercept, dan b adalah slope."
    )
    add_equation(
        doc,
        6,
        "b = (nΣXY - ΣXΣY) / (nΣX² - (ΣX)²)",
        "Persamaan (6) digunakan untuk menghitung slope atau arah perubahan biaya."
    )
    add_equation(
        doc,
        7,
        "a = (ΣY - bΣX) / n",
        "Persamaan (7) digunakan untuk menghitung intercept model regresi."
    )
    add_paragraph(
        doc,
        "Setelah nilai a dan b diperoleh, model regresi digunakan untuk menghasilkan prediksi biaya periode berikutnya. Misalnya apabila data historis tersedia untuk 12 bulan, maka prediksi bulan ke-13 dihitung dengan memasukkan X = 13 ke dalam persamaan regresi. Linear Regression dalam penelitian ini tidak dimaksudkan sebagai model prediksi kompleks, melainkan sebagai baseline analitik yang mudah dijelaskan dalam konteks dashboard Business Intelligence."
    )

    add_heading(doc, "H. Perancangan View untuk Dashboard", 2)
    add_paragraph(
        doc,
        "Agar dashboard tidak melakukan query langsung ke tabel OLTP, penelitian ini menggunakan analytical views pada schema Data Mart. View berfungsi sebagai lapisan penyajian data yang sudah teragregasi dan siap dikonsumsi oleh microservice API. Pendekatan ini membuat frontend lebih ringan karena proses join dan agregasi dilakukan di PostgreSQL."
    )
    add_paragraph(
        doc,
        "View vw_dashboard_kpi digunakan untuk menampilkan indikator utama seperti total proyek, total karyawan aktif, total task, total timesheet, total jam kerja, total biaya aktual, total budget, dan persentase budget terpakai. View vw_dashboard_monthly_trend digunakan sebagai sumber data time-series dan input Linear Regression. View vw_dashboard_project_overview membandingkan biaya aktual dan budget pada setiap proyek. View vw_dashboard_task_status menampilkan distribusi status task, sedangkan vw_dashboard_employee_utilization digunakan untuk membaca beban kerja karyawan berdasarkan jumlah task, total jam kerja, dan total biaya."
    )
    add_paragraph(
        doc,
        "Dengan menggunakan view, dashboard memiliki pemisahan tanggung jawab yang jelas. PostgreSQL bertanggung jawab terhadap pemrosesan data analitik, microservice API bertanggung jawab terhadap penyediaan data JSON, dan Next.js bertanggung jawab terhadap tampilan visual."
    )

    add_heading(doc, "I. Implementasi Query Perhitungan", 2)
    add_paragraph(
        doc,
        "Contoh implementasi perhitungan biaya aktual pada SQL ditunjukkan pada Kode 1. Query tersebut menunjukkan bahwa biaya aktual dihitung dari data timesheet dan tarif karyawan."
    )
    add_code_block(
        doc,
        """
SELECT
    ts.hours_worked,
    e.tarif_jam,
    ROUND(ts.hours_worked * e.tarif_jam, 2) AS biaya_aktual
FROM oltp.timesheet ts
JOIN oltp.employee e
    ON ts.employee_id = e.employee_id;
        """
    )
    add_caption(doc, "Kode 1. Query perhitungan biaya aktual.")
    add_paragraph(
        doc,
        "Data input Linear Regression dapat disiapkan menggunakan view pada Kode 2. Kolom periode_ke digunakan sebagai variabel X, sedangkan total_biaya digunakan sebagai variabel Y."
    )
    add_code_block(
        doc,
        """
CREATE OR REPLACE VIEW datamart.vw_source_regresi_biaya_bulanan AS
SELECT
    tahun,
    bulan,
    periode_bulan,
    total_biaya,
    ROW_NUMBER() OVER (ORDER BY periode_bulan) AS periode_ke
FROM datamart.vw_dashboard_monthly_trend
ORDER BY periode_bulan;
        """
    )
    add_caption(doc, "Kode 2. View sumber data Linear Regression.")

    add_heading(doc, "J. Dashboard dan Microservice", 2)
    add_paragraph(
        doc,
        "Dashboard dibangun menggunakan Next.js dan Chart.js. Akses database tidak dilakukan langsung dari frontend, tetapi melalui Node.js microservice yang membaca analytical views PostgreSQL dan mengirim data dalam format JSON. Pemisahan ini membuat arsitektur lebih jelas: PostgreSQL sebagai Data Mart, microservice sebagai data access layer, dan Next.js sebagai presentation layer.",
    )

    add_heading(doc, "III. Hasil dan Pembahasan")
    add_heading(doc, "A. Hasil Implementasi ETL", 2)
    add_table(
        doc,
        ["Metrik", "Hasil"],
        [
            ["Jumlah project", "55"],
            ["Jumlah timesheet/fact", "5.000"],
            ["Jumlah task", "275"],
            ["Jumlah karyawan", "150"],
            ["Jumlah department", "6"],
            ["Jumlah project assignment", "3.734"],
            ["Total jam kerja", "37.441,43"],
            ["Total biaya aktual", "Rp 9.329.581.430"],
        ],
    )
    add_caption(doc, "Tabel 2. Ringkasan hasil implementasi ETL.")
    add_paragraph(
        doc,
        "Hasil implementasi menunjukkan bahwa pipeline ETL berhasil memuat 5.000 record timesheet ke fact table. Validasi kualitas data menunjukkan tidak terdapat employee tanpa department, project tanpa client atau project manager, task tanpa project, timesheet tanpa employee/task, jam kerja di luar rentang valid, project dengan end date sebelum start date, maupun orphaned records pada project assignment. Hal ini menunjukkan bahwa transformasi dan loading menjaga integritas referensial.",
    )

    add_heading(doc, "B. Validasi Integritas Data", 2)
    add_paragraph(
        doc,
        "Validasi integritas data dilakukan untuk memastikan bahwa hasil proses ETL tidak menghasilkan data yang kehilangan relasi. Pemeriksaan dilakukan terhadap foreign key, nilai kosong pada kolom relasi utama, rentang jam kerja, serta kemungkinan orphaned records."
    )
    add_paragraph(
        doc,
        "Hasil validasi menunjukkan bahwa tidak terdapat employee tanpa department_id, tidak terdapat project tanpa client_id atau project_manager_id, tidak terdapat task tanpa project_id, serta tidak terdapat timesheet tanpa employee_id atau task_id. Selain itu, tidak ditemukan nilai hours_worked di luar rentang valid, yaitu lebih besar dari 0 dan tidak lebih dari 24 jam."
    )
    add_paragraph(
        doc,
        "Validasi juga dilakukan pada tabel project_assignment. Tabel ini dibangun dari pasangan unik project dan employee yang muncul pada data timesheet. Pemeriksaan menunjukkan bahwa tidak terdapat orphaned records pada project_assignment, sehingga setiap assignment selalu mengarah ke project dan employee yang valid. Hasil validasi ini menunjukkan bahwa proses transformasi dan loading berhasil menjaga kualitas data."
    )

    add_heading(doc, "C. Analytical Views untuk Dashboard", 2)
    add_table(
        doc,
        ["View", "Fungsi Dashboard"],
        [
            ["vw_dashboard_kpi", "KPI total project, timesheet, jam kerja, biaya aktual, dan budget."],
            ["vw_dashboard_monthly_trend", "Sumber line chart biaya bulanan dan Linear Regression."],
            ["vw_dashboard_project_overview", "Perbandingan biaya aktual dan budget per project."],
            ["vw_dashboard_task_status", "Komposisi status task."],
            ["vw_dashboard_employee_utilization", "Utilisasi karyawan berdasarkan task, jam, dan biaya."],
            ["vw_tugas_terhambat_blocked", "Daftar task blocked yang membutuhkan perhatian."],
            ["vw_erd_oltp_readiness", "Ringkasan kesiapan entity OLTP terhadap ERD."],
        ],
    )
    add_caption(doc, "Tabel 3. View utama yang digunakan dashboard.")
    add_heading(doc, "D. Insight Bisnis", 2)
    add_paragraph(
        doc,
        "KPI menunjukkan total biaya aktual sekitar Rp 9,33 miliar atau 10,88% dari total budget proyek. Line chart memperlihatkan perubahan biaya per bulan dan garis regresi sebagai baseline tren. Horizontal bar chart membantu membandingkan biaya aktual dengan budget pada project dengan biaya terbesar. Doughnut chart menunjukkan distribusi status task, terutama task Blocked yang menjadi indikator risiko operasional. Bubble chart membantu membaca karyawan dengan beban task, total jam, dan kontribusi biaya tinggi. Dengan demikian, dashboard mendukung pengambilan keputusan berbasis data pada aspek finansial, resource, dan risiko.",
    )
    add_heading(doc, "E. Interpretasi Visualisasi Dashboard", 2)
    add_paragraph(
        doc,
        "Visualisasi pertama adalah KPI cards. Visual ini digunakan untuk menampilkan angka utama secara cepat, seperti total proyek, total karyawan aktif, total jam kerja, dan total biaya aktual. KPI cards dipilih karena metrik ringkas lebih mudah dibaca dalam bentuk angka besar dibandingkan grafik."
    )
    add_paragraph(
        doc,
        "Visualisasi kedua adalah line chart tren biaya bulanan. Line chart dipilih karena data biaya bulanan berbentuk time-series. Garis biaya aktual menunjukkan perubahan biaya dari bulan ke bulan, sedangkan garis Linear Regression menunjukkan arah kecenderungan biaya secara umum. Jika garis regresi meningkat, maka biaya memiliki kecenderungan naik. Sebaliknya, jika garis regresi menurun, maka biaya cenderung berkurang."
    )
    add_paragraph(
        doc,
        "Visualisasi ketiga adalah doughnut chart status task. Chart ini digunakan untuk melihat komposisi status pekerjaan. Status Blocked menjadi indikator risiko karena menunjukkan pekerjaan yang terhambat. Dengan melihat proporsi status task, manajemen dapat mengetahui apakah proyek lebih banyak berada dalam kondisi selesai, berjalan, belum dimulai, atau terhambat."
    )
    add_paragraph(
        doc,
        "Visualisasi keempat adalah horizontal bar chart biaya aktual dan budget proyek. Bar chart horizontal dipilih karena nama proyek relatif panjang sehingga lebih mudah dibaca secara horizontal. Grafik ini membantu membandingkan apakah biaya aktual suatu proyek masih berada di bawah budget atau mulai mendekati batas anggaran."
    )
    add_paragraph(
        doc,
        "Visualisasi kelima adalah bubble chart utilisasi karyawan. Bubble chart digunakan karena dapat menampilkan tiga variabel sekaligus. Sumbu X menunjukkan jumlah task, sumbu Y menunjukkan total jam kerja, dan ukuran bubble menunjukkan total biaya kontribusi karyawan. Dengan visual ini, pengguna dapat mengetahui karyawan yang memiliki beban kerja tinggi dan kontribusi biaya besar."
    )
    add_paragraph(
        doc,
        "Visualisasi keenam adalah blocked task list. Visual ini tidak dibuat dalam bentuk chart karena data blocked task lebih membutuhkan detail. Daftar ini menampilkan nama task, proyek, karyawan yang bertanggung jawab, serta jumlah jam terhambat. Informasi tersebut lebih actionable karena dapat langsung digunakan untuk menentukan prioritas penyelesaian masalah."
    )

    add_heading(doc, "F. Analisis Hasil Linear Regression", 2)
    add_paragraph(
        doc,
        "Berdasarkan data biaya bulanan yang dihasilkan dari view vw_dashboard_monthly_trend, Linear Regression digunakan untuk membaca arah tren biaya. Variabel X merepresentasikan urutan bulan, sedangkan variabel Y merepresentasikan total biaya aktual pada bulan tersebut."
    )
    add_paragraph(
        doc,
        "Model regresi menghasilkan garis tren yang ditampilkan pada dashboard. Garis tren ini tidak hanya menunjukkan nilai biaya aktual, tetapi juga memberikan gambaran kecenderungan umum biaya proyek. Apabila biaya pada beberapa bulan mengalami fluktuasi, garis regresi membantu menyederhanakan pola tersebut menjadi arah tren yang lebih mudah dipahami."
    )
    add_paragraph(
        doc,
        "Hasil prediksi digunakan untuk memperkirakan biaya periode berikutnya. Prediksi ini dapat membantu manajemen menyiapkan kontrol biaya lebih awal. Misalnya, apabila prediksi biaya meningkat, maka project manager dapat melakukan evaluasi terhadap alokasi sumber daya, task yang terlalu lama, atau project yang berpotensi overbudget."
    )
    add_paragraph(
        doc,
        "Meskipun demikian, Linear Regression memiliki keterbatasan karena hanya membaca hubungan linear antara waktu dan biaya. Model ini belum mempertimbangkan variabel lain seperti tingkat kompleksitas proyek, jumlah anggota tim, perubahan scope, atau keterlambatan task. Oleh karena itu, hasil prediksi pada penelitian ini digunakan sebagai baseline awal, bukan sebagai satu-satunya dasar pengambilan keputusan."
    )

    add_heading(doc, "G. Kelebihan dan Keterbatasan Sistem", 2)
    add_paragraph(
        doc,
        "Kelebihan sistem yang dibangun adalah adanya pemisahan yang jelas antara OLTP, Data Mart, microservice API, dan dashboard. Pemisahan ini membuat sistem lebih mudah dijelaskan, dikembangkan, dan diuji. OLTP digunakan sebagai sumber data operasional, Data Mart digunakan sebagai sumber analitik, microservice API digunakan sebagai penghubung data, dan dashboard digunakan sebagai media visualisasi."
    )
    add_paragraph(
        doc,
        "Kelebihan lainnya adalah penggunaan Star Schema yang membuat query analitik lebih sederhana. Dengan adanya tabel fakta dan tabel dimensi, data dapat dianalisis berdasarkan waktu, proyek, karyawan, task, dan status. Struktur ini sesuai dengan kebutuhan Business Intelligence karena mendukung analisis multidimensi."
    )
    add_paragraph(
        doc,
        "Namun, sistem ini masih memiliki beberapa keterbatasan. Pertama, data yang digunakan masih berupa data simulasi atau hasil generate, sehingga pola biaya belum sepenuhnya merepresentasikan kondisi organisasi nyata. Kedua, algoritma prediksi masih menggunakan Linear Regression sederhana. Ketiga, dashboard belum memiliki fitur filter interaktif yang kompleks seperti filter per client, department, atau periode tertentu."
    )
    add_paragraph(
        doc,
        "Pengembangan selanjutnya dapat dilakukan dengan menambahkan materialized view untuk meningkatkan performa, menambahkan filter dashboard, serta membandingkan Linear Regression dengan metode prediksi lain seperti ARIMA, Random Forest Regression, atau XGBoost Regression."
    )

    add_heading(doc, "H. Diskusi", 2)
    add_paragraph(
        doc,
        "Implementasi ini menunjukkan bahwa Data Mart berbasis Star Schema mampu menyederhanakan kebutuhan analitik ERP Project Management. Dibandingkan kueri langsung ke OLTP, view Data Mart lebih siap untuk dashboard karena data telah distandardisasi, dihitung, dan diagregasi. Penggunaan Linear Regression dipilih karena mudah dijelaskan pada konteks akademik dan cukup untuk memberikan baseline prediksi biaya. Namun, model ini belum mempertimbangkan variabel eksternal seperti kompleksitas project, komposisi skill, atau perubahan scope. Pengembangan lanjutan dapat menambahkan model time-series yang lebih kompleks, indexing/materialized views, serta audit performa query.",
    )

    add_heading(doc, "IV. Kesimpulan")
    add_paragraph(
        doc,
        "Penelitian ini berhasil mengimplementasikan pipeline ETL dan Data Mart ERP Project Management berbasis PostgreSQL dengan pendekatan Star Schema. Pipeline memproses 5.000 record timesheet, memuat data ke dimensi dan fact table, serta menjaga integritas referensial tanpa orphaned records. Analytical views yang dibangun mampu mendukung dashboard BI untuk memantau biaya, budget, status task, utilisasi karyawan, risk task, dan readiness pipeline. Linear Regression berhasil diterapkan pada data biaya bulanan sebagai metode analisis tren dan prediksi sederhana. Hasil penelitian menunjukkan bahwa integrasi ETL, Data Mart, microservice API, dan dashboard web dapat menjadi solusi BI yang efektif untuk data operasional ERP skala menengah.",
    )

    add_heading(doc, "Daftar Pustaka")
    for ref in REFERENCES:
        add_paragraph(doc, ref)

    for section in doc.sections:
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer.text = "Jurnal ETL Data Mart ERP Project - Sovia Wahyuningtyas"

    for para in doc.paragraphs:
        for run in para.runs:
            run.font.name = "Times New Roman"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            if run.font.size is None:
                run.font.size = Pt(10)
    doc.paragraphs[0].runs[0].font.size = Pt(16)
    doc.paragraphs[0].runs[0].bold = True
    doc.save(output_path)


if __name__ == "__main__":
    build_doc(DOCX_EXTENDED_OUT)
    print(DOCX_EXTENDED_OUT)
