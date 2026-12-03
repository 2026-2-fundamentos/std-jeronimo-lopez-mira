import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

from pathlib import Path
import numpy as np
import pandas as pd


def _to_float(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return series.astype(float)
    cleaned = (
        series.astype(str)
        .str.strip()
        .str.replace("\u00a0", "", regex=False)
        .str.replace(" ", "", regex=False)
    )
    has_comma = cleaned.str.contains(",", regex=False)
    normalized = np.where(
        has_comma,
        cleaned.str.replace(".", "", regex=False).str.replace(",", ".", regex=False),
        cleaned,
    )
    return pd.Series(
        pd.to_numeric(normalized, errors="coerce"),
        index=series.index,
        dtype=float,
    )


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

- Margen (`profit_margin`): utilidad sobre ventas.
- Línea con pérdida: una línea cuya utilidad es negativa.
- `loss_line_rate`: la proporción de líneas con pérdida.
- `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
- Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """
    data_path = (
        Path(__file__).resolve().parent.parent / "data" / "superstore_orders.csv.gz"
    )
    if not data_path.exists():
        data_path = Path("data/superstore_orders.csv.gz")

    df = pd.read_csv(
        data_path,
        compression="gzip",
        sep=None,
        engine="python",
    )

    sales = _to_float(df["Sales"])
    profit = _to_float(df["Profit"])
    discount = _to_float(df["Discount"])
    is_loss = profit < 0
    loss_amount = np.where(is_loss, -profit, 0.0)

    def _discount_band(val: float) -> str:
        if val <= 0:
            return "0%"
        if val <= 0.05:
            return "1%-5%"
        if val <= 0.10:
            return "6%-10%"
        return "más de 10%"

    discount_band = discount.apply(_discount_band)

    work = pd.DataFrame(
        {
            "Order ID": df["Order ID"],
            "Customer Segment": df["Customer Segment"],
            "Product Category": df["Product Category"],
            "sales": sales,
            "profit": profit,
            "is_loss": is_loss.astype(int),
            "loss_amount": loss_amount,
            "discount_band": discount_band,
        }
    )

    # 1. profitability_summary
    total_lines = int(len(work))
    total_orders = int(work["Order ID"].nunique())
    total_sales = float(work["sales"].sum())
    total_profit = float(work["profit"].sum())
    total_loss_lines = int(work["is_loss"].sum())
    total_lost_profit = float(work["loss_amount"].sum())

    profitability_summary = pd.DataFrame(
        [
            {
                "lines": total_lines,
                "orders": total_orders,
                "sales": total_sales,
                "profit": total_profit,
                "profit_margin": total_profit / total_sales if total_sales else 0.0,
                "loss_lines": total_loss_lines,
                "loss_line_rate": total_loss_lines / total_lines if total_lines else 0.0,
                "lost_profit": total_lost_profit,
            }
        ]
    )[
        [
            "lines",
            "orders",
            "sales",
            "profit",
            "profit_margin",
            "loss_lines",
            "loss_line_rate",
            "lost_profit",
        ]
    ]

    # 2. discount_summary
    band_order = ["0%", "1%-5%", "6%-10%", "más de 10%"]
    disc_grouped = work.groupby("discount_band", as_index=False).agg(
        lines=("sales", "count"),
        sales=("sales", "sum"),
        profit=("profit", "sum"),
        loss_lines=("is_loss", "sum"),
        lost_profit=("loss_amount", "sum"),
    )
    disc_grouped["profit_margin"] = disc_grouped["profit"] / disc_grouped["sales"]
    disc_grouped["loss_line_rate"] = disc_grouped["loss_lines"] / disc_grouped["lines"]
    disc_grouped["discount_band"] = pd.Categorical(
        disc_grouped["discount_band"], categories=band_order, ordered=True
    )
    discount_summary = disc_grouped.sort_values("discount_band").reset_index(drop=True)
    discount_summary["discount_band"] = discount_summary["discount_band"].astype(str)
    discount_summary = discount_summary[
        [
            "discount_band",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "loss_line_rate",
            "lost_profit",
        ]
    ]

    # 3. priority_segments
    seg_grouped = work.groupby(
        ["Customer Segment", "Product Category"], as_index=False
    ).agg(
        lines=("sales", "count"),
        sales=("sales", "sum"),
        profit=("profit", "sum"),
        lost_profit=("loss_amount", "sum"),
    )
    seg_filtered = seg_grouped[seg_grouped["lines"] >= 100].copy()
    seg_filtered["profit_margin"] = seg_filtered["profit"] / seg_filtered["sales"]
    priority_segments = (
        seg_filtered.sort_values("lost_profit", ascending=False)
        .head(5)
        .reset_index(drop=True)[
            [
                "Customer Segment",
                "Product Category",
                "lines",
                "sales",
                "profit",
                "profit_margin",
                "lost_profit",
            ]
        ]
    )

    out_dir = Path(__file__).resolve().parent.parent / "submission"
    out_dir.mkdir(parents=True, exist_ok=True)
    profitability_summary.to_csv(out_dir / "profitability_summary.csv", index=False)
    discount_summary.to_csv(out_dir / "discount_summary.csv", index=False)
    priority_segments.to_csv(out_dir / "priority_segments.csv", index=False)

    return profitability_summary, discount_summary, priority_segments
