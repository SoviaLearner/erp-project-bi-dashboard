const fs = require("fs");
const path = require("path");

const apiUrl = process.env.DASHBOARD_API_URL || "http://localhost:4000";
const outputPath = path.join(process.cwd(), "public", "dashboard.json");

async function main() {
  const response = await fetch(`${apiUrl}/api/dashboard`);
  if (!response.ok) {
    throw new Error(`Dashboard API returned ${response.status}`);
  }

  const payload = await response.json();
  fs.mkdirSync(path.dirname(outputPath), { recursive: true });
  fs.writeFileSync(outputPath, `${JSON.stringify(payload, null, 2)}\n`, "utf8");
  console.log(`Dashboard snapshot saved to ${outputPath}`);
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
