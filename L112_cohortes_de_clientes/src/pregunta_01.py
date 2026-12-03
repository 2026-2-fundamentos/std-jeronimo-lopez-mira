import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

from pathlib import Path
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

matplotlib.use("Agg")


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

- `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
- `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
- `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
- `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
- `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """
    base_dir = Path(__file__).resolve().parent.parent
    data_path = base_dir / "data" / "sales.csv.gz"
    if not data_path.exists():
        data_path = Path("data/sales.csv.gz")

    df = pd.read_csv(data_path, compression="gzip", sep=None, engine="python")
    df = df.dropna(subset=["CustomerID", "OrderDate"]).copy()
    df["order_date"] = pd.to_datetime(df["OrderDate"])
    df["order_period"] = df["order_date"].dt.to_period("M")

    first_period = df.groupby("CustomerID")["order_period"].transform("min")
    df["cohort_period"] = first_period
    df["cohort_month"] = df["cohort_period"].dt.strftime("%Y-%m")
    df["period_index"] = (
        (df["order_period"].dt.year - df["cohort_period"].dt.year) * 12
        + (df["order_period"].dt.month - df["cohort_period"].dt.month)
    ).astype(int)

    active = (
        df.groupby(["cohort_month", "period_index"], as_index=False)["CustomerID"]
        .nunique()
        .rename(columns={"CustomerID": "active_customers"})
    )

    cohort_sizes = (
        active[active["period_index"] == 0][["cohort_month", "active_customers"]]
        .rename(columns={"active_customers": "cohort_size"})
    )

    retention = active.merge(cohort_sizes, on="cohort_month", how="left")
    retention["retention_rate"] = (
        retention["active_customers"] / retention["cohort_size"]
    )

    retention = retention.sort_values(["cohort_month", "period_index"]).reset_index(
        drop=True
    )[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate",
        ]
    ]

    out_dir = base_dir / "submission"
    if not (base_dir / "data").exists():
        out_dir = Path("submission")
    out_dir.mkdir(parents=True, exist_ok=True)

    retention.to_csv(out_dir / "cohort_retention.csv", index=False)

    matrix = retention.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    ).sort_index()

    fig, ax = plt.subplots(figsize=(10, 6))
    data_pct = matrix.to_numpy(dtype=float) * 100.0
    masked = np.ma.masked_invalid(data_pct)

    cmap = plt.cm.Blues.copy()
    cmap.set_bad(color="white")

    im = ax.imshow(masked, aspect="auto", cmap=cmap, vmin=0, vmax=100)

    ax.set_xticks(np.arange(len(matrix.columns)))
    ax.set_xticklabels([str(c) for c in matrix.columns])
    ax.set_yticks(np.arange(len(matrix.index)))
    ax.set_yticklabels([str(r) for r in matrix.index])

    ax.set_xlabel("Period Index")
    ax.set_ylabel("Cohort Month")
    ax.set_title("Cohort Retention Rate (%)")

    for i in range(data_pct.shape[0]):
        for j in range(data_pct.shape[1]):
            val = data_pct[i, j]
            if not np.isnan(val):
                text_color = "white" if val > 55 else "black"
                ax.text(
                    j,
                    i,
                    f"{val:.1f}%",
                    ha="center",
                    va="center",
                    color=text_color,
                    fontsize=8,
                )

    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Retention Rate (%)")

    fig.tight_layout()
    fig.savefig(out_dir / "cohort_retention_heatmap.png", dpi=150)
    plt.close(fig)

    return retention