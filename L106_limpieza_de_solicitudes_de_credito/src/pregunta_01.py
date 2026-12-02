import os
import pandas as pd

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

    columnas = [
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


    df = pd.read_csv("data/solicitudes_de_credito.csv.gz", sep=";")
    df = df[columnas].copy()


    columnas_texto = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito",
    ]
    for col in columnas_texto:
        df[col] = (
            df[col]
            .astype("string")
            .str.lower()
            .str.replace(r"[_\-]+", " ", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
            .replace("", pd.NA)
        )


    df["estrato"] = pd.to_numeric(df["estrato"], errors="coerce")


    df["monto_del_credito"] = pd.to_numeric(
        df["monto_del_credito"]
        .astype("string")
        .str.replace(r"[\$\s,]", "", regex=True)
        .str.replace(r"\.0+$", "", regex=True),
        errors="coerce",
    )


    fechas = df["fecha_de_beneficio"].astype("string").str.strip()
    parseadas = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    for formato in ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"]:
        parseadas = parseadas.fillna(
            pd.to_datetime(fechas, format=formato, errors="coerce")
        )
    df["fecha_de_beneficio"] = parseadas.dt.strftime("%Y-%m-%d")


    obligatorias = [c for c in columnas if c != "comuna_ciudadano"]
    df = df.dropna(subset=obligatorias)
    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].astype(int)
    df = df.drop_duplicates().reset_index(drop=True)


    os.makedirs("submission", exist_ok=True)
    df.to_csv("submission/solicitudes_de_credito.csv", sep=";", index=False)