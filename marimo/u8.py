import marimo

__generated_with = "0.23.8"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import matplotlib.pyplot as plt

    return mo, pd, plt


@app.cell
def _(mo):
    mo.md(r"""
    # Unidad 8 · Regulación de IA y cierre

    Versión interactiva de auditoría final sobre **CuencaDatos**: privacidad (*k*-anonimato en `tambo/personal.csv`), explicabilidad de rechazos (`planta/recepcion_leche.csv`) y clasificación regulatoria (EU AI Act + Ley 25.326).
    """)
    return


@app.cell
def _(pd):
    import gzip
    import io
    from urllib.request import urlopen

    BASE = "https://lucasjavierperez.github.io/CuencaDatos/datos/"

    def tabla(nombre, version="limpio", **kw):
        data = urlopen(f"{BASE}{version}/{nombre}.csv").read()
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        return pd.read_csv(io.BytesIO(data), **kw)

    return (tabla,)


@app.cell
def _(mo, tabla):
    personal = tabla("tambo/personal")
    recep = tabla("planta/recepcion_leche", parse_dates=["fecha"])
    fallas = tabla("planta/fallas_equipos", parse_dates=["fecha_hora"])

    grupos = personal.groupby(["turno", "rol"]).size().reset_index(name="k")
    mo.vstack([
        mo.md("### 1. Auditoría de privacidad (Ley 25.326) sobre `tambo/personal.csv`"),
        mo.md(f"Combinaciones `(turno, rol)` con `k = 1` (persona única): **{int((grupos['k'] == 1).sum())}**."),
        mo.ui.table(grupos, selection=None),
    ])
    return fallas, recep


@app.cell
def _(mo):
    mo.md(r"""
    ### 2. Clasificador interactivo de riesgo (EU AI Act + Ley 25.326)

    Elegí un caso del proyecto para revisar qué nivel de riesgo tiene y qué controles exige antes de entregar al «cliente».
    """)
    return


@app.cell
def _(mo):
    caso = mo.ui.dropdown(
        [
            "Alerta de vibración en ENV-2 (mantenimiento)",
            "Scoring crediticio automático a tambos",
            "Asignación automática de sanciones en personal.csv",
            "Chatbot informativo de atención al cliente",
        ],
        value="Alerta de vibración en ENV-2 (mantenimiento)",
        label="Caso a auditar",
    )
    caso
    return (caso,)


@app.cell
def _(caso, fallas, mo, plt, recep):
    c = caso.value
    if c.startswith("Alerta"):
        nivel = "Riesgo mínimo (uso industrial sobre máquina)"
        regla = "Validar costos FP/FN, evitar fuga de datos y mantener revisión del supervisor."
    elif c.startswith("Chatbot"):
        nivel = "Riesgo limitado (obligación de transparencia)"
        regla = "Informar que responde una IA, no cargar datos personales sin consentimiento."
    else:
        nivel = "Alto riesgo (EU AI Act) + Ley 25.326 art. 20"
        regla = "Exige auditoría de sesgos, explicabilidad de criterios y revisión humana obligatoria."

    rech = recep[~recep["aceptada"]]
    por_tambo = rech.groupby("tambo_id")["litros"].sum().sort_values(ascending=False).head(5)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.2))
    por_tambo.plot(kind="bar", ax=ax1, color="#C2412D")
    ax1.set_title("Litros rechazados (top 5 tambos)")
    ax1.set_ylabel("litros")
    fallas["equipo_id"].value_counts().plot(kind="bar", ax=ax2, color="#4A82C6")
    ax2.set_title("Fallas por equipo en planta")
    ax2.set_ylabel("cantidad")
    fig.tight_layout()

    mo.vstack([
        mo.callout(mo.md(f"**Clasificación:** {nivel}\n\n**Control exigido:** {regla}"), kind="info"),
        fig,
    ])
    return


if __name__ == "__main__":
    app.run()
