import re

import pandas as pd


def pregunta_01():
    """
    Convierte el reporte `data/clusters_report.txt` en un DataFrame de Pandas.
    """
    with open("data/clusters_report.txt", "r", encoding="utf-8") as file:
        lines = file.readlines()

    # Patrón para detectar el inicio de un clúster:
    # grupo 1: cluster | grupo 2: cantidad | grupo 3: porcentaje | grupo 4: palabras clave
    cluster_pattern = re.compile(r"^\s*(\d+)\s+(\d+)\s+([\d,]+)\s*%\s+(.*)$")

    rows = []
    current_row = None

    for line in lines:
        match = cluster_pattern.match(line)
        if match:
            if current_row is not None:
                rows.append(current_row)

            current_row = {
                "cluster": int(match.group(1)),
                "cantidad_de_palabras_clave": int(match.group(2)),
                "porcentaje_de_palabras_clave": float(match.group(3).replace(",", ".")),
                "principales_palabras_clave": [match.group(4).strip()],
            }
        elif current_row is not None and line.strip():
            # Línea de continuación de palabras clave del clúster actual
            current_row["principales_palabras_clave"].append(line.strip())

    # Agregar el último clúster procesado
    if current_row is not None:
        rows.append(current_row)

    # Unir y normalizar el texto de las palabras clave
    for row in rows:
        texto = " ".join(row["principales_palabras_clave"])
        texto = re.sub(r"\s+", " ", texto)          # Colapsar múltiples espacios
        texto = re.sub(r"\s*,\s*", ", ", texto)     # Asegurar coma seguida de un único espacio
        row["principales_palabras_clave"] = texto.strip().rstrip(".")

    return pd.DataFrame(rows)
