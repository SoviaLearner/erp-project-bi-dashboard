const http = require("http");
const { URL } = require("url");
const pg = require("pg");

const { Pool } = pg;

const PORT = Number(process.env.PORT || process.env.API_PORT || 4000);
const databaseUrl = process.env.DATABASE_URL || process.env.POSTGRES_URL;

const pool = new Pool(
  databaseUrl
    ? {
        connectionString: databaseUrl,
        ssl: { rejectUnauthorized: false },
        max: 6,
        idleTimeoutMillis: 30000
      }
    : {
        host: process.env.PGHOST || "localhost",
        port: Number(process.env.PGPORT || 5432),
        database: process.env.PGDATABASE || "erp_project_oltp_new",
        user: process.env.PGUSER || "postgres",
        password: process.env.PGPASSWORD || "admin",
        max: 6,
        idleTimeoutMillis: 30000
      }
);

async function query(text, params) {
  const result = await pool.query(text, params);
  return result.rows;
}

function toNumber(value) {
  if (value === null || value === undefined) return 0;
  return Number(value);
}

function movingAverage(values, windowSize = 3) {
  return values.map((_, index) => {
    if (index === 0) return null;
    const start = Math.max(0, index - windowSize);
    const previousValues = values.slice(start, index);
    const total = previousValues.reduce((sum, value) => sum + value, 0);
    return total / previousValues.length;
  });
}

function exponentialSmoothing(values, alpha = 0.3) {
  if (!values.length) return [];

  const forecast = Array(values.length).fill(null);
  let level = values[0];

  for (let index = 1; index < values.length; index += 1) {
    forecast[index] = level;
    level = alpha * values[index] + (1 - alpha) * level;
  }

  return forecast;
}

function meanAbsoluteError(actual, forecast) {
  const pairs = actual
    .map((value, index) => [value, forecast[index]])
    .filter(([, predicted]) => predicted !== null && predicted !== undefined);

  if (!pairs.length) return 0;

  const totalError = pairs.reduce(
    (sum, [value, predicted]) => sum + Math.abs(value - predicted),
    0
  );

  return totalError / pairs.length;
}

function meanAbsolutePercentageError(actual, forecast) {
  const pairs = actual
    .map((value, index) => [value, forecast[index]])
    .filter(([value, predicted]) => value !== 0 && predicted !== null && predicted !== undefined);

  if (!pairs.length) return 0;

  const totalError = pairs.reduce(
    (sum, [value, predicted]) => sum + Math.abs((value - predicted) / value),
    0
  );

  return (totalError / pairs.length) * 100;
}

function nextMovingAverage(values, windowSize = 3) {
  if (!values.length) return 0;
  const previousValues = values.slice(Math.max(0, values.length - windowSize));
  return previousValues.reduce((sum, value) => sum + value, 0) / previousValues.length;
}

function nextExponentialSmoothing(values, alpha = 0.3) {
  if (!values.length) return 0;
  let level = values[0];
  for (let index = 1; index < values.length; index += 1) {
    level = alpha * values[index] + (1 - alpha) * level;
  }
  return level;
}

function buildForecasting(values, maWindow = 3, esAlpha = 0.3) {
  const forecastMa = movingAverage(values, maWindow);
  const forecastEs = exponentialSmoothing(values, esAlpha);

  const comparison = [
    {
      model: "Moving Average",
      mae: meanAbsoluteError(values, forecastMa),
      mape: meanAbsolutePercentageError(values, forecastMa)
    },
    {
      model: "Exponential Smoothing",
      mae: meanAbsoluteError(values, forecastEs),
      mape: meanAbsolutePercentageError(values, forecastEs)
    }
  ].sort((a, b) => a.mae - b.mae || a.mape - b.mape);

  const bestModel = comparison[0].model;
  const bestForecast = bestModel === "Moving Average" ? forecastMa : forecastEs;
  const nextForecast =
    bestModel === "Moving Average"
      ? nextMovingAverage(values, maWindow)
      : nextExponentialSmoothing(values, esAlpha);

  return {
    maWindow,
    esAlpha,
    comparison,
    bestModel,
    nextForecast: Math.max(0, Math.round(nextForecast)),
    forecastMa: forecastMa.map((value) => (value === null ? null : Math.round(value))),
    forecastEs: forecastEs.map((value) => (value === null ? null : Math.round(value))),
    bestForecast: bestForecast.map((value) => (value === null ? null : Math.round(value)))
  };
}

function sendJson(response, statusCode, payload) {
  response.writeHead(statusCode, {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Content-Type": "application/json; charset=utf-8"
  });
  response.end(JSON.stringify(payload));
}

async function getDashboardPayload() {
  const [
    kpiRows,
    monthlyRows,
    projectRows,
    statusRows,
    employeeRows,
    readinessRows,
    blockedRows
  ] = await Promise.all([
    query("select * from datamart.vw_dashboard_kpi"),
    query("select * from datamart.vw_dashboard_monthly_trend order by periode_bulan"),
    query("select * from datamart.vw_dashboard_project_overview order by (total_biaya - budget) desc nulls last limit 12"),
    query("select status_tugas, kategori_status, sum(jumlah_tugas) jumlah_tugas, sum(total_jam) total_jam, sum(total_biaya) total_biaya from datamart.vw_dashboard_task_status group by status_tugas, kategori_status order by jumlah_tugas desc"),
    query("select * from datamart.vw_dashboard_employee_utilization order by total_jam desc limit 12"),
    query("select * from datamart.vw_erd_oltp_readiness order by entity_name"),
    query("select * from datamart.vw_tugas_terhambat_blocked order by risk_priority limit 8")
  ]);

  const monthly = monthlyRows.map((row, index) => ({
    ...row,
    monthLabel: new Date(row.periode_bulan).toLocaleDateString("id-ID", {
      month: "short",
      year: "2-digit"
    }),
    total_biaya: toNumber(row.total_biaya),
    total_jam: toNumber(row.total_jam),
    jumlah_log: toNumber(row.jumlah_log),
    x: index + 1
  }));

  const forecasting = buildForecasting(
    monthly.map((row) => row.total_biaya),
    3,
    0.3
  );

  const monthlyWithForecast = monthly.map((row, index) => ({
    ...row,
    forecast_ma: forecasting.forecastMa[index],
    forecast_es: forecasting.forecastEs[index],
    best_forecast: forecasting.bestForecast[index]
  }));

  return {
    kpi: kpiRows[0],
    monthly: monthlyWithForecast,
    forecasting,
    projects: projectRows,
    statuses: statusRows,
    employees: employeeRows,
    readiness: readinessRows,
    blockedTasks: blockedRows
  };
}

const server = http.createServer(async (request, response) => {
  const url = new URL(request.url, `http://${request.headers.host}`);

  if (request.method === "OPTIONS") {
    sendJson(response, 204, {});
    return;
  }

  if (request.method === "GET" && url.pathname === "/health") {
    sendJson(response, 200, { status: "ok", service: "dashboard-api" });
    return;
  }

  if (request.method === "GET" && url.pathname === "/api/dashboard") {
    try {
      sendJson(response, 200, await getDashboardPayload());
    } catch (error) {
      sendJson(response, 500, {
        error: "Dashboard data gagal dimuat",
        detail: error.message
      });
    }
    return;
  }

  sendJson(response, 404, { error: "Route tidak ditemukan" });
});

server.listen(PORT, "0.0.0.0", () => {
  console.log(`Dashboard API running on port ${PORT}`);
});
