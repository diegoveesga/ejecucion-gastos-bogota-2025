"""
Procesamiento de la base de ejecución del Presupuesto Anual de Bogotá, cierre 2025.

Lee el Excel original de la SDH, limpia y valida los datos, recalcula los
indicadores y construye el sitio interactivo (Ejecucion_Gastos_Bogota_2025.html) a partir de la
plantilla (sitio/plantilla.html).

Uso
    python scripts/procesar_datos.py

Salidas
    datos/base_limpia.csv           registros depurados con indicadores
    datos/resumen_validacion.txt    controles de calidad y totales
    Ejecucion_Gastos_Bogota_2025.html   sitio listo para abrir o publicar
"""

from pathlib import Path
import json
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO = RAIZ / "datos" / "Base_Ejecucion_Bogota_2025.xlsx"
PLANTILLA = RAIZ / "sitio" / "plantilla.html"
SALIDA_HTML = RAIZ / "Ejecucion_Gastos_Bogota_2025.html"

COLUMNAS = {
    "Vigencia": "vigencia",
    "Plan de Gobierno": "plan",
    "Entidad": "entidad_full",
    "Sector": "sector",
    "Tipo de Centro Gestor": "centro_gestor",
    "Tipo de Gasto": "rubro",
    "Valor Precios": "precios",
    "Presupuesto Inicial": "inicial",
    "Presupuesto Disponible": "disponible",
    "Compromisos": "compromisos",
    "Giros": "giros",
}
MONTOS = ["inicial", "disponible", "compromisos", "giros"]


MENORES = {"de", "del", "la", "las", "los", "y", "e", "para", "el", "a"}
SIGLAS = {"ATENEA", "IDU", "UAESP", "UMV", "IDRD"}


def nombre_propio(texto: str) -> str:
    """Pasa nombres en mayúsculas a formato de nombre propio, respetando artículos y siglas."""
    palabras = []
    for i, p in enumerate(texto.split()):
        if p in SIGLAS:
            palabras.append(p)
        elif i > 0 and p.lower() in MENORES:
            palabras.append(p.lower())
        else:
            palabras.append(p.capitalize())
    return " ".join(palabras)


def cargar() -> pd.DataFrame:
    # El encabezado está en la fila 5 y la columna A viene vacía
    df = pd.read_excel(ARCHIVO, header=4)
    df = df.loc[:, [c for c in df.columns if c in COLUMNAS]].rename(columns=COLUMNAS)
    df = df[df["vigencia"].notna()].copy()
    return df


def limpiar(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    notas = []
    for c in ["entidad_full", "sector", "centro_gestor", "rubro", "precios", "plan"]:
        df[c] = df[c].astype(str).str.strip()

    n_typo = (df["centro_gestor"] == "Administración Centrral").sum()
    df["centro_gestor"] = df["centro_gestor"].replace(
        {"Administración Centrral": "Administración Central"}
    )
    notas.append(f"Se corrigió 'Administración Centrral' en {n_typo} registros.")

    partes = df["entidad_full"].str.split("-", n=1, expand=True)
    df["codigo"] = partes[0].str.strip()
    df["entidad"] = partes[1].str.strip().map(nombre_propio)
    df["sector"] = df["sector"].str.capitalize().replace({"Integracion social": "Integración social"})

    for c in MONTOS:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype("int64")

    ceros = df[df[MONTOS].sum(axis=1) == 0]
    notas.append(
        f"{len(ceros)} registros con todos los valores en cero se conservan en la base "
        "pero no afectan los indicadores."
    )

    # Indicadores recalculados (no se usan las columnas de porcentaje del archivo)
    df["reservas"] = df["compromisos"] - df["giros"]          # comprometido sin girar
    df["sin_comprometer"] = df["disponible"] - df["compromisos"]
    df["modificaciones"] = df["disponible"] - df["inicial"]

    def ratio(a, b):
        return (a / b).where(b > 0)

    df["pct_compromisos"] = ratio(df["compromisos"], df["disponible"])
    df["pct_giros"] = ratio(df["giros"], df["disponible"])
    df["pct_consolidacion"] = ratio(df["giros"], df["compromisos"])
    return df, notas


def validar(df: pd.DataFrame, notas: list[str]) -> list[str]:
    original = pd.read_excel(ARCHIVO, header=4)
    original = original[original["Vigencia"].notna()]
    for col_o, col_n in [("Presupuesto Disponible", "disponible"),
                         ("Compromisos", "compromisos"), ("Giros", "giros")]:
        assert int(original[col_o].sum()) == int(df[col_n].sum()), f"No cuadra {col_n}"
    notas.append("Los totales de disponible, compromisos y giros cuadran con el archivo original.")

    assert (df["giros"] <= df["compromisos"]).all(), "Hay giros mayores que compromisos"
    assert (df["compromisos"] <= df["disponible"]).all(), "Hay compromisos mayores que el disponible"
    notas.append("Ningún registro tiene giros mayores que compromisos ni compromisos mayores que el disponible.")
    notas.append(f"Vigencias presentes {sorted(df['vigencia'].unique().tolist())}, precios {df['precios'].unique().tolist()}.")
    return notas


def construir_sitio(df: pd.DataFrame) -> None:
    registros = (
        df[df[MONTOS].sum(axis=1) > 0][
            ["codigo", "entidad", "sector", "centro_gestor", "rubro"] + MONTOS
        ]
        .rename(columns={"centro_gestor": "cg"})
        .to_dict(orient="records")
    )
    datos = json.dumps(registros, ensure_ascii=False, separators=(",", ":"))
    html = PLANTILLA.read_text(encoding="utf-8").replace("/*__DATOS__*/[]", datos)
    SALIDA_HTML.write_text(html, encoding="utf-8")


def main():
    df = cargar()
    df, notas = limpiar(df)
    notas = validar(df, notas)

    df.drop(columns=["entidad_full"]).to_csv(
        RAIZ / "datos" / "base_limpia.csv", index=False, encoding="utf-8-sig"
    )

    t = df[["inicial", "disponible", "compromisos", "giros", "reservas"]].sum() / 1e12
    nombres = {"inicial": "Presupuesto inicial", "disponible": "Presupuesto disponible",
               "compromisos": "Compromisos", "giros": "Giros",
               "reservas": "Rezago presupuestal (compromisos menos giros)"}
    resumen = ["Resumen de validación", ""] + [f"- {n}" for n in notas] + [
        "",
        "Totales en billones de pesos corrientes",
    ] + [f"  {nombres[k]} {v:.2f}".replace(".", ",") for k, v in t.items()]
    (RAIZ / "datos" / "resumen_validacion.txt").write_text("\n".join(resumen), encoding="utf-8")
    print("\n".join(resumen))

    construir_sitio(df)
    print(f"\nSitio generado en {SALIDA_HTML}")


if __name__ == "__main__":
    main()
