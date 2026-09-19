# Dokumentasi Dashboard ETL ERP Project

## Tujuan Dashboard

Dashboard ini dibuat untuk menampilkan hasil ETL dan Data Mart ERP Project Management berbasis PostgreSQL. Fokus visualisasinya mengikuti tema revisi penelitian: integrasi OLTP ke Star Schema, analisis biaya proyek, produktivitas sumber daya, status operasional task, dan forecasting biaya menggunakan Moving Average serta Exponential Smoothing.

## View yang Digunakan

| View | Dipakai untuk | Alasan |
|---|---|---|
| `datamart.vw_dashboard_kpi` | Kartu KPI utama | Ringkas untuk menampilkan total project, karyawan aktif, task, timesheet, jam kerja, biaya aktual, budget, dan persentase budget terpakai. |
| `datamart.vw_dashboard_monthly_trend` | Line chart tren biaya bulanan | Data sudah agregat per bulan sehingga cocok untuk time-series dan dasar forecasting MA/ES. |
| `datamart.vw_dashboard_project_overview` | Bar chart biaya vs budget dan tabel project paling mahal | Membandingkan beban biaya aktual terhadap budget per project. |
| `datamart.vw_dashboard_task_status` | Doughnut chart status task | Menunjukkan komposisi task berdasarkan status operasional seperti `To Do`, `In Progress`, `Blocked`, dan `Done`. |
| `datamart.vw_dashboard_employee_utilization` | Bubble chart utilisasi karyawan | Menghubungkan jumlah task, total jam, dan total biaya per karyawan dalam satu visual. |
| `datamart.vw_tugas_terhambat_blocked` | Daftar task blocked/risk | Menyorot task yang terhambat agar mudah diprioritaskan. |
| `datamart.vw_erd_oltp_readiness` | Strip readiness entity OLTP | Menunjukkan kesiapan entity OLTP terhadap ERD setelah perapihan schema. |

## Flow Pipeline

1. **OLTP Source**

   Data operasional berasal dari schema `oltp`, yaitu `client`, `department`, `employee`, `project`, `project_assignment`, `task`, dan `timesheet`.

2. **Extract**

   Data diambil dari tabel OLTP. Contoh sumber utama fact adalah `timesheet`, lalu direlasikan ke `task`, `project`, dan `employee`.

3. **Transform**

   Transformasi dilakukan di PostgreSQL:

   - Standardisasi status task menjadi `To Do`, `In Progress`, `Blocked`, dan `Done`.
   - Normalisasi department dari teks menjadi entity `oltp.department`.
   - Pembuatan `project_assignment` dari pasangan unik project dan employee pada timesheet.
   - Perhitungan `biaya_aktual = hours_worked * tarif_jam`.
   - Pembentukan dimensi waktu dari tanggal timesheet.

4. **Load**

   Hasil transformasi dimasukkan ke schema `datamart` dengan pendekatan Star Schema:

   - Dimension table: `dim_waktu`, `dim_proyek`, `dim_sumber_daya`, `dim_tugas`, `dim_status`.
   - Fact table: `fakta_aktivitas_proyek`.

5. **Refresh ETL**

   Pipeline bisa dijalankan ulang dengan:

   ```sql
   CALL datamart.refresh_project_datamart();
   ```

6. **Analytical Views**

   View dashboard mengagregasi fact dan dimension table agar API tidak melakukan query analitik berat secara langsung dari OLTP.

7. **Microservice API Layer**

   Microservice `services/dashboard-api/server.js` membaca view PostgreSQL menggunakan library `pg`, lalu mengirim JSON ke frontend melalui endpoint `GET /api/dashboard`.

8. **Dashboard Layer**

   Frontend Next.js menampilkan data menggunakan Chart.js. Perhitungan Moving Average, Exponential Smoothing, MAE, MAPE, dan Best Model dilakukan oleh microservice API.

## Alasan Memilih Chart

| Visualisasi | Chart | Kenapa cocok |
|---|---|---|
| KPI utama | KPI cards | Angka ringkas seperti total biaya, total jam, dan jumlah project lebih cepat dibaca sebagai kartu daripada grafik. |
| Tren biaya bulanan + prediksi | Line chart | Data berbentuk time-series, sehingga line chart paling jelas untuk membandingkan aktual dan forecast terbaik. |
| Biaya aktual vs budget project | Horizontal bar chart | Memudahkan perbandingan antar project, terutama nama project cukup panjang. Horizontal bar lebih mudah dibaca daripada vertical bar. |
| Komposisi status task | Doughnut chart | Status task bersifat kategori dengan jumlah terbatas. Doughnut chart cepat menunjukkan proporsi status seperti blocked atau done. |
| Utilisasi karyawan | Bubble chart | Tiga metrik dapat digabung: sumbu X untuk jumlah task, sumbu Y untuk total jam, dan ukuran bubble untuk total biaya. |
| Task blocked | Compact list | Task bermasalah butuh detail nama task, project, PIC, dan jam. Daftar lebih actionable daripada chart. |
| Readiness ERD | Entity strip | Untuk laporan implementasi, jumlah baris per entity cukup ditampilkan sebagai ringkasan validasi. |

## File Implementasi

| File | Fungsi |
|---|---|
| `app/page.jsx` | Halaman dashboard, komponen chart, tabel, KPI, dan state fetch API. |
| `services/dashboard-api/server.js` | Microservice API JSON yang mengambil data dari view PostgreSQL, menghitung MA/ES, MAE/MAPE, dan memilih Best Model. |
| `lib/db.js` | Koneksi PostgreSQL menggunakan `pg.Pool`. |
| `app/styles.css` | Styling dashboard responsif dengan HTML/CSS. |
| `package.json` | Dependency Next.js, Chart.js, React Chart.js, PostgreSQL driver, dan icon. |

## Cara Menjalankan

Jalankan dua terminal.

Terminal 1 untuk microservice API:

```powershell
npm run dev:api
```

API akan berjalan di:

```txt
http://localhost:4000
```

Cek health check:

```txt
http://localhost:4000/health
```

Terminal 2 untuk frontend Next.js. Pada komputer ini port `3000` sedang dipakai Grafana, jadi gunakan port `3005`:

```powershell
npm run dev:web -- -p 3005
```

Dashboard akan berjalan di:

```txt
http://localhost:3005
```

Jika port API ingin diganti:

```powershell
$env:API_PORT=4100
npm run dev:api
```

Jika frontend perlu diarahkan ke API port lain:

```powershell
$env:NEXT_PUBLIC_DASHBOARD_API_URL="http://localhost:4100"
npm run dev:web
```

## Konfigurasi Database

Default koneksi yang digunakan:

```txt
PGHOST=localhost
PGPORT=5432
PGDATABASE=erp_project_oltp_new
PGUSER=postgres
PGPASSWORD=admin
```

Jika ingin mengganti koneksi, gunakan environment variable dengan nama yang sama.

## Hasil Validasi Data

| Metrik | Hasil |
|---|---:|
| Fact table `fakta_aktivitas_proyek` | 5.000 baris |
| Total project | 55 |
| Total karyawan aktif di fact | 149 |
| Total task aktif di fact | 274 |
| Total jam kerja | 37.441,43 |
| Total biaya aktual | Rp 9.329.581.430 |
| View blocked task | 1.443 baris |

## Rekomendasi Saat Presentasi

Mulai dari KPI untuk menunjukkan ETL berhasil menghasilkan angka ringkas. Lanjutkan ke line chart untuk menjelaskan forecasting Moving Average vs Exponential Smoothing, kemudian bar chart budget untuk membahas biaya per project, doughnut untuk status operasional task, dan bubble chart untuk produktivitas karyawan. Tutup dengan readiness strip sebagai bukti bahwa schema OLTP sudah sesuai ERD dan siap dipakai dashboard.
