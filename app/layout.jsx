import "@fontsource/inter/400.css";
import "@fontsource/inter/500.css";
import "@fontsource/inter/600.css";
import "@fontsource/inter/700.css";
import "./styles.css";

export const metadata = {
  title: "ERP Project Data Mart Dashboard",
  description: "Business Intelligence dashboard for PostgreSQL ETL project data mart"
};

export default function RootLayout({ children }) {
  return (
    <html lang="id">
      <body>{children}</body>
    </html>
  );
}
