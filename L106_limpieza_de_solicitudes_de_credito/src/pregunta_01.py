def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """
    
from pathlib import Path
import pandas as pd


COLUMNS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]

TEXT_COLUMNS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "línea_credito",
]


def _resolve_base_dir() -> Path:
    here = Path(__file__).resolve().parent
    if (here / "data").exists():
        return here
    return here.parent


def _clean_text(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
        .str.lower()
        .str.replace(r"[-_]", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def _clean_dates(series: pd.Series) -> pd.Series:
    raw = series.astype(str).str.strip()
    dmy = pd.to_datetime(raw, format="%d/%m/%Y", errors="coerce")
    ymd = pd.to_datetime(raw, format="%Y/%m/%d", errors="coerce")
    return dmy.fillna(ymd).dt.strftime("%Y-%m-%d")


def pregunta_01():
    base_dir = _resolve_base_dir()
    input_path = base_dir / "data" / "solicitudes_de_credito.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "solicitudes_de_credito.csv"

    df = pd.read_csv(input_path, sep=";", encoding="utf-8")

    # Conservar únicamente las 9 columnas requeridas en el orden exacto
    df = df[COLUMNS].copy()

    # Eliminar registros incompletos excepto los nulos de comuna_ciudadano
    required_non_null = [col for col in COLUMNS if col != "comuna_ciudadano"]
    df = df.dropna(subset=required_non_null)

    # Normalizar columnas de texto
    for col in TEXT_COLUMNS:
        df[col] = _clean_text(df[col])

    # Convertir estrato y monto_del_credito a enteros
    df["estrato"] = pd.to_numeric(df["estrato"], errors="coerce")
    df["monto_del_credito"] = (
        df["monto_del_credito"]
        .astype(str)
        .str.replace(r"[$,\s]", "", regex=True)
    )
    df["monto_del_credito"] = pd.to_numeric(df["monto_del_credito"], errors="coerce")

    # Estandarizar fechas a AAAA-MM-DD
    df["fecha_de_beneficio"] = _clean_dates(df["fecha_de_beneficio"])

    # Eliminar filas que hayan quedado inválidas tras la conversión
    df = df.dropna(subset=required_non_null)

    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].astype(float).astype(int)

    # Eliminar duplicados después de toda la normalización
    df = df.drop_duplicates()

    df.to_csv(output_path, sep=";", index=False, encoding="utf-8")


if __name__ == "__main__":
    pregunta_01()

