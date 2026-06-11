"use client";
import { useState, useEffect } from "react";
import {
  BarChart,
  Bar,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

// 1. Tipamos la estructura de datos real que viene de dbt/Neon
interface AnalyticsData {
  dia_semana: string;
  total_facturado: number;
  cantidad_ordenes: number;
}

const SimpleBarChart = () => {
  // 2. Estados para el control de los filtros dinámicos
  const [year, setYear] = useState<string>("2018");
  const [quarter, setQuarter] = useState<string>(""); // Vacío significa "Todo el año"
  const [chartData, setChartData] = useState<AnalyticsData[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  // 3. Efecto para revalidar y pedirle la data fresca a la "heladera" cuando cambian los filtros
  useEffect(() => {
    const fetchAnalytics = async () => {
      setLoading(true);
      try {
        // Armamos la URL inyectando los searchParams que lee nuestro endpoint de Next.js
        const url = `/api/analytics?year=${year}${quarter ? `&quarter=${quarter}` : ""}`;
        const response = await fetch(url);
        const data = await response.json();

        // Formateamos los nombres de los días que devuelve Postgres quitando espacios locos
        const formattedData = data.map((item: any) => ({
          ...item,
          dia_semana: item.dia_semana.trim(),
          // Pasamos a números reales por si vinieron como string de la base
          total_facturado: parseFloat(item.total_facturado),
          cantidad_ordenes: parseInt(item.cantidad_ordenes),
        }));

        setYear(year);
        setQuarter(quarter);
        setChartData(formattedData);
      } catch (error) {
        console.error("❌ Error al cargar métricas en el Frontend:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchAnalytics();
  }, [year, quarter]); // Se vuelve a disparar solo si el usuario toca un botón

  return (
    <div
      style={{
        width: "100%",
        maxWidth: "700px",
        margin: "0 auto",
        fontFamily: "sans-serif",
      }}
    >
      {/* 📊 PANEL DE CONTROL: CONTROLADORES DE FILTROS INTERACTIVOS */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          gap: "10px",
          marginBottom: "20px",
        }}
      >
        {/* Selector de Año */}
        <div style={{ display: "flex", gap: "10px", alignItems: "center" }}>
          <span style={{ fontSize: "14px", fontWeight: "bold" }}>Año:</span>
          {["2016", "2017", "2018"].map((y) => (
            <button
              key={y}
              onClick={() => setYear(y)}
              style={{
                padding: "6px 12px",
                borderRadius: "6px",
                border: "1px solid #ccc",
                cursor: "pointer",
                backgroundColor: year === y ? "#4F46E5" : "#fff",
                color: year === y ? "#fff" : "#333",
                fontWeight: year === y ? "bold" : "normal",
                transition: "all 0.2s",
              }}
            >
              {y}
            </button>
          ))}
        </div>

        {/* Selector de Trimestre Fiscal (Quarter) */}
        <div style={{ display: "flex", gap: "10px", alignItems: "center" }}>
          <span style={{ fontSize: "14px", fontWeight: "bold" }}>
            Trimestre:
          </span>
          <button
            onClick={() => setQuarter("")}
            style={{
              padding: "6px 12px",
              borderRadius: "6px",
              border: "1px solid #ccc",
              cursor: "pointer",
              backgroundColor: quarter === "" ? "#10B981" : "#fff",
              color: quarter === "" ? "#fff" : "#333",
              fontWeight: quarter === "" ? "bold" : "normal",
            }}
          >
            Todo el Año
          </button>
          {["1", "2", "3", "4"].map((q) => (
            <button
              key={q}
              onClick={() => setQuarter(q)}
              style={{
                padding: "6px 12px",
                borderRadius: "6px",
                border: "1px solid #ccc",
                cursor: "pointer",
                backgroundColor: quarter === q ? "#10B981" : "#fff",
                color: quarter === q ? "#fff" : "#333",
                fontWeight: quarter === q ? "bold" : "normal",
              }}
            >
              Q{q}
            </button>
          ))}
        </div>
      </div>

      {/* RENDERIZADO DEL GRÁFICO O SKELETON DE CARGA */}
      {loading ? (
        <div
          style={{
            height: "350px",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "#666",
          }}
        >
          ⏳ Abriendo la heladera (Cargando datos optimizados)...
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={350}>
          <BarChart
            data={chartData}
            margin={{ top: 10, right: 20, left: 10, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis dataKey="dia_semana" tick={{ fill: "#666", fontSize: 12 }} />

            {/* EJE Y 1 (Izquierdo): Para el dinero (Barra) */}
            <YAxis
              yAxisId="left"
              orientation="left"
              stroke="#4F46E5"
              tick={{ fill: "#666", fontSize: 11 }}
            />

            {/* EJE Y 2 (Derecho): Para las unidades (Línea) */}
            <YAxis
              yAxisId="right"
              orientation="right"
              stroke="#10B981"
              tick={{ fill: "#666", fontSize: 11 }}
            />

            <Tooltip
              formatter={(value: any, name: any) => {
                const nameStr = String(name);
                return [
                  nameStr === "total_facturado"
                    ? `$${Number(value).toLocaleString()}`
                    : value,
                  nameStr === "total_facturado"
                    ? "Facturación Bruta"
                    : "Cantidad Órdenes",
                ];
              }}
            />
            <Legend />

            {/* COMPONENTE 1: Barra sólida para el Dinero (Eje Izquierdo) */}
            <Bar
              yAxisId="left"
              name="total_facturado"
              dataKey="total_facturado"
              fill="#4F46E5"
              radius={[6, 6, 0, 0]}
            />

            {/* COMPONENTE 2: 🆕 Línea flotante para las Órdenes (Eje Derecho) */}
            <Line
              yAxisId="right"
              type="monotone"
              name="cantidad_ordenes"
              dataKey="cantidad_ordenes"
              stroke="#10B981"
              strokeWidth={3}
              dot={{ r: 4, fill: "#10B981" }}
              activeDot={{ r: 6 }}
            />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
};

export default SimpleBarChart;
