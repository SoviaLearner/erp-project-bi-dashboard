"use client";

import {
  AlertTriangle,
  BarChart3,
  BriefcaseBusiness,
  ChevronRight,
  Clock3,
  Cpu,
  Database,
  LineChart,
  Moon,
  RefreshCw,
  Sun,
  TrendingUp,
  Users,
  Workflow
} from "lucide-react";
import { Bar, Bubble, Doughnut, Line } from "react-chartjs-2";
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Filler,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip
} from "chart.js";
import { useEffect, useMemo, useState } from "react";

ChartJS.register(
  ArcElement,
  BarElement,
  CategoryScale,
  Filler,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip
);

const compactRupiah = new Intl.NumberFormat("id-ID", {
  style: "currency",
  currency: "IDR",
  notation: "compact",
  maximumFractionDigits: 2
});

const numberFormatter = new Intl.NumberFormat("id-ID", {
  maximumFractionDigits: 2
});

const sections = [
  { id: "overview", label: "Overview", icon: BarChart3 },
  { id: "forecast", label: "Forecast", icon: LineChart },
  { id: "project", label: "Project", icon: BriefcaseBusiness },
  { id: "resource", label: "Resource", icon: Users },
  { id: "risk", label: "Risk", icon: AlertTriangle },
  { id: "pipeline", label: "Pipeline", icon: Workflow }
];

function numeric(value) {
  if (value === null || value === undefined) return 0;
  return Number(value);
}

function formatNumber(value) {
  return numberFormatter.format(numeric(value));
}

function formatMoney(value) {
  return compactRupiah.format(numeric(value));
}

function KpiCard({ icon: Icon, label, value, tone, detail }) {
  return (
    <article className={`kpi-card ${tone}`}>
      <div className="kpi-icon">
        <Icon size={20} strokeWidth={2.2} />
      </div>
      <div>
        <p>{label}</p>
        <strong>{value}</strong>
        {detail ? <span>{detail}</span> : null}
      </div>
    </article>
  );
}

function Panel({ title, eyebrow, children, action, description }) {
  return (
    <section className="panel">
      <header className="panel-header">
        <div>
          {eyebrow ? <span>{eyebrow}</span> : null}
          <h2>{title}</h2>
          {description ? <p>{description}</p> : null}
        </div>
        {action}
      </header>
      {children}
    </section>
  );
}

function InfoCard({ icon: Icon, title, children }) {
  return (
    <article className="info-card">
      <div className="info-icon">
        <Icon size={18} />
      </div>
      <div>
        <h3>{title}</h3>
        <p>{children}</p>
      </div>
    </article>
  );
}

function buildChartOptions(theme, overrides = {}) {
  const dark = theme === "dark";
  const tick = dark ? "#a8b3c7" : "#64748b";
  const grid = dark ? "rgba(148, 163, 184, 0.18)" : "#e2e8f0";

  return {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: {
          boxWidth: 10,
          boxHeight: 10,
          color: tick,
          font: { family: "Inter", size: 11 }
        }
      },
      tooltip: {
        backgroundColor: dark ? "#020617" : "#0f172a",
        padding: 12,
        titleFont: { family: "Inter", size: 12, weight: "600" },
        bodyFont: { family: "Inter", size: 12 }
      },
      ...(overrides.plugins || {})
    },
    scales: overrides.scales || {
      x: {
        grid: { display: false },
        ticks: { color: tick, font: { family: "Inter", size: 11 } }
      },
      y: {
        grid: { color: grid },
        ticks: { color: tick, font: { family: "Inter", size: 11 } }
      }
    },
    ...overrides
  };
}

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [activeSection, setActiveSection] = useState("overview");
  const [theme, setTheme] = useState("dark");

  async function loadDashboard() {
    setLoading(true);
    setError("");
    try {
      const apiBaseUrl =
        process.env.NEXT_PUBLIC_DASHBOARD_API_URL || "http://localhost:4000";
      const response = await fetch(`${apiBaseUrl}/api/dashboard`, { cache: "no-store" });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.detail || payload.error);
      setData(payload);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  const monthlyChart = useMemo(() => {
    if (!data) return null;
    const actualLabels = data.monthly.map((row) => row.monthLabel);
    const forecastLabels = ["Forecast +1"];
    const labels = [...actualLabels, ...forecastLabels];

    return {
      labels,
      datasets: [
        {
          label: "Biaya aktual",
          data: [
            ...data.monthly.map((row) => row.total_biaya),
            ...Array(forecastLabels.length).fill(null)
          ],
          borderColor: "#38bdf8",
          backgroundColor: "rgba(56, 189, 248, 0.18)",
          fill: true,
          tension: 0.35,
          pointRadius: 3
        },
        {
          label: `Forecast terbaik: ${data.forecasting.bestModel}`,
          data: [
            ...data.monthly.map((row) => row.best_forecast),
            data.forecasting.nextForecast
          ],
          borderColor: "#f97316",
          borderDash: [6, 6],
          backgroundColor: "rgba(249, 115, 22, 0.08)",
          tension: 0.25,
          pointRadius: (context) => (context.dataIndex >= data.monthly.length ? 4 : 2)
        }
      ]
    };
  }, [data]);

  const projectChart = useMemo(() => {
    if (!data) return null;
    return {
      labels: data.projects.map((row) => row.nama_proyek),
      datasets: [
        {
          label: "Total biaya",
          data: data.projects.map((row) => numeric(row.total_biaya)),
          backgroundColor: "#14b8a6",
          borderRadius: 5
        },
        {
          label: "Budget",
          data: data.projects.map((row) => numeric(row.budget)),
          backgroundColor: "#94a3b8",
          borderRadius: 5
        }
      ]
    };
  }, [data]);

  const statusChart = useMemo(() => {
    if (!data) return null;
    return {
      labels: data.statuses.map((row) => row.status_tugas),
      datasets: [
        {
          label: "Jumlah task",
          data: data.statuses.map((row) => numeric(row.jumlah_tugas)),
          backgroundColor: ["#f59e0b", "#3b82f6", "#ef4444", "#22c55e"],
          borderWidth: 0
        }
      ]
    };
  }, [data]);

  const employeeBubble = useMemo(() => {
    if (!data) return null;
    return {
      datasets: data.employees.map((row, index) => ({
        label: row.nama_lengkap,
        data: [
          {
            x: numeric(row.jumlah_tugas),
            y: numeric(row.total_jam),
            r: Math.max(6, Math.min(24, numeric(row.total_biaya) / 8000000))
          }
        ],
        backgroundColor: [
          "#38bdf8",
          "#14b8a6",
          "#f59e0b",
          "#ef4444",
          "#a78bfa",
          "#22c55e"
        ][index % 6]
      }))
    };
  }, [data]);

  if (loading) {
    return (
      <main className="app-shell center-state" data-theme={theme}>
        <RefreshCw className="spin" size={28} />
        <p>Memuat data mart PostgreSQL...</p>
      </main>
    );
  }

  if (error) {
    return (
      <main className="app-shell center-state" data-theme={theme}>
        <AlertTriangle size={32} />
        <h1>Dashboard belum bisa dibuka</h1>
        <p>{error}</p>
        <button className="icon-button text-button" onClick={loadDashboard}>
          <RefreshCw size={16} />
          Muat ulang
        </button>
      </main>
    );
  }

  const kpi = data.kpi || {};
  const nextForecast = data.forecasting.nextForecast;
  const activeLabel = sections.find((item) => item.id === activeSection)?.label;
  const chartOptions = buildChartOptions(theme);

  return (
    <main className="app-shell dashboard-shell" data-theme={theme}>
      <aside className="sidebar">
        <div className="brand-block">
          <div className="brand-mark">SW</div>
          <div>
            <p>Data Mart BI</p>
            <strong>ERP Project</strong>
          </div>
        </div>

        <nav className="side-nav" aria-label="Dashboard sections">
          {sections.map((item) => {
            const Icon = item.icon;
            return (
              <button
                className={activeSection === item.id ? "active" : ""}
                key={item.id}
                onClick={() => setActiveSection(item.id)}
              >
                <Icon size={17} />
                <span>{item.label}</span>
                <ChevronRight size={15} />
              </button>
            );
          })}
        </nav>

        <div className="sidebar-footer">
          <button
            className="mode-toggle"
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
          >
            {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
            {theme === "dark" ? "Light mode" : "Dark mode"}
          </button>
          <p>Created by</p>
          <strong>Sovia Wahyuningtyas</strong>
        </div>
      </aside>

      <section className="content-shell">
        <header className="topbar">
          <div>
            <p>PostgreSQL, Next.js, Chart.js, Microservice API</p>
            <h1>ERP Project BI Dashboard</h1>
            <span>{activeLabel} section</span>
          </div>
          <button className="icon-button text-button" onClick={loadDashboard} title="Muat ulang data">
            <RefreshCw size={16} />
            Refresh
          </button>
        </header>

        {activeSection === "overview" ? (
          <>
            <section className="kpi-grid">
              <KpiCard icon={BriefcaseBusiness} label="Project" value={formatNumber(kpi.total_proyek)} detail={`${formatNumber(kpi.total_timesheet)} timesheet`} tone="blue" />
              <KpiCard icon={Users} label="Karyawan Aktif" value={formatNumber(kpi.total_karyawan_aktif)} detail={`${formatNumber(kpi.total_tugas)} task`} tone="teal" />
              <KpiCard icon={Clock3} label="Jam Kerja" value={formatNumber(kpi.total_jam_kerja)} detail="akumulasi fact table" tone="amber" />
              <KpiCard icon={TrendingUp} label="Biaya Aktual" value={formatMoney(kpi.total_biaya_aktual)} detail={`${formatNumber(kpi.pct_budget_terpakai)}% budget`} tone="rose" />
            </section>

            <section className="info-grid">
              <InfoCard icon={Cpu} title="Dibuat Pakai Apa">
                Dashboard dibuat dengan Next.js sebagai frontend, Chart.js untuk visualisasi, Node.js microservice sebagai API, dan PostgreSQL sebagai Data Mart.
              </InfoCard>
              <InfoCard icon={BarChart3} title="Insight Bisnis">
                Sistem membandingkan Moving Average dan Exponential Smoothing, lalu memilih {data.forecasting.bestModel} sebagai model terbaik berdasarkan MAE/MAPE terkecil.
              </InfoCard>
              <InfoCard icon={Database} title="Fungsi Dashboard">
                Dashboard berfungsi sebagai layer BI untuk membaca hasil ETL Star Schema tanpa query langsung ke tabel OLTP.
              </InfoCard>
            </section>

            <section className="dashboard-grid">
              <Panel title="Tren Biaya dan Prediksi" eyebrow="Forecasting MA vs ES" description="Dashboard membandingkan Moving Average dan Exponential Smoothing, lalu memakai model dengan MAE/MAPE terkecil sebagai forecast terbaik." action={<span className="forecast-pill">{formatMoney(nextForecast)}</span>}>
                <div className="chart-area large">{monthlyChart ? <Line data={monthlyChart} options={chartOptions} /> : null}</div>
              </Panel>
              <Panel title="Status Task" eyebrow="Operasional" description="Komposisi status task memperlihatkan kesehatan pekerjaan proyek. Bagian Blocked perlu dipantau karena dapat menahan progress.">
                <div className="chart-area donut">{statusChart ? <Doughnut data={statusChart} options={buildChartOptions(theme, { cutout: "62%", scales: {} })} /> : null}</div>
              </Panel>
            </section>
          </>
        ) : null}

        {activeSection === "forecast" ? (
          <section className="single-grid">
            <Panel title="Analisis Forecasting Biaya Bulanan" eyebrow="Moving Average vs Exponential Smoothing" description="Data biaya diambil dari view monthly trend. API microservice menghitung forecast MA dan ES, mengevaluasi MAE/MAPE, lalu memilih Best Model otomatis.">
              <div className="chart-area xl">{monthlyChart ? <Line data={monthlyChart} options={chartOptions} /> : null}</div>
              <div className="forecast-summary">
                {data.forecasting.comparison.map((row) => (
                  <article key={row.model}>
                    <span>{row.model}</span>
                    <strong>MAE {formatNumber(row.mae)}</strong>
                    <small>MAPE {formatNumber(row.mape)}%</small>
                  </article>
                ))}
                <article>
                  <span>Best Model</span>
                  <strong>{data.forecasting.bestModel}</strong>
                  <small>Next {formatMoney(data.forecasting.nextForecast)}</small>
                </article>
              </div>
            </Panel>
          </section>
        ) : null}

        {activeSection === "project" ? (
          <section className="single-grid">
            <Panel title="Biaya Aktual vs Budget Project" eyebrow="Financial control" description="Horizontal bar dipilih karena nama project panjang dan perbandingan biaya vs budget lebih mudah dibaca dari kiri ke kanan.">
              <div className="chart-area xl">{projectChart ? <Bar data={projectChart} options={buildChartOptions(theme, { indexAxis: "y" })} /> : null}</div>
            </Panel>
            <Panel title="Project Paling Mahal" eyebrow="Prioritas finansial">
              <ProjectTable projects={data.projects} />
            </Panel>
          </section>
        ) : null}

        {activeSection === "resource" ? (
          <section className="single-grid">
            <Panel title="Utilisasi Karyawan" eyebrow="Resource productivity" description="Bubble chart dipakai karena bisa membawa tiga variabel sekaligus: jumlah task, total jam kerja, dan ukuran biaya kontribusi.">
              <div className="chart-area xl">
                {employeeBubble ? (
                  <Bubble
                    data={employeeBubble}
                    options={buildChartOptions(theme, {
                      plugins: { legend: { display: false } },
                      scales: {
                        x: {
                          ...chartOptions.scales.x,
                          title: { display: true, text: "Jumlah task", color: theme === "dark" ? "#a8b3c7" : "#64748b" }
                        },
                        y: {
                          ...chartOptions.scales.y,
                          title: { display: true, text: "Total jam", color: theme === "dark" ? "#a8b3c7" : "#64748b" }
                        }
                      }
                    })}
                  />
                ) : null}
              </div>
            </Panel>
          </section>
        ) : null}

        {activeSection === "risk" ? (
          <section className="table-grid">
            <Panel title="Task Terhambat" eyebrow="Blocked risk" description="Daftar dipilih karena risk task perlu detail nama task, project, PIC, dan jam terhambat agar langsung actionable.">
              <BlockedList tasks={data.blockedTasks} />
            </Panel>
            <Panel title="Status Task" eyebrow="Operational risk">
              <div className="chart-area donut">{statusChart ? <Doughnut data={statusChart} options={buildChartOptions(theme, { cutout: "62%", scales: {} })} /> : null}</div>
            </Panel>
          </section>
        ) : null}

        {activeSection === "pipeline" ? (
          <section className="single-grid">
            <Panel title="Flow Pipeline ETL ke Dashboard" eyebrow="Architecture" description="Flow ini menunjukkan pemisahan OLTP, Data Mart, API microservice, dan frontend dashboard.">
              <div className="pipeline-flow">
                {["OLTP ERP", "Extract", "Transform", "Load Star Schema", "Analytical Views", "API Microservice", "Next.js Dashboard"].map((step, index) => (
                  <article key={step}>
                    <span>{index + 1}</span>
                    <strong>{step}</strong>
                  </article>
                ))}
              </div>
            </Panel>

            <section className="readiness-strip">
              <div><Database size={18} /><span>OLTP ERD readiness</span></div>
              {data.readiness.map((row) => (
                <article key={row.entity_name}>
                  <strong>{row.entity_name}</strong>
                  <span>{formatNumber(row.row_count)}</span>
                </article>
              ))}
            </section>
          </section>
        ) : null}
      </section>
    </main>
  );
}

function ProjectTable({ projects }) {
  return (
    <div className="data-table">
      <table>
        <thead>
          <tr>
            <th>Project</th>
            <th>Client</th>
            <th>Biaya</th>
            <th>Budget</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {projects.slice(0, 8).map((row) => (
            <tr key={row.project_id}>
              <td>{row.nama_proyek}</td>
              <td>{row.client_nama}</td>
              <td>{formatMoney(row.total_biaya)}</td>
              <td>{formatMoney(row.budget)}</td>
              <td><span className="status-chip">{row.status_budget}</span></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function BlockedList({ tasks }) {
  return (
    <div className="blocked-list">
      {tasks.map((task) => (
        <article key={`${task.nama_tugas}-${task.assigned_to}-${task.tanggal}`}>
          <AlertTriangle size={16} />
          <div>
            <strong>{task.nama_tugas}</strong>
            <span>{task.nama_proyek} - {task.assigned_to}</span>
          </div>
          <p>{formatNumber(task.jam_terhambat)} jam</p>
        </article>
      ))}
    </div>
  );
}
