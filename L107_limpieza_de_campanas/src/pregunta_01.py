import pandas as pd


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
    archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
    información mezclada del cliente, de la campaña y del contexto económico.
    Su tarea es leerlos directamente desde los archivos comprimidos, sin
    descomprimirlos a mano, y separarlos en tres tablas limpias.

    Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
    de Pandas y con las columnas en el orden indicado:

    1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
       `credit_default` y `mortgage`.
       - En `job`, elimine los puntos y cambie los guiones por guiones bajos.
       - En `education`, cambie los puntos por guiones bajos y deje el valor
         `unknown` como faltante.
       - En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
         en cualquier otro caso.

    2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
       `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
       `last_contact_date`.
       - En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
         cualquier otro caso.
       - En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
         cualquier otro caso.
       - Construya `last_contact_date` a partir de las columnas `month` y
         `day`, usando el año 2022 y el formato `AAAA-MM-DD`.

    3. `economics.csv`: `client_id`, `cons_price_idx` y
       `euribor_three_months`.

    La función también debe retornar las tres tablas, en el orden `client`,
    `campaign` y `economics`.

    Ejemplo del formato de `campaign.csv`:

        client_id,number_contacts,contact_duration,...,last_contact_date
        0,1,261,...,2022-05-13
        ...
    """

import glob
from pathlib import Path
import pandas as pd


def _resolve_base_dir() -> Path:
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if list(parent.glob("data/bank-marketing-campaing-*.csv.gz")):
            return parent
    return Path.cwd()


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
    archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
    información mezclada del cliente, de la campaña y del contexto económico.
    Su tarea es leerlos directamente desde los archivos comprimidos, sin
    descomprimirlos a mano, y separarlos en tres tablas limpias.

    Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
    de Pandas y con las columnas en el orden indicado:

1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
       `credit_default` y `mortgage`.
- En `job`, elimine los puntos y cambie los guiones por guiones bajos.
- En `education`, cambie los puntos por guiones bajos y deje el valor
         `unknown` como faltante.
- En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
         en cualquier otro caso.

2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
       `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
       `last_contact_date`.
- En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
         cualquier otro caso.
- En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
         cualquier otro caso.
- Construya `last_contact_date` a partir de las columnas `month` y
         `day`, usando el año 2022 y el formato `AAAA-MM-DD`.

3. `economics.csv`: `client_id`, `cons_price_idx` y
       `euribor_three_months`.

    La función también debe retornar las tres tablas, en el orden `client`,
    `campaign` y `economics`.

    Ejemplo del formato de `campaign.csv`:

        client_id,number_contacts,contact_duration,...,last_contact_date
        0,1,261,...,2022-05-13
        ...
    """
    base_dir = _resolve_base_dir()
    pattern = str(base_dir / "data" / "bank-marketing-campaing-*.csv.gz")
    files = sorted(glob.glob(pattern))
    if not files:
        files = sorted(glob.glob("data/bank-marketing-campaing-*.csv.gz"))
    if not files:
        raise FileNotFoundError(
            "No se encontraron archivos en 'data/bank-marketing-campaing-*.csv.gz'"
        )

    dfs = [pd.read_csv(f, compression="gzip") for f in files]
    df = pd.concat(dfs, ignore_index=True)

    job_series = (
        df["job"]
        .astype("string")
        .str.strip()
        .str.replace(".", "", regex=False)
        .str.replace("-", "_", regex=False)
    )

    education_series = (
        df["education"]
        .astype("string")
        .str.strip()
        .str.replace(".", "_", regex=False)
    )
    education_series = education_series.mask(
        education_series.str.lower() == "unknown", pd.NA
    )

    client = pd.DataFrame(
        {
            "client_id": df["client_id"],
            "age": df["age"],
            "job": job_series,
            "marital": df["marital"],
            "education": education_series,
            "credit_default": (
                df["credit_default"].astype("string").str.strip().str.lower() == "yes"
            ).astype(int),
            "mortgage": (
                df["mortgage"].astype("string").str.strip().str.lower() == "yes"
            ).astype(int),
        }
    )[
        [
            "client_id",
            "age",
            "job",
            "marital",
            "education",
            "credit_default",
            "mortgage",
        ]
    ]

    month_map = {
        "jan": "01",
        "feb": "02",
        "mar": "03",
        "apr": "04",
        "may": "05",
        "jun": "06",
        "jul": "07",
        "aug": "08",
        "sep": "09",
        "oct": "10",
        "nov": "11",
        "dec": "12",
    }
    month_str = (
        df["month"].astype("string").str.strip().str.lower().map(month_map)
    )
    day_str = (
        pd.to_numeric(df["day"], errors="coerce")
        .astype("Int64")
        .astype("string")
        .str.zfill(2)
    )
    last_contact_date = "2022-" + month_str + "-" + day_str

    campaign = pd.DataFrame(
        {
            "client_id": df["client_id"],
            "number_contacts": df["number_contacts"],
            "contact_duration": df["contact_duration"],
            "previous_campaign_contacts": df["previous_campaign_contacts"],
            "previous_outcome": (
                df["previous_outcome"].astype("string").str.strip().str.lower()
                == "success"
            ).astype(int),
            "campaign_outcome": (
                df["campaign_outcome"].astype("string").str.strip().str.lower()
                == "yes"
            ).astype(int),
            "last_contact_date": last_contact_date,
        }
    )[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "last_contact_date",
        ]
    ]

    economics = pd.DataFrame(
        {
            "client_id": df["client_id"],
            "cons_price_idx": df["cons_price_idx"],
            "euribor_three_months": df["euribor_three_months"],
        }
    )[
        [
            "client_id",
            "cons_price_idx",
            "euribor_three_months",
        ]
    ]

    out_dir = base_dir / "submission"
    out_dir.mkdir(parents=True, exist_ok=True)
    client.to_csv(out_dir / "client.csv", index=False)
    campaign.to_csv(out_dir / "campaign.csv", index=False)
    economics.to_csv(out_dir / "economics.csv", index=False)

    return client, campaign, economics
