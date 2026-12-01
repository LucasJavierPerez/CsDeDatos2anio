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
    # Unidad 2 · Marco legal y datos

    Versión interactiva con `tambo/personal.csv` y `agro/monitor_rendimiento.csv`. La teoría completa y los pasos están en la página de la unidad.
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
def _(mo):
    mo.md(r"""
    ## 1 y 2. Responsabilidad profesional y Ley 25.326

    Antes de analizar o compartir un archivo hay que revisar el **esquema** (nombres y tipos de columna) sin exponer registros personales.
    """)
    return


@app.cell
def _(mo, pd, tabla):
    personal = tabla("tambo/personal")
    esquema = pd.DataFrame({
        "columna": personal.columns,
        "tipo": [str(t) for t in personal.dtypes],
        "clasificacion_legal": [
            "Identificador directo",
            "Identificador directo",
            "Cuasi-identificador / dato personal",
            "Atributo laboral (cuasi-identificador)",
            "Atributo laboral (cuasi-identificador)",
        ],
    })
    mo.vstack([
        mo.md(f"`tambo/personal.csv` tiene **{len(personal)} filas** y **{personal.shape[1]} columnas**."),
        mo.ui.table(esquema, selection=None),
    ])
    return (personal,)


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** ¿Por qué `fecha_nacimiento` sigue siendo un dato personal aunque borres la columna `nombre`?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Anonimización, cuasi-identificadores y *k*-anonimato

    Sacar `nombre` y `dni` no alcanza si la combinación de las columnas que quedan identifica a una sola persona (*k = 1*).
    """)
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** Si dejás `turno` y `rol`, ¿se puede saber igual quién es cada persona?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    auditar = mo.ui.run_button(label="Auditar personal.csv")
    cols_sel = mo.ui.multiselect(
        options=["nombre", "dni", "fecha_nacimiento", "turno", "rol"],
        value=["turno", "rol"],
        label="Columnas que dejás visibles",
    )
    mo.hstack([cols_sel, auditar], justify="start", gap=2)
    return auditar, cols_sel


@app.cell
def _(auditar, cols_sel, mo, personal):
    mo.stop(
        not auditar.value,
        mo.md("Pensá primero tu respuesta y después apretá **Auditar personal.csv**."),
    )
    elegidas = list(cols_sel.value)
    if not elegidas:
        out = mo.md("Elegí al menos una columna para medir el tamaño de los grupos (*k*).")
    else:
        grupos = (
            personal.groupby(elegidas, dropna=False)
            .size()
            .reset_index(name="k_grupo")
            .sort_values("k_grupo")
        )
        unicas = int((grupos["k_grupo"] == 1).sum())
        k_min = int(grupos["k_grupo"].min())
        out = mo.vstack([
            mo.md(f"**Resultado:** *k* mínimo = **{k_min}** · combinaciones únicas (*k = 1*): **{unicas}** de {len(grupos)} grupos."),
            mo.ui.table(grupos, selection=None),
        ])
    out
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Propiedad intelectual y datos del agro

    `agro/monitor_rendimiento.csv` tiene **6.869 puntos** registrados por la cosechadora de *Servicios Agrícolas del Sur S.R.L.* Elegí un lote para ver el mapa espacial de rinde.
    """)
    return


@app.cell
def _(mo):
    lote_sel = mo.ui.dropdown(["L03", "L06"], value="L03", label="Lote")
    lote_sel
    return (lote_sel,)


@app.cell
def _(lote_sel, mo, plt, tabla):
    monitor = tabla("agro/monitor_rendimiento")
    sub = monitor[monitor["lote_id"] == lote_sel.value]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    sc = ax.scatter(sub["x_m"], sub["y_m"], c=sub["rinde_kg_ha"], s=8, cmap="YlGn")
    plt.colorbar(sc, ax=ax, label="rinde (kg/ha)")
    ax.set_title(f"Lote {lote_sel.value} ({len(sub)} puntos · {sub['contratista'].iloc[0]})")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    fig.tight_layout()
    mo.vstack([
        mo.md(f"Total en `monitor_rendimiento.csv`: **{len(monitor)} filas**, contratista: **{monitor['contratista'].iloc[0]}**."),
        fig,
    ])
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** ¿Qué pasaría si el contratista vendiera esos mapas de rinde sin autorización del productor?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5. Semáforo de límites del agente

    Probá clasificar una lista de columnas antes de subir un archivo a un asistente de IA.
    """)
    return


@app.cell
def _(mo):
    tabla_check = mo.ui.dropdown(
        ["tambo/personal", "agro/monitor_rendimiento", "tambo/tanque_diario"],
        value="tambo/personal",
        label="Tabla a revisar",
    )
    tabla_check
    return (tabla_check,)


@app.cell
def _(mo, pd, tabla, tabla_check):
    SENSIBLES = {"nombre", "dni", "cuit", "telefono", "email", "fecha_nacimiento"}
    CUASI = {"turno", "rol", "contratista"}
    df_chk = tabla(tabla_check.value)
    filas_chk = []
    for col in df_chk.columns:
        if col in SENSIBLES:
            nivel = "ROJO · Nunca se sube"
        elif col in CUASI:
            nivel = "ÁMBAR · Revisar k-anonimato o licencia"
        else:
            nivel = "VERDE · Atributo técnico"
        filas_chk.append({"columna": col, "semaforo": nivel})
    mo.ui.table(pd.DataFrame(filas_chk), selection=None)
    return


if __name__ == "__main__":
    app.run()
