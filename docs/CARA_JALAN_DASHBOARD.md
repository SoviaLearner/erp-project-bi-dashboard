# Cara Jalan Dashboard Microservice

Arsitektur:

```txt
PostgreSQL erp_project_oltp_new
        |
        v
Dashboard API Microservice :4000
        |
        v
Next.js Dashboard Frontend :3005
```

## 1. Jalankan API Microservice

```powershell
cd "C:\Project DW ETL"
npm run dev:api
```

Cek API:

```txt
http://localhost:4000/health
http://localhost:4000/api/dashboard
```

## 2. Jalankan Frontend

Port `3000` di komputer ini sedang dipakai Grafana, jadi gunakan `3005`.

```powershell
cd "C:\Project DW ETL"
npm run dev:web -- -p 3005
```

Buka:

```txt
http://localhost:3005
```

## 3. Kalau Port API Diubah

Misalnya API mau dijalankan di `4100`:

```powershell
$env:API_PORT=4100
npm run dev:api
```

Frontend harus diarahkan ke API itu:

```powershell
$env:NEXT_PUBLIC_DASHBOARD_API_URL="http://localhost:4100"
npm run dev:web -- -p 3005
```

## View Utama yang Dipakai

```txt
datamart.vw_dashboard_kpi
datamart.vw_dashboard_monthly_trend
datamart.vw_dashboard_project_overview
datamart.vw_dashboard_task_status
datamart.vw_dashboard_employee_utilization
datamart.vw_tugas_terhambat_blocked
datamart.vw_erd_oltp_readiness
```

## Kenapa Microservice

Microservice dipilih supaya frontend dan akses database terpisah. Next.js cukup menjadi UI, sedangkan koneksi PostgreSQL dan query view ada di API service. Ini lebih mudah dijelaskan di laporan dan lebih mirip arsitektur BI production sederhana.
