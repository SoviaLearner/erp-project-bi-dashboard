"use client";

import {
  AlertTriangle,
  BarChart3,
  BriefcaseBusiness,
  ChevronRight,
  CheckCircle2,
  Clock3,
  ChevronLeft,
  Database,
  Filter,
  Gauge,
  LineChart,
  Menu,
  Moon,
  RefreshCw,
  Target,
  Sun,
  TrendingUp,
  Users,
  UserRound,
  Workflow,
  X
} from "lucide-react";
import { Bar, Bubble, Doughnut, Line } from "react-chartjs-2";
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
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
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip
);

const quadrantLinesPlugin = {
  id: "quadrantLines",
  afterDraw(chart, _args, options) {
    if (!options?.xValue || !options?.yValue) return;
    const xScale = chart.scales.x;
    const yScale = chart.scales.y;
    const { ctx } = chart;
    const x = xScale.getPixelForValue(options.xValue);
    const y = yScale.getPixelForValue(options.yValue);

    ctx.save();
    ctx.strokeStyle = options.color || "rgba(148, 163, 184, 0.55)";
    ctx.lineWidth = 1;
    ctx.setLineDash([5, 5]);
    ctx.beginPath();
    ctx.moveTo(x, yScale.top);
    ctx.lineTo(x, yScale.bottom);
    ctx.moveTo(xScale.left, y);
    ctx.lineTo(xScale.right, y);
    ctx.stroke();
    ctx.restore();
  }
};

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

function budgetDelta(row) {
  return numeric(row.total_biaya) - numeric(row.budget);
}

function budgetTone(row) {
  const ratio = numeric(row.pct_budget_terpakai);
  if (budgetDelta(row) > 0) return "over-budget";
  if (ratio >= 85) return "near-budget";
  return "within-budget";
}

function statusColor(status) {
  return {
    Blocked: "#ef4444",
    "In Progress": "#3b82f6",
    "To Do": "#f59e0b",
    Done: "#22c55e"
  }[status] || "#94a3b8";
}

function formatDate(value) {
  if (!value) return "-";
  return new Date(value).toLocaleDateString("id-ID", { day: "2-digit", month: "short", year: "numeric" });
}

function MiniStat({ label, value, detail, tone = "blue" }) {
  return (
    <article className={`mini-stat ${tone}`}>
      <span>{label}</span>
      <strong>{value}</strong>
      {detail ? <small>{detail}</small> : null}
    </article>
  );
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

function FilterBar({ data, filters, onChange, onReset }) {
  const periods = [...new Map((data.monthly || []).map((row) => {
    const value = row.monthLabel || String(row.tahun);
    return [value, { value, label: value }];
  })).values()];
  const projects = [...new Set((data.projects || []).map((row) => row.nama_proyek))];
  const statuses = [...new Set((data.projects || []).map((row) => row.status_proyek))];
  const people = [...new Set([
    ...(data.employees || []).map((row) => row.nama_lengkap),
    ...(data.blockedTasks || []).map((row) => row.assigned_to)
  ])].sort();
  const activeFilterCount = Object.values(filters).filter((value) => value !== "all").length;

  return (
    <section className="filter-bar" aria-label="Filter global dashboard">
      <div className="filter-heading"><Filter size={16} /><strong>Filter analisis</strong></div>
      <label>
        Periode
        <select value={filters.period} onChange={(event) => onChange("period", event.target.value)}>
          <option value="all">Semua periode</option>
          {periods.map((period) => <option key={period.value} value={period.value}>{period.label}</option>)}
        </select>
      </label>
      <label>
        Project
        <select value={filters.project} onChange={(event) => onChange("project", event.target.value)}>
          <option value="all">Semua project</option>
          {projects.map((project) => <option key={project} value={project}>{project}</option>)}
        </select>
      </label>
      <label>
        Status project
        <select value={filters.status} onChange={(event) => onChange("status", event.target.value)}>
          <option value="all">Semua status</option>
          {statuses.map((status) => <option key={status} value={status}>{status}</option>)}
        </select>
      </label>
      <label>
        PIC
        <select value={filters.pic} onChange={(event) => onChange("pic", event.target.value)}>
          <option value="all">Semua PIC</option>
          {people.map((person) => <option key={person} value={person}>{person}</option>)}
        </select>
      </label>
      <div className="filter-status" aria-live="polite">
        <span>{activeFilterCount ? `${activeFilterCount} filter aktif` : "Semua data"}</span>
        {activeFilterCount ? <button type="button" className="filter-reset" onClick={onReset}>Reset</button> : null}
      </div>
    </section>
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
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [filters, setFilters] = useState({ period: "all", project: "all", status: "all", pic: "all" });

  async function loadDashboard() {
    setLoading(true);
    setError("");
    try {
      const apiBaseUrl =
        process.env.NEXT_PUBLIC_DASHBOARD_API_URL || "http://localhost:4000";
      const isVercelSnapshot =
        typeof window !== "undefined" && window.location.hostname.endsWith(".vercel.app");
      const useStaticSnapshot =
        process.env.NEXT_PUBLIC_STATIC_DATA === "true" || isVercelSnapshot;
      const endpoint =
        useStaticSnapshot
          ? "/dashboard.json"
          : `${apiBaseUrl}/api/dashboard`;
      const response = await fetch(endpoint, { cache: "no-store" });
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

  useEffect(() => {
    const requestedSection = new URLSearchParams(window.location.search).get("section");
    if (sections.some((item) => item.id === requestedSection)) setActiveSection(requestedSection);
  }, []);

  const filteredMonthly = useMemo(() => {
    if (!data) return [];
    return data.monthly.filter((row) => filters.period === "all" || (row.monthLabel || String(row.tahun)) === filters.period);
  }, [data, filters.period]);

  const filteredProjects = useMemo(() => {
    if (!data) return [];
    return data.projects.filter((row) => {
      const projectMatch = filters.project === "all" || row.nama_proyek === filters.project;
      const statusMatch = filters.status === "all" || row.status_proyek === filters.status;
      return projectMatch && statusMatch;
    });
  }, [data, filters.project, filters.status]);

  const filteredEmployees = useMemo(() => {
    if (!data) return [];
    return data.employees.filter((row) => filters.pic === "all" || row.nama_lengkap === filters.pic);
  }, [data, filters.pic]);

  const filteredBlockedTasks = useMemo(() => {
    if (!data) return [];
    const projectStatusByName = new Map((data.projects || []).map((row) => [row.nama_proyek, row.status_proyek]));
    return data.blockedTasks.filter((row) => {
      const projectMatch = filters.project === "all" || row.nama_proyek === filters.project;
      const picMatch = filters.pic === "all" || row.assigned_to === filters.pic;
      const statusMatch = filters.status === "all" || projectStatusByName.get(row.nama_proyek) === filters.status;
      const periodMatch = filters.period === "all" || new Date(row.tanggal).toLocaleDateString("id-ID", { month: "short", year: "2-digit" }) === filters.period;
      return projectMatch && picMatch && statusMatch && periodMatch;
    });
  }, [data, filters.period, filters.pic, filters.project, filters.status]);

  const filteredStatuses = useMemo(() => {
    if (!data) return [];
    const hasNarrowingFilter = Object.values(filters).some((value) => value !== "all");
    return data.statuses
      .map((row) => row.status_tugas === "Blocked" && hasNarrowingFilter
        ? { ...row, jumlah_tugas: filteredBlockedTasks.length }
        : row)
      .filter((row) => !hasNarrowingFilter || numeric(row.jumlah_tugas) > 0)
      .sort((a, b) => numeric(b.jumlah_tugas) - numeric(a.jumlah_tugas));
  }, [data, filteredBlockedTasks, filters]);

  const monthlyChart = useMemo(() => {
    if (!data || !filteredMonthly.length) return null;
    const actualLabels = filteredMonthly.map((row) => row.monthLabel);
    const forecastLabels = ["Forecast +1"];
    const labels = [...actualLabels, ...forecastLabels];
    const largestGapIndex = filteredMonthly.reduce((largest, row, index, rows) => {
      if (row.best_forecast === null || row.best_forecast === undefined) return largest;
      if (largest === -1) return index;
      const currentGap = Math.abs(numeric(row.total_biaya) - numeric(row.best_forecast));
      const largestGap = Math.abs(numeric(rows[largest].total_biaya) - numeric(rows[largest].best_forecast));
      return currentGap > largestGap ? index : largest;
    }, -1);

    return {
      labels,
      datasets: [
        {
          label: "Biaya aktual",
          data: [
            ...filteredMonthly.map((row) => row.total_biaya),
            ...Array(forecastLabels.length).fill(null)
          ],
          borderColor: "#38bdf8",
          backgroundColor: "#38bdf8",
          fill: false,
          tension: 0.2,
          pointRadius: filteredMonthly.map((_, index) => index === largestGapIndex ? 6 : 3),
          pointBackgroundColor: filteredMonthly.map((_, index) => index === largestGapIndex ? "#ef4444" : "#38bdf8"),
          pointBorderColor: filteredMonthly.map((_, index) => index === largestGapIndex ? "#fecaca" : "#38bdf8")
        },
        {
          label: `Forecast terbaik: ${data.forecasting.bestModel}`,
          data: [
            ...filteredMonthly.map((row) => row.best_forecast),
            data.forecasting.nextForecast
          ],
          borderColor: "#f97316",
          borderDash: [6, 6],
          tension: 0.25,
          pointRadius: (context) => (context.dataIndex >= filteredMonthly.length ? 5 : 2)
        }
      ],
      largestGapIndex
    };
  }, [data, filteredMonthly]);

  const projectChart = useMemo(() => {
    if (!data) return null;
    const projects = filteredProjects
      .slice()
      .sort((a, b) => budgetDelta(b) - budgetDelta(a))
      .slice(0, 10);
    return {
      labels: projects.map((row) => row.nama_proyek),
      datasets: [
        {
          label: "Biaya aktual",
          data: projects.map((row) => numeric(row.total_biaya)),
          backgroundColor: projects.map((row) => budgetTone(row) === "over-budget" ? "#ef4444" : budgetTone(row) === "near-budget" ? "#f59e0b" : "#14b8a6"),
          borderRadius: 5
        },
        {
          label: "Budget",
          data: projects.map((row) => numeric(row.budget)),
          backgroundColor: "#94a3b8",
          borderRadius: 5
        }
      ]
    };
  }, [data, filteredProjects]);

  const statusChart = useMemo(() => {
    if (!data) return null;
    const statuses = filteredStatuses;
    return {
      labels: statuses.map((row) => row.status_tugas),
      datasets: [
        {
          label: "Jumlah task",
          data: statuses.map((row) => numeric(row.jumlah_tugas)),
          backgroundColor: statuses.map((row) => statusColor(row.status_tugas)),
          borderRadius: 5,
          borderWidth: 0
        }
      ]
    };
  }, [data, filteredStatuses]);

  const employeeBubble = useMemo(() => {
    if (!data) return null;
    const employees = filteredEmployees;
    const averageTask = employees.reduce((sum, row) => sum + numeric(row.jumlah_tugas), 0) / (employees.length || 1);
    const averageHours = employees.reduce((sum, row) => sum + numeric(row.total_jam), 0) / (employees.length || 1);
    return {
      datasets: [{
        label: "Karyawan",
        data: employees.map((row) => ({
          x: numeric(row.jumlah_tugas),
          y: numeric(row.total_jam),
          r: Math.max(6, Math.min(24, numeric(row.total_biaya) / 8000000)),
          label: row.nama_lengkap
        })),
        backgroundColor: "rgba(56, 189, 248, 0.65)",
        borderColor: "#38bdf8",
        borderWidth: 1
      }],
      averageTask,
      averageHours
    };
  }, [data, filteredEmployees]);

  const kpi = data?.kpi || {};
  const filteredKpi = useMemo(() => {
    const projectScopeActive = filters.project !== "all" || filters.status !== "all";
    const periodScopeActive = filters.period !== "all";
    const projectRows = filteredProjects;
    const monthlyRows = filteredMonthly;
    const projectCost = projectRows.reduce((sum, row) => sum + numeric(row.total_biaya), 0);
    const projectBudget = projectRows.reduce((sum, row) => sum + numeric(row.budget), 0);
    const projectHours = projectRows.reduce((sum, row) => sum + numeric(row.total_jam), 0);
    const projectTasks = projectRows.reduce((sum, row) => sum + numeric(row.jumlah_tugas), 0);
    const monthlyCost = monthlyRows.reduce((sum, row) => sum + numeric(row.total_biaya), 0);
    const monthlyHours = monthlyRows.reduce((sum, row) => sum + numeric(row.total_jam), 0);
    const monthlyLogs = monthlyRows.reduce((sum, row) => sum + numeric(row.jumlah_log), 0);
    const totalBudget = projectScopeActive ? projectBudget : numeric(kpi.total_budget_proyek);
    const totalCost = projectScopeActive ? projectCost : periodScopeActive ? monthlyCost : numeric(kpi.total_biaya_aktual);
    return {
      ...kpi,
      total_proyek: projectScopeActive ? projectRows.length : periodScopeActive ? Math.max(...monthlyRows.map((row) => numeric(row.jumlah_proyek_aktif)), 0) : kpi.total_proyek,
      total_karyawan_aktif: filters.pic !== "all" ? filteredEmployees.length : kpi.total_karyawan_aktif,
      total_tugas: projectScopeActive ? projectTasks : kpi.total_tugas,
      total_timesheet: periodScopeActive ? monthlyLogs : kpi.total_timesheet,
      total_jam_kerja: projectScopeActive ? projectHours : periodScopeActive ? monthlyHours : kpi.total_jam_kerja,
      total_biaya_aktual: totalCost,
      total_budget_proyek: totalBudget,
      pct_budget_terpakai: totalBudget ? (totalCost / totalBudget) * 100 : 0
    };
  }, [data, filteredEmployees, filteredMonthly, filteredProjects, filters, kpi]);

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

  const nextForecast = data.forecasting.nextForecast;
  const activeLabel = sections.find((item) => item.id === activeSection)?.label;
  const chartOptions = buildChartOptions(theme);
  const hasNarrowingFilter = Object.values(filters).some((value) => value !== "all");
  const blockedTotal = hasNarrowingFilter
    ? filteredBlockedTasks.length
    : numeric(data.statuses.find((row) => row.status_tugas === "Blocked")?.jumlah_tugas);
  const blockedHours = filteredBlockedTasks.reduce((sum, row) => sum + numeric(row.jam_terhambat), 0);
  const rankedProjects = filteredProjects.slice().sort((a, b) => budgetDelta(b) - budgetDelta(a));
  const overBudgetProjects = rankedProjects.filter((row) => budgetDelta(row) > 0);
  const nearBudgetProjects = rankedProjects.filter((row) => budgetDelta(row) <= 0 && numeric(row.pct_budget_terpakai) >= 85);
  const averageTask = filteredEmployees.reduce((sum, row) => sum + numeric(row.jumlah_tugas), 0) / (filteredEmployees.length || 1);
  const averageHours = filteredEmployees.reduce((sum, row) => sum + numeric(row.total_jam), 0) / (filteredEmployees.length || 1);
  const overloadedEmployees = filteredEmployees
    .filter((row) => numeric(row.jumlah_tugas) >= averageTask && numeric(row.total_jam) >= averageHours)
    .sort((a, b) => numeric(b.total_jam) - numeric(a.total_jam));
  const readinessRows = data.readiness || [];
  const readinessTotal = readinessRows.length;
  const readyEntities = readinessRows.filter((row) => numeric(row.row_count) > 0).length;
  const readinessChart = {
    labels: ["Data tersedia", "Belum tersedia"],
    datasets: [{
      data: [readyEntities, Math.max(readinessTotal - readyEntities, 0)],
      backgroundColor: ["#14b8a6", "rgba(148, 163, 184, 0.22)"],
      borderWidth: 0,
      hoverOffset: 4
    }]
  };
  const actualSafeProjects = Math.max(rankedProjects.length - overBudgetProjects.length - nearBudgetProjects.length, 0);
  const budgetStatusChart = {
    labels: ["Over budget", "Mendekati batas", "Aman"],
    datasets: [{
      data: [overBudgetProjects.length, nearBudgetProjects.length, actualSafeProjects],
      backgroundColor: ["#ef4444", "#f59e0b", "#14b8a6"],
      borderWidth: 0,
      hoverOffset: 4
    }]
  };
  const blockedByPic = [...new Map(filteredBlockedTasks.reduce((entries, row) => {
    const pic = row.assigned_to || "Tanpa PIC";
    entries.set(pic, (entries.get(pic) || 0) + 1);
    return entries;
  }, new Map())).entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8);
  const blockedByPicChart = {
    labels: blockedByPic.map(([pic]) => pic),
    datasets: [{
      label: "Task Blocked",
      data: blockedByPic.map(([, count]) => count),
      backgroundColor: "#ef4444",
      borderRadius: 5,
      borderWidth: 0
    }]
  };
  const sectionInsights = {
    overview: blockedTotal ? `${formatNumber(blockedTotal)} task masih Blocked; fokuskan rapat operasional pada PIC dan project yang menahan progress.` : `Forecast ${data.forecasting.bestModel} menjadi acuan biaya berikutnya sebesar ${formatMoney(nextForecast)}.`,
    forecast: `Forecast ${data.forecasting.bestModel} memiliki error terendah; gunakan ${formatMoney(nextForecast)} sebagai acuan biaya periode berikutnya.`,
    project: overBudgetProjects.length ? `${formatNumber(overBudgetProjects.length)} project sudah melewati budget; mulai dari ${overBudgetProjects[0]?.nama_proyek || "project teratas"}.` : `${formatNumber(nearBudgetProjects.length)} project mendekati batas budget; pantau selisih biaya sebelum terjadi pembengkakan.`,
    resource: overloadedEmployees.length ? `${formatNumber(overloadedEmployees.length)} karyawan berada di kuadran task tinggi dan jam tinggi; validasi kapasitas sebelum menambah penugasan.` : "Tidak ada karyawan yang berada di kuadran overload pada filter saat ini.",
    risk: `${formatNumber(blockedTotal)} task Blocked dengan ${formatNumber(blockedHours)} jam keterlambatan perlu diprioritaskan berdasarkan PIC dan deadline.`,
    pipeline: `${formatNumber(readyEntities)} dari ${formatNumber((data.readiness || []).length)} entitas sumber sudah memiliki data; alur ETL siap dibaca sampai dashboard.`
  };
  const insightText = sectionInsights[activeSection] || sectionInsights.overview;
  const handleFilterChange = (key, value) => setFilters((current) => ({ ...current, [key]: value }));

  return (
    <main className={`app-shell dashboard-shell${sidebarCollapsed ? " sidebar-collapsed" : ""}${mobileMenuOpen ? " mobile-menu-open" : ""}`} data-theme={theme}>
      <aside className="sidebar">
        <button
          className="sidebar-collapse"
          type="button"
          aria-label={sidebarCollapsed ? "Buka sidebar" : "Tutup sidebar"}
          title={sidebarCollapsed ? "Buka sidebar" : "Tutup sidebar"}
          onClick={() => setSidebarCollapsed((current) => !current)}
        >
          <ChevronLeft size={15} />
        </button>
        <button
          className="mobile-sidebar-close"
          type="button"
          aria-label="Tutup menu"
          onClick={() => setMobileMenuOpen(false)}
        >
          <X size={19} />
        </button>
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
                onClick={() => {
                  setActiveSection(item.id);
                  setMobileMenuOpen(false);
                  window.history.replaceState({}, "", `?section=${item.id}`);
                }}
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
          <div className="sidebar-status"><span>Snapshot data</span><strong>{formatNumber(readyEntities)}/{formatNumber(readinessTotal)} entitas siap</strong></div>
        </div>
      </aside>
      {mobileMenuOpen ? <button className="mobile-menu-backdrop" type="button" aria-label="Tutup menu" onClick={() => setMobileMenuOpen(false)} /> : null}

      <section className="content-shell">
        <header className="topbar">
          <div>
            <button className="mobile-menu-toggle" type="button" aria-label={mobileMenuOpen ? "Tutup menu" : "Buka menu"} onClick={() => setMobileMenuOpen((current) => !current)}>
              {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
            <p>ERP Project BI</p>
            <h1>ERP Project BI Dashboard</h1>
            <span>{activeLabel}</span>
            <div className="insight-callout">
              <Target size={16} />
              <span><strong>Insight utama:</strong> {insightText}</span>
            </div>
          </div>
          <div className="topbar-actions">
            <span className="data-status"><span className="status-dot" /> Live dari API</span>
            <button className="icon-button text-button" onClick={loadDashboard} title="Muat ulang data">
              <RefreshCw size={16} />
              Refresh
            </button>
          </div>
        </header>

        <FilterBar data={data} filters={filters} onChange={handleFilterChange} onReset={() => setFilters({ period: "all", project: "all", status: "all", pic: "all" })} />

        {activeSection === "overview" ? (
          <>
            <section className="kpi-grid">
              <KpiCard icon={BriefcaseBusiness} label="Project" value={formatNumber(filteredKpi.total_proyek)} detail={`${formatNumber(filteredKpi.total_timesheet)} timesheet`} tone="blue" />
              <KpiCard icon={Users} label="Karyawan Aktif pada Proyek Berjalan" value={formatNumber(filteredKpi.total_karyawan_aktif)} detail={`${formatNumber(filteredKpi.total_tugas)} task`} tone="teal" />
              <KpiCard icon={Clock3} label="Total Jam Kerja Tercatat" value={formatNumber(filteredKpi.total_jam_kerja)} detail="akumulasi fact table" tone="amber" />
              <KpiCard icon={TrendingUp} label="Total Biaya Aktual" value={formatMoney(filteredKpi.total_biaya_aktual)} detail={`${formatNumber(filteredKpi.pct_budget_terpakai)}% dari budget`} tone="rose" />
            </section>

            <section className="info-grid insight-grid">
              <InfoCard icon={BarChart3} title="Insight Bisnis">
                Sistem membandingkan Moving Average dan Exponential Smoothing, lalu memilih {data.forecasting.bestModel} sebagai model terbaik berdasarkan MAE/MAPE terkecil.
              </InfoCard>
              <InfoCard icon={AlertTriangle} title="Aksi yang Disarankan">
                Mulai dari task Blocked dengan jam keterlambatan dan prioritas tertinggi, lalu cek project dengan selisih biaya aktual terhadap budget paling besar.
              </InfoCard>
            </section>

            <section className="dashboard-grid">
              <Panel title="Biaya aktual berfluktuasi, forecast lebih stabil" eyebrow="Forecasting MA vs ES" description="Garis merah menandai selisih aktual–forecast terbesar. Forecast terbaik dipilih otomatis berdasarkan MAE/MAPE terkecil." action={<span className="forecast-pill">Next {formatMoney(nextForecast)}</span>}>
                <div className="chart-area large">{monthlyChart ? <Line data={monthlyChart} options={chartOptions} /> : null}</div>
              </Panel>
              <Panel title="Status task paling banyak: Blocked" eyebrow="Operasional" description="Bar horizontal memudahkan perbandingan jumlah task. Merah = risiko tinggi, hijau = selesai.">
                <div className="chart-area status-bars">{statusChart ? <Bar data={statusChart} options={buildChartOptions(theme, { indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true, grid: { color: theme === "dark" ? "rgba(148, 163, 184, 0.18)" : "#e2e8f0", }, ticks: { color: theme === "dark" ? "#a8b3c7" : "#64748b" } }, y: { grid: { display: false }, ticks: { color: theme === "dark" ? "#a8b3c7" : "#64748b" } } } })} /> : null}</div>
              </Panel>
            </section>
          </>
        ) : null}

        {activeSection === "forecast" ? (
          <section className="single-grid">
            <Panel title={`Biaya aktual berfluktuasi, ${data.forecasting.bestModel} lebih stabil`} eyebrow="Moving Average vs Exponential Smoothing" description="Fokuskan perhatian pada bulan dengan selisih aktual–forecast terbesar, bukan pada area grafik yang memenuhi layar.">
              <div className="chart-area xl">{monthlyChart ? <Line data={monthlyChart} options={chartOptions} /> : null}</div>
              <div className="forecast-highlight"><Target size={17} /><span>Selisih terbesar terlihat pada <strong>{monthlyChart && monthlyChart.largestGapIndex >= 0 ? filteredMonthly[monthlyChart.largestGapIndex]?.monthLabel : "-"}</strong>. Forecast berikutnya: <strong>{formatMoney(data.forecasting.nextForecast)}</strong>.</span></div>
              <div className="forecast-summary">
                {data.forecasting.comparison.map((row) => (
                  <article className={row.model === data.forecasting.bestModel ? "best-model" : ""} key={row.model}>
                    <span>{row.model}{row.model === data.forecasting.bestModel ? <em> Model terbaik</em> : null}</span>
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
            <section className="mini-stat-grid" aria-label="Ringkasan kontrol budget">
              <MiniStat label="Project over budget" value={formatNumber(overBudgetProjects.length)} detail="perlu eskalasi finansial" tone="rose" />
              <MiniStat label="Mendekati budget" value={formatNumber(nearBudgetProjects.length)} detail="realisasi minimal 85%" tone="amber" />
              <MiniStat label="Selisih tertinggi" value={rankedProjects[0] ? formatMoney(budgetDelta(rankedProjects[0])) : "-"} detail={rankedProjects[0]?.nama_proyek || "Tidak ada data"} tone="blue" />
            </section>
            <Panel title="10 project dengan risiko pembengkakan biaya tertinggi" eyebrow="Financial control" description="Project diurutkan berdasarkan selisih biaya aktual terhadap budget. Merah = over budget, oranye = mendekati batas, teal = masih aman.">
              <div className="chart-area xl">{projectChart ? <Bar data={projectChart} options={buildChartOptions(theme, { indexAxis: "y" })} /> : null}</div>
            </Panel>
            <Panel title="Kondisi budget project" eyebrow="Portfolio health" description="Komposisi project berdasarkan realisasi terhadap budget.">
              <div className="budget-health">
                <div className="chart-area donut"><Doughnut data={budgetStatusChart} options={{ cutout: "68%", plugins: { legend: { position: "bottom" } } }} /></div>
                <div className="budget-health-copy"><strong>{formatNumber(overBudgetProjects.length)}</strong><span>project over budget</span><small>{formatNumber(rankedProjects.length)} project dalam filter</small></div>
              </div>
            </Panel>
            <Panel title="Detail project prioritas" eyebrow="Prioritas finansial">
              <ProjectTable projects={filteredProjects} />
            </Panel>
          </section>
        ) : null}

        {activeSection === "resource" ? (
          <section className="single-grid">
            <section className="mini-stat-grid" aria-label="Ringkasan utilisasi karyawan">
              <MiniStat label="Kuadran overload" value={formatNumber(overloadedEmployees.length)} detail="task tinggi dan jam tinggi" tone="rose" />
              <MiniStat label="Rata-rata task" value={formatNumber(averageTask)} detail="garis vertikal kuadran" tone="blue" />
              <MiniStat label="Rata-rata jam" value={formatNumber(averageHours)} detail="garis horizontal kuadran" tone="amber" />
            </section>
            <Panel title="Task tinggi dan jam kerja tinggi perlu dipantau" eyebrow="Resource productivity" description="Sumbu X = jumlah task, sumbu Y = total jam, ukuran bubble = biaya kontribusi. Garis putus-putus membagi empat kuadran rata-rata.">
              <div className="chart-area xl">
                {employeeBubble ? (
                  <Bubble
                    data={employeeBubble}
                    plugins={[quadrantLinesPlugin]}
                    options={buildChartOptions(theme, {
                      plugins: {
                        legend: { display: false },
                        quadrantLines: { xValue: employeeBubble.averageTask, yValue: employeeBubble.averageHours },
                        tooltip: { callbacks: { label: (context) => `${context.raw.label}: ${formatNumber(context.raw.x)} task, ${formatNumber(context.raw.y)} jam` } }
                      },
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
              <div className="quadrant-legend"><span><i className="quadrant-dot risk" />Task tinggi + jam tinggi: risiko overload</span><span><i className="quadrant-dot available" />Task rendah + jam rendah: kapasitas tersedia</span><span><UserRound size={14} />Label detail muncul saat titik dipilih</span></div>
              <div className="resource-callouts">
                <strong>Prioritas pemantauan</strong>
                {overloadedEmployees.slice(0, 3).map((employee) => <span key={employee.nama_lengkap}>{employee.nama_lengkap}: {formatNumber(employee.jumlah_tugas)} task, {formatNumber(employee.total_jam)} jam</span>)}
                {!overloadedEmployees.length ? <span>Tidak ada karyawan yang melewati rata-rata pada filter ini.</span> : null}
              </div>
            </Panel>
          </section>
        ) : null}

        {activeSection === "risk" ? (
          <section className="table-grid">
            <section className="mini-stat-grid risk-stat-grid" aria-label="Ringkasan risiko operasional">
              <MiniStat label="Task Blocked" value={formatNumber(blockedTotal)} detail="status risiko tinggi" tone="rose" />
              <MiniStat label="Jam keterlambatan" value={formatNumber(blockedHours)} detail="dari task terfilter" tone="amber" />
              <MiniStat label="Task ditampilkan" value={formatNumber(filteredBlockedTasks.length)} detail="urut prioritas risiko" tone="blue" />
            </section>
            <Panel title="Task terhambat yang perlu eskalasi" eyebrow="Blocked risk" description="Diurutkan berdasarkan prioritas risiko dan jam keterlambatan agar PIC dapat menentukan tindakan berikutnya.">
              <BlockedList tasks={filteredBlockedTasks} />
            </Panel>
            <Panel title="Distribusi status task" eyebrow="Operational risk" description="Blocked menjadi sinyal risiko utama untuk ditindaklanjuti.">
              <div className="chart-area status-bars">{statusChart ? <Bar data={statusChart} options={buildChartOptions(theme, { indexAxis: "y", plugins: { legend: { display: false } } })} /> : null}</div>
            </Panel>
            <Panel title="Blocked per PIC" eyebrow="Risk ownership" description="PIC dengan task terhambat terbanyak.">
              <div className="chart-area status-bars">{blockedByPic.length ? <Bar data={blockedByPicChart} options={buildChartOptions(theme, { indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true, ticks: { precision: 0, color: theme === "dark" ? "#a8b3c7" : "#64748b" }, grid: { color: theme === "dark" ? "rgba(148, 163, 184, 0.18)" : "#e2e8f0" } }, y: { grid: { display: false }, ticks: { color: theme === "dark" ? "#a8b3c7" : "#64748b" } } } })} /> : <p className="empty-state">Tidak ada task Blocked pada filter saat ini.</p>}</div>
            </Panel>
          </section>
        ) : null}

        {activeSection === "pipeline" ? (
          <section className="single-grid">
            <section className="pipeline-insight">
              <Database size={18} />
              <div><strong>Status pipeline</strong><span>{formatNumber(readyEntities)} dari {formatNumber(readinessTotal)} entitas memiliki data dan siap dianalisis.</span></div>
              <span className="pipeline-ready"><CheckCircle2 size={15} /> Data siap</span>
            </section>
            <Panel title="Alur data" eyebrow="Pipeline" description="Sumber ERP diproses hingga menjadi insight dashboard.">
              <div className="pipeline-flow">
                {["Sumber ERP", "Extract", "Transform", "Data Mart", "Analytical Views", "API", "Dashboard"].map((step, index) => (
                  <article key={step}>
                    <span>{index + 1}</span>
                    <strong>{step}</strong>
                  </article>
                ))}
              </div>
            </Panel>

            <section className="pipeline-readiness-grid">
              <Panel title="Kesiapan data" eyebrow="Data quality" description="Entitas dengan jumlah baris yang tersedia.">
                <div className="readiness-summary">
                  <div className="chart-area readiness-chart"><Doughnut data={readinessChart} options={{ cutout: "72%", plugins: { legend: { display: false }, tooltip: { callbacks: { label: (context) => `${context.label}: ${formatNumber(context.raw)} entitas` } } } }} /></div>
                  <div><strong>{formatNumber(readyEntities)}/{formatNumber(readinessTotal)}</strong><span>entitas siap digunakan</span><small>{formatNumber(readinessTotal ? (readyEntities / readinessTotal) * 100 : 0)}% coverage</small></div>
                </div>
              </Panel>
              <section className="readiness-strip" aria-label="Kesiapan entitas data">
              {readinessRows.map((row) => (
                <article key={row.entity_name}>
                  <div><strong>{row.entity_name}</strong><span>{formatNumber(row.row_count)} baris</span></div>
                  <span className="readiness-badge"><CheckCircle2 size={13} /> Tersedia</span>
                </article>
              ))}
              </section>
            </section>
          </section>
        ) : null}
      </section>
    </main>
  );
}

function ProjectTable({ projects }) {
  const orderedProjects = projects.slice().sort((a, b) => budgetDelta(b) - budgetDelta(a)).slice(0, 10);
  return (
    <div className="data-table">
      <table>
        <thead>
          <tr>
            <th>Project</th>
            <th>Client</th>
            <th>Biaya aktual</th>
            <th>Budget</th>
            <th>Selisih biaya</th>
            <th>Realisasi</th>
          </tr>
        </thead>
        <tbody>
          {orderedProjects.map((row) => (
            <tr key={row.project_id}>
              <td>{row.nama_proyek}</td>
              <td>{row.client_nama}</td>
              <td>{formatMoney(row.total_biaya)}</td>
              <td>{formatMoney(row.budget)}</td>
              <td className={budgetDelta(row) > 0 ? "text-destructive" : ""}>{budgetDelta(row) > 0 ? "+" : ""}{formatMoney(budgetDelta(row))}</td>
              <td><span className={`status-chip ${budgetTone(row)}`}>{formatNumber(row.pct_budget_terpakai)}%</span></td>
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
          <span>{task.nama_proyek} · {task.assigned_to} · deadline {formatDate(task.tanggal)}</span>
        </div>
        <div className="blocked-meta"><span className="priority-chip">Prioritas {task.priority || "-"}</span><p>{formatNumber(task.jam_terhambat)} jam terlambat</p></div>
      </article>
    ))}
    {!tasks.length ? <p className="empty-state">Tidak ada task yang cocok dengan filter saat ini.</p> : null}
    </div>
  );
}
