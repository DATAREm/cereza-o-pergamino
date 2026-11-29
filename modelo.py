"""Árbol de decisión de una carga: vender cereza a la central o beneficiar y vender pergamino.

Mismo modelo que la página (index.html) y que modelo.xlsx. Lee los supuestos de
supuestos.csv; cualquier valor se puede cambiar desde la línea de comandos.

Uso:
    python modelo.py                       # valores de ejemplo
    python modelo.py pic=95 Cb=180000      # cambia supuestos
    python modelo.py regla=uniforme FRj=90
    python modelo.py --umbrales            # agrega los umbrales despejados

Unidades: pesos por carga de 125 kg de pergamino seco, en valor de hoy.
Los porcentajes se escriben como en la página: 25 es 25 %.
Licencia CC BY-NC 4.0. Emilio José Bonnet, 2026.
"""
import csv
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))


def leer_supuestos(ruta=os.path.join(AQUI, "supuestos.csv")):
    x = {}
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            v = fila["valor_ejemplo"]
            x[fila["id"]] = v if fila["id"] == "regla" else float(v)
    return x


def modelo(x):
    """Resuelve el árbol hacia atrás. Devuelve un diccionario con nodos y hojas."""
    Mc = x["Mc"]

    def P(FR):  # precio de una carga según su factor
        return x["P94"] * (1 - x["s"] / 100 * (FR - 94))

    def delta(t):  # descuento por esperar t días
        return (1 + x["i"] / 100) ** (-t / 365)

    # Rama A: vender cereza a la central
    FRA = x["FRj"] if x["regla"] == "muestra" else x["FRbar"]
    PA = x["pic"] / 100 * P(FRA)
    nv = math.ceil(Mc / x["Q"])
    Ct = nv * (x["cf"] + 2 * x["k"] * x["d"])
    Rv = x["R"] / 100 * x["P94"] * delta(x["tR"])
    A1 = PA - Ct + x["b"] + Rv
    A2 = PA - Ct + x["b"]
    VEA = PA - Ct + x["b"] + x["rho"] * Rv

    # Rama B: beneficiar y vender pergamino
    sg = x["sig"] / 100

    def rama_b(FR):
        p = P(FR)
        ya = p * delta(x["tb"]) + x["vN"] - x["Cb"]
        sube = p * (1 + sg) * delta(x["tb"] + x["T"]) + x["vN"] - x["Cb"] - x["cs"]
        baja = p * (1 - sg) * delta(x["tb"] + x["T"]) + x["vN"] - x["Cb"] - x["cs"]
        guarda = x["u"] * sube + (1 - x["u"]) * baja
        return {"FR": FR, "P": p, "ya": ya, "sube": sube, "baja": baja,
                "guarda": guarda, "D": max(ya, guarda), "guardar": guarda > ya}

    B0 = rama_b(x["FRj"])
    B1 = rama_b(x["FRj"] + x["dFR"])
    VEB = (1 - x["pll"]) * B0["D"] + x["pll"] * B1["D"]
    return {"P": P, "delta": delta, "FRA": FRA, "PA": PA, "nv": nv, "Ct": Ct, "Rv": Rv,
            "A1": A1, "A2": A2, "VEA": VEA, "B0": B0, "B1": B1, "VEB": VEB,
            "diferencia": VEA - VEB}


def umbrales(x):
    r = modelo(x)
    extra = x["b"] + x["rho"] * r["Rv"]
    PFA = r["P"](r["FRA"])
    u = {}
    u["pic_estrella"] = (r["VEB"] + r["Ct"] - extra) / PFA * 100
    u["precio_kg_cereza"] = u["pic_estrella"] / 100 * PFA / x["Mc"]
    u["d_estrella"] = (((r["PA"] + extra - r["VEB"]) / r["nv"] - x["cf"]) / (2 * x["k"])
                       if x["k"] > 0 else None)
    u["Cb_estrella"] = x["Cb"] + r["VEB"] - r["VEA"]
    dD = r["B0"]["D"] - r["B1"]["D"]
    u["pll_estrella"] = (r["B0"]["D"] - r["VEA"]) / dD if abs(dD) > 1 else None
    u["S_precio_uniforme"] = x["pic"] / 100 * (r["P"](x["FRj"]) - r["P"](x["FRbar"]))
    dT = r["delta"](x["T"])
    u["g_estrella"] = (1 + x["cs"] / (r["B0"]["P"] * r["delta"](x["tb"]))) / dT - 1
    u["i_estrella"] = tasa_de_empate(x)
    return u


def tasa_de_empate(x, maximo=1000):
    """Tasa anual (%) donde las dos ramas empatan, si existe entre 0 y `maximo`."""
    f = lambda i: modelo({**x, "i": i})["diferencia"]
    previo, ip = f(0), 0
    for i in range(2, maximo + 1, 2):
        v = f(i)
        if (v > 0) != (previo > 0):
            a, b = ip, i
            for _ in range(40):
                m = (a + b) / 2
                if (f(m) > 0) == (previo > 0):
                    a = m
                else:
                    b = m
            return (a + b) / 2
        previo, ip = v, i
    return None


def pesos(v):
    return ("−" if v < 0 else "") + "$" + f"{abs(v):,.0f}".replace(",", ".")


def main(args):
    x = leer_supuestos()
    ver_umbrales = "--umbrales" in args
    for a in args:
        if "=" in a:
            k, v = a.split("=", 1)
            if k not in x:
                sys.exit(f"No existe el supuesto '{k}'. Revisa supuestos.csv.")
            x[k] = v if k == "regla" else float(v)
    r = modelo(x)
    print("Árbol de una carga (pesos de hoy por carga)")
    print(f"  E(V) central (vender cereza):  {pesos(r['VEA'])}")
    print(f"  E(V) finca (beneficiar):       {pesos(r['VEB'])}")
    print(f"  Diferencia central − finca:  {pesos(r['diferencia'])}")
    for nombre, B in (("sin lluvia", r["B0"]), ("con lluvia", r["B1"])):
        print(f"  Finca {nombre}: vender ya {pesos(B['ya'])}, guardar {pesos(B['guarda'])}"
              f" → {'guardar' if B['guardar'] else 'vender ya'}")
    if ver_umbrales:
        u = umbrales(x)
        print("Umbrales (las demás variables quietas)")
        c = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
        print(f"  π_c* precio de empate: {c(u['pic_estrella'])} % del pergamino"
              f" ({pesos(u['precio_kg_cereza'])} por kg de cereza)")
        d = u["d_estrella"]
        print("  d* distancia de empate: " + ("sin umbral (k = 0)" if d is None else
              "la central no conviene ni a 0 km" if d < 0 else f"{c(d)} km"))
        print(f"  C_b* costo de beneficio de empate: " + ("la central conviene aunque beneficiar no cueste"
              if u["Cb_estrella"] < 0 else pesos(u["Cb_estrella"])))
        p = u["pll_estrella"]
        print("  p_ll* lluvia de empate: " + ("sin umbral (ΔFR = 0)" if p is None else
              "la central conviene aun sin lluvia" if p < 0 else
              "ni con lluvia segura conviene la central" if p > 1 else c(p, 2)))
        print(f"  i* tasa de empate: "
              + ("no cambia entre 0 y 1.000 %" if u["i_estrella"] is None else f"{c(u['i_estrella'], 0)} % anual"))
        print(f"  S, lo que cede tu calidad con precio uniforme: {pesos(u['S_precio_uniforme'])}")
        print(f"  g*, alza necesaria para que guardar pague: {c(u['g_estrella'] * 100)} %")
    print("Valores de ejemplo salvo los marcados 'con fuente' en supuestos.csv.")


if __name__ == "__main__":
    main(sys.argv[1:])
