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
    # Unidad 5 · Ciclo de vida del proyecto

    Versión interactiva sobre **Establecimiento Los Talas** (`agro/campanas.csv` y `agro/lotes.csv`). Explorá diferencias entre crudo y limpio y probá cómo cambia el resultado según las reglas que fijes en la especificación.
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
    camp = tabla("agro/campanas")
    camp_crudo = tabla("agro/campanas", version="crudo")
    lotes = tabla("agro/lotes")

    ceros = camp_crudo[camp_crudo["rinde_kg_ha"] <= 0]
    granizo = camp[camp["observaciones"].notna()]
    mo.vstack([
        mo.md(
            f"**Datos cargados:** `campanas` limpio (**{len(camp)}** filas), "
            f"`crudo` (**{len(camp_crudo)}** filas, **{len(ceros)}** con `rinde <= 0`) "
            f"y `lotes` (**{len(lotes)}** lotes, **{lotes['hectareas'].sum():.1f} ha**)."
        ),
        mo.ui.table(granizo[["campana", "lote_id", "cultivo", "lluvia_ciclo_mm", "rinde_kg_ha", "observaciones"]], selection=None),
    ])
    return camp, lotes


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** ¿Qué pasaría si la especificación no dijera qué hacer con la campaña de sequía?"),
        kind="warn",
    )
    return


@app.cell
def _(mo):
    cultivo_sel = mo.ui.dropdown(["maiz", "soja", "trigo"], value="maiz", label="Cultivo")
    incluir_sequia = mo.ui.switch(value=False, label="Incluir campaña 2022/23 (sequía)")
    incluir_granizo = mo.ui.switch(value=True, label="Incluir lotes con granizo")
    ejecutar_spec = mo.ui.run_button(label="Aplicar especificación")
    mo.hstack([cultivo_sel, incluir_sequia, incluir_granizo, ejecutar_spec], justify="start", gap=2)
    return cultivo_sel, ejecutar_spec, incluir_granizo, incluir_sequia


@app.cell
def _(camp, cultivo_sel, ejecutar_spec, incluir_granizo, incluir_sequia, lotes, mo, plt):
    mo.stop(
        not ejecutar_spec.value,
        mo.md("Pensá primero tu respuesta sobre la campaña de sequía y después apretá **Aplicar especificación**."),
    )
    sub = camp[camp["cultivo"] == cultivo_sel.value].copy()
    if not incluir_sequia.value:
        sub = sub[sub["campana"] != "2022/23"]
    if not incluir_granizo.value:
        sub = sub[sub["observaciones"] != "granizo"]

    merged = sub.merge(lotes, on="lote_id", how="left")
    por_camp = merged.groupby("campana")[["lluvia_ciclo_mm", "rinde_kg_ha"]].mean().round(1).reset_index()

    fig, ax = plt.subplots(figsize=(8.2, 3.3))
    colores = ["#C2412D" if c == "2022/23" else "#4A82C6" for c in por_camp["campana"]]
    ax.bar(por_camp["campana"], por_camp["rinde_kg_ha"], color=colores)
    ax.set_ylabel("rinde medio (kg/ha)")
    ax.set_title(f"Rinde promedio de {cultivo_sel.value} según especificación")
    fig.tight_layout()

    mo.vstack([
        mo.md(
            f"**Resultado para `{cultivo_sel.value}`:** **{len(merged)}** registros · "
            f"rinde promedio = **{merged['rinde_kg_ha'].mean():,.1f} kg/ha**."
        ),
        mo.ui.table(por_camp, selection=None),
        fig,
    ])
    return


if __name__ == "__main__":
    app.run()
