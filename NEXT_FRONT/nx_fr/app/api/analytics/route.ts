import { NextRequest, NextResponse } from "next/server";
import postgres from "postgres";

// 1. Conexión segura a Neon DB usando tu Connection String
// (En producción, guardá esto en tu archivo .env.local como NEON_DATABASE_URL)
const sql = postgres(process.env.DATABASE || "", {
  ssl: {
    rejectUnauthorized: false, // Neon DB requiere SSL, pero no verifica el certificado
  },
});

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);

    // 2. CAPTURA DE FILTROS: Leemos lo que el usuario toca en los botones del Frontend
    const quarter = searchParams.get("quarter"); // Ejemplo: "1", "2", "3", "4"
    const year = searchParams.get("year") || "2018"; // Ejemplo: "2017", "2018"

    // 3. QUERY DINÁMICA OPTIMIZADA SOBRE TU STAR SCHEMA
    // Usamos las supertablas que creó tu dbt run para filtrar al instante
    const data = await sql`
      SELECT 
          t.day_name AS dia_semana,
          SUM(f.gross_invoice) AS total_facturado,
          COUNT(f.fact_order_key) AS cantidad_ordenes
      FROM analitica.fact_orders f
      INNER JOIN analitica.dim_master_time t ON f.time_key = t.time_key
      WHERE t.calendar_year = ${year}
        ${quarter ? sql`AND t.financial_quarter = ${quarter}` : sql``}
      GROUP BY t.day_name, t.day_of_week_index
      ORDER BY t.day_of_week_index ASC;
    `;

    // 4. RESPUESTA LIMPIA EN JSON PARA RECHARTS
    return NextResponse.json(data);
  } catch (error) {
    console.error("❌ Error en la API Analítica:", error);
    return NextResponse.json(
      { error: "Internal Server Error" },
      { status: 500 },
    );
  }
}
