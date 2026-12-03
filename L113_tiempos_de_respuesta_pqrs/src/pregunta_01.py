import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

from pathlib import Path
import numpy as np
import pandas as pd


def _resolve_data_dir() -> Path:
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        candidate = parent / "data"
        if (candidate / "historical_requests_web.csv.gz").exists():
            return candidate
    return Path("data")


def _resolve_submission_dir() -> Path:
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if (parent / "data").exists():
            return parent / "submission"
    return Path("submission")


def _count_business_days_vectorized(
    in_dates: pd.Series, out_dates: pd.Series
) -> np.ndarray:
    """
    Cuenta días hábiles (lunes a viernes) estrictamente posteriores a in_date
    hasta out_date incluida. Si out_date es NaT, retorna NaN.
    """
    valid = in_dates.notna() & out_dates.notna()
    result = np.full(len(in_dates), np.nan, dtype=float)
    if not valid.any():
        return result

    s_start = (in_dates[valid] + pd.Timedelta(days=1)).to_numpy(dtype="datetime64[D]")
    s_end = (out_dates[valid] + pd.Timedelta(days=1)).to_numpy(dtype="datetime64[D]")

    diff = (s_end - s_start).astype(int)
    pos = diff > 0
    if not np.any(pos):
        res_valid = np.zeros(valid.sum(), dtype=float)
        result[valid] = res_valid
        return result

    start_pos = s_start[pos]
    end_pos = s_end[pos]
    diff_pos = diff[pos]

    weeks, rem = np.divmod(diff_pos, 7)
    # 2016-01-01 fue viernes -> en datetime64[D], días desde 1970-01-01:
    # 1970-01-01 fue jueves (dayofweek=3). (days_since_epoch + 3) % 7: 0=Mon..6=Sun
    start_dow = ((start_pos.astype("int64") + 3) % 7)

    extra = np.zeros_like(rem)
    for k in range(rem.max() if rem.size > 0 else 0):
        mask = rem > k
        dow = (start_dow[mask] + k) % 7
        extra[mask] += (dow < 5).astype(int)

    biz_pos = (weeks * 5 + extra).astype(float)
    res_valid = np.zeros(valid.sum(), dtype=float)
    res_valid[pos] = biz_pos
    result[valid] = res_valid
    return result


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    data_dir = _resolve_data_dir()
    sub_dir = _resolve_submission_dir()
    sub_dir.mkdir(parents=True, exist_ok=True)

    channels = {
        "letter": data_dir / "historical_requests_letter.csv.gz",
        "web": data_dir / "historical_requests_web.csv.gz",
    }

    frames: list[pd.DataFrame] = []
    for ch_name, path in channels.items():
        df_ch = pd.read_csv(path, compression="gzip", sep=None, engine="python")
        df_ch = df_ch.drop_duplicates().copy()
        df_ch["channel"] = ch_name
        frames.append(df_ch)

    df = pd.concat(frames, ignore_index=True)

    df["in_dt"] = pd.to_datetime(df["in_date"], errors="coerce")
    df["out_dt"] = pd.to_datetime(df["out_date"], errors="coerce")
    df["year"] = df["in_dt"].dt.year.astype(int)

    df["is_answered"] = df["out_dt"].notna()
    df["is_pending"] = ~df["is_answered"]

    df["calendar_days"] = np.where(
        df["is_answered"],
        (df["out_dt"] - df["in_dt"]).dt.days.astype(float),
        np.nan,
    )
    df["business_days"] = _count_business_days_vectorized(df["in_dt"], df["out_dt"])
    df["on_time"] = df["is_answered"] & (df["business_days"] <= 15)

    # 1. channel_summary (orden alfabético por channel)
    channel_rows = []
    for ch in sorted(df["channel"].unique()):
        sub = df[df["channel"] == ch]
        answered_biz = sub.loc[sub["is_answered"], "business_days"]
        channel_rows.append(
            {
                "channel": ch,
                "requests": int(len(sub)),
                "answered": int(sub["is_answered"].sum()),
                "pending": int(sub["is_pending"].sum()),
                "median_business_days": float(answered_biz.median())
                if len(answered_biz) > 0
                else np.nan,
                "on_time_rate": float(sub["on_time"].mean()) if len(sub) > 0 else 0.0,
            }
        )

    channel_summary = pd.DataFrame(channel_rows)[
        [
            "channel",
            "requests",
            "answered",
            "pending",
            "median_business_days",
            "on_time_rate",
        ]
    ]

    # 2. yearly_summary (ordenada por year y luego por channel)
    yearly_rows = []
    for (yr, ch), sub in df.groupby(["year", "channel"], sort=True):
        yearly_rows.append(
            {
                "year": int(yr),
                "channel": ch,
                "requests": int(len(sub)),
                "pending": int(sub["is_pending"].sum()),
                "on_time_rate": float(sub["on_time"].mean()) if len(sub) > 0 else 0.0,
            }
        )

    yearly_summary = pd.DataFrame(yearly_rows).sort_values(
        ["year", "channel"], ascending=[True, True]
    ).reset_index(drop=True)[
        ["year", "channel", "requests", "pending", "on_time_rate"]
    ]

    # 3. entry_day_summary (lunes a domingo, ambos canales juntos)
    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    day_rows = []
    for d_name in day_order:
        sub = df[df["day_name"] == d_name]
        ans = sub[sub["is_answered"]]
        day_rows.append(
            {
                "day_name": d_name,
                "requests": int(len(sub)),
                "median_calendar_days": float(ans["calendar_days"].median())
                if len(ans) > 0
                else np.nan,
                "median_business_days": float(ans["business_days"].median())
                if len(ans) > 0
                else np.nan,
            }
        )

    entry_day_summary = pd.DataFrame(day_rows)[
        [
            "day_name",
            "requests",
            "median_calendar_days",
            "median_business_days",
        ]
    ]

    channel_summary.to_csv(sub_dir / "channel_summary.csv", index=False)
    yearly_summary.to_csv(sub_dir / "yearly_summary.csv", index=False)
    entry_day_summary.to_csv(sub_dir / "entry_day_summary.csv", index=False)

    return channel_summary, yearly_summary, entry_day_summary
