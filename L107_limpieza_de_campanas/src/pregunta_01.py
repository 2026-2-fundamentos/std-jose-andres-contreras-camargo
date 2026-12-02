import pandas as pd
from pathlib import Path

PATH = Path(__file__).resolve().parents[1]
INPUT_FILE = PATH / "data" / "bank-marketing-campaing-*.csv.gz"
OUTPUT_DIR = PATH / "submission"

YEAR = 2022

MONTH_TO_NUMBER = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4,
        "may": 5, "jun": 6, "jul": 7, "aug": 8,
        "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    }

CLIENT_COLUMNS = [
        "client_id", "age", "job", "marital",
        "education", "credit_default", "mortgage",
    ]
CAMPAIGN_COLUMNS = [
        "client_id", "number_contacts", "contact_duration",
        "previous_campaign_contacts", "previous_outcome",
        "campaign_outcome", "last_contact_date",
    ]
ECONOMICS_COLUMNS = ["client_id", "cons_price_idx", "euribor_three_months"]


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
    files = sorted(INPUT_FILE.parent.glob(INPUT_FILE.name))
    df = pd.concat(map(pd.read_csv, files), ignore_index=True)
    
    # Tabla client
    
    client = df[CLIENT_COLUMNS].copy()

    client["job"] = (
        client["job"]
        .str.replace(".", "", regex=False)
        .str.replace("-", "_", regex=False)
    )

    client["education"] = client["education"].str.replace(".", "_", regex=False)
    client["education"] = client["education"].replace("unknown", pd.NA)

    client["credit_default"] = (client["credit_default"] == "yes").astype(int)
    client["mortgage"] = (client["mortgage"] == "yes").astype(int)
    
    
    #Tabla campaign
    
    campaign = df[
        [
            "client_id", "number_contacts", "contact_duration",
            "previous_campaign_contacts", "previous_outcome",
            "campaign_outcome", "month", "day",
        ]
    ].copy()

    campaign["previous_outcome"] = (campaign["previous_outcome"] == "success").astype(int)
    campaign["campaign_outcome"] = (campaign["campaign_outcome"] == "yes").astype(int)

    dates = pd.to_datetime(
        {
            "year": YEAR,
            "month": campaign["month"].str.lower().map(MONTH_TO_NUMBER),
            "day": campaign["day"],
        }
    )
    campaign["last_contact_date"] = dates.dt.strftime("%Y-%m-%d")

    campaign = campaign[CAMPAIGN_COLUMNS]
    
    # Tabla economics
    
    economics = df[ECONOMICS_COLUMNS].copy()
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    client.to_csv(OUTPUT_DIR / "client.csv", index=False)
    campaign.to_csv(OUTPUT_DIR / "campaign.csv", index=False)
    economics.to_csv(OUTPUT_DIR / "economics.csv", index=False)

    return client, campaign, economics