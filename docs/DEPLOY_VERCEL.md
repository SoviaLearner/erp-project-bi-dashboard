# Deploy ERP Project BI Dashboard ke Vercel

Konfigurasi `vercel.json` sudah disiapkan untuk mode snapshot. Vercel memakai builder Next.js standar, sedangkan data dashboard dibaca dari `public/dashboard.json`, sehingga deployment tidak bergantung pada PostgreSQL lokal atau API localhost.

## Alur pembaruan data

```powershell
npm run snapshot
git add public/dashboard.json
git commit -m "Update dashboard snapshot"
git push
```

Setelah push, Vercel akan membuat deployment baru otomatis jika repository sudah dihubungkan.

## Catatan

Mode ini menampilkan snapshot data terakhir. Untuk data live, PostgreSQL harus dipindahkan ke database cloud dan API harus dideploy sebagai serverless/API service.
