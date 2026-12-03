def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

import json
import math
import re
from pathlib import Path
import pandas as pd


REQUIRED_COLUMNS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _normalize_column(name: str) -> str:
    cleaned = name.replace("\ufeff", "").strip().lower()
    return re.sub(r"\s+", "_", cleaned)


def _is_missing(value: str) -> bool:
    stripped = value.strip()
    return stripped == "" or stripped.upper() == "N/A"


def _is_invalid_unit(value: str) -> bool:
    if _is_missing(value):
        return False
    try:
        num = float(value.strip())
    except ValueError:
        return False
    if math.isnan(num) or math.isinf(num):
        return False
    return not (num > 0 and num.is_integer())


def _resolve_base_dir() -> Path:
    here = Path(__file__).resolve().parent
    if (here / "data").exists():
        return here
    return here.parent


def main() -> dict:
    base_dir = _resolve_base_dir()
    input_path = base_dir / "data" / "ventas.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "data_quality_report.json"

    df = pd.read_csv(
        input_path,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8",
    )
    df.columns = [_normalize_column(col) for col in df.columns]

    present_columns = set(df.columns)
    required_set = set(REQUIRED_COLUMNS)

    missing_required_columns = sorted(required_set - present_columns)
    unexpected_columns = sorted(present_columns - required_set)

    duplicate_row_count = int(df.duplicated(keep="first").sum())

    if "supplier_id" in df.columns:
        duplicate_supplier_id_row_count = int(
            df.duplicated(subset=["supplier_id"], keep=False).sum()
        )
    else:
        duplicate_supplier_id_row_count = 0

    missing_value_count_by_column = {
        col: int(sum(_is_missing(val) for val in df[col]))
        for col in df.columns
    }

    if "contact_email" in df.columns:
        invalid_email_count = int(
            sum(not bool(EMAIL_PATTERN.fullmatch(val)) for val in df["contact_email"])
        )
    else:
        invalid_email_count = 0

    if "units" in df.columns:
        invalid_unit_count = int(
            sum(_is_invalid_unit(val) for val in df["units"])
        )
    else:
        invalid_unit_count = 0

    if "country" in df.columns:
        country_values = sorted(
            {val for val in df["country"] if not _is_missing(val)}
        )
    else:
        country_values = []

    report = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_required_columns": missing_required_columns,
        "unexpected_columns": unexpected_columns,
        "duplicate_row_count": duplicate_row_count,
        "duplicate_supplier_id_row_count": duplicate_supplier_id_row_count,
        "missing_value_count_by_column": missing_value_count_by_column,
        "invalid_email_count": invalid_email_count,
        "invalid_unit_count": invalid_unit_count,
        "country_values": country_values,
    }

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    return report


if __name__ == "__main__":
    main()