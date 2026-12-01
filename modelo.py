"""Árbol de decisión de una carga: vender cereza a la central o beneficiar en la finca.

Mismo modelo que la página (index.html) y que modelo.xlsx. Lee los supuestos de
supuestos.csv; cualquier valor se puede cambiar desde la línea de comandos.

El resultado es el precio por kg de cereza que tendría que pagar la central para
que al productor le dé igual (p*). Si la central paga menos, conviene beneficiar.

Uso:
    python modelo.py                         # valores de ejemplo
    python modelo.py c=500 Cb=60000          # cambia supuestos
    python modelo.py liquidez=si             # vende ya o no puede secar: vende café húmedo
    python modelo.py benef=no                # sin beneficiadero: piso del precio
    python modelo.py p=4200                  # prueba un precio y da las condiciones

Unidades: pesos de hoy por carga de 125 kg de pergamino seco; precios por kg de cereza.
Los porcentajes se escriben como en la página: 15.25 es 15,25 %.
Licencia CC BY-NC 4.0. Emilio José Bonnet, 2026.
"""
import csv
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
CPS = 125.0  # kg de pergamino seco por carga


def leer_supuestos(ruta=os.path.join(AQUI, "supuestos.csv")):
    with open(ruta, encoding="utf-8") as f:
        return {fila["id"]: float(fila["valor_ejemplo"]) for fila in csv.DictReader(f)}


def modelo(x, benef=True, liquidez=False, p=None):
    """Resuelve el árbol. Devuelve un diccionario con ramas, hojas y condiciones."""
    MC, MH = x["Mc"], x["Mh"]

    def P(FR):  # precio de una carga según su factor
        return x["P94"] * (1 - x["s"] / 100 * (FR - 94))

    def delta(t):  # descuento por esperar t días
        return (1 + x["i"] / 100) ** (-t / 365)

    PB = P(x["FRj"])
    L = PB * (1 - delta(x["d"]))                 # costo de esperar d días para cobrar
    Fcer, Fcps, Fh = x["c"] * MC, x["c"] * CPS, x["c"] * MH

    # Rama finca
    EVseco = PB - L - x["Cb"] - Fcps + x["vN"]
    Rm = MH / CPS * x["pm"] / 100 * x["P94"]     # pago por el café húmedo, sin factor
    Cbw = (1 - x["sig"] / 100) * x["Cb"]         # beneficio sin secado
    EVhum = Rm - Cbw - Fh + x["vN"]
    EVB = (EVhum if liquidez else EVseco) if benef else None

    # Rama central: pago p por kg de cereza, reliquidación r % del pago con probabilidad ρ
    k = x["rho"] * x["r"] / 100 * delta(x["tR"])
    Rec = x["Crec"] * MC
    ref = EVB if benef else Rec
    pstar = (ref + Fcer) / (MC * (1 + k))         # precio de indiferencia
    piso = (Rec + Fcer) / (MC * (1 + k))          # recoger y transportar
    pp = p if p else pstar
    PA = pp * MC
    Rl = x["r"] / 100 * PA * delta(x["tR"])
    A1, A2 = PA - Fcer + Rl, PA - Fcer
    EVA = PA - Fcer + x["rho"] * Rl

    r = {"P": P, "delta": delta, "PB": PB, "L": L, "Fcer": Fcer, "Fcps": Fcps, "Fh": Fh,
         "EVseco": EVseco, "Rm": Rm, "Cbw": Cbw, "EVhum": EVhum, "EVB": EVB, "k": k,
         "Rec": Rec, "pstar": pstar, "piso": piso, "p": pp, "PA": PA, "Rl": Rl,
         "A1": A1, "A2": A2, "EVA": EVA,
         "pi_h_empate": (EVseco + Cbw + Fh - x["vN"]) / (MH / CPS * x["P94"]) * 100,
         "pstar_pct": pstar / (PB / MC) * 100,
         "S": PB - P(x["FRbar"]),
         "utilidad_central": EVA - x["Cp"], "utilidad_finca": EVB - x["Cp"] if benef else None}
    q = (EVhum + x["Cb"] + Fcps - x["vN"]) / PB     # δ(d) con el que húmedo = seco
    if x["d"] <= 0:
        r["i_humedo"] = None
    elif q >= 1:
        r["i_humedo"] = 0.0
    elif q <= 0:
        r["i_humedo"] = math.inf
    else:
        try:
            r["i_humedo"] = (q ** (-365 / x["d"]) - 1) * 100
        except OverflowError:
            r["i_humedo"] = math.inf
    r["vende_central"] = (EVA >= EVB - 0.5) if benef else True

    # Condiciones para el precio p (cada una deja las demás quietas)
    if benef:
        net = PA * (1 + k) - Fcer                 # lo que deja la central, neto de flete
        if liquidez:
            r["c_estrella"] = (PA * (1 + k) - Rm + Cbw - x["vN"]) / (MC - MH)
            r["Cb_estrella"] = (Rm - Fh + x["vN"] - net) / (1 - x["sig"] / 100) if x["sig"] < 100 else None
            r["pi_h_estrella"] = (net + Cbw + Fh - x["vN"]) / (MH / CPS * x["P94"]) * 100
            r["d_estrella"] = None
        else:
            r["c_estrella"] = (PA * (1 + k) - (PB - L) + x["Cb"] - x["vN"]) / (MC - CPS)
            r["Cb_estrella"] = (PB - L) - Fcps + x["vN"] - net
            r["pi_h_estrella"] = None
            X = net + x["Cb"] + Fcps - x["vN"]    # la finca necesita P(FR_j)·δ(d) > X
            if x["i"] <= 0:
                r["d_estrella"] = math.inf if PB > X else -math.inf
            elif X <= 0:
                r["d_estrella"] = math.inf
            elif X >= PB:
                r["d_estrella"] = -math.inf
            else:
                r["d_estrella"] = 365 * math.log(PB / X) / math.log(1 + x["i"] / 100)
    return r


def pesos(v):
    return ("−" if v < 0 else "") + "$" + f"{abs(v):,.0f}".replace(",", ".")


def main(args):
    x = leer_supuestos()
    benef, liquidez, p = True, False, None
    for a in args:
        if "=" not in a:
            continue
        k, v = a.split("=", 1)
        if k == "benef":
            benef = v.lower() not in ("no", "0", "false")
        elif k == "liquidez":
            liquidez = v.lower() in ("si", "sí", "1", "true")
        elif k == "p":
            p = float(v)
        elif k in x:
            x[k] = float(v)
        else:
            sys.exit(f"No existe el supuesto '{k}'. Revisa supuestos.csv.")
    r = modelo(x, benef, liquidez, p)
    kg = lambda v: pesos(v) + " por kg de cereza"
    c = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
    print("Árbol de una carga (pesos de hoy por carga)")
    if benef:
        print(f"  Vender seco a los {x['d']:.0f} días:  {pesos(r['EVseco'])}")
        print(f"  Vender húmedo al {x['pm']:.0f} %:      {pesos(r['EVhum'])}"
              f"  (iguala al seco con {c(r['pi_h_empate'])} % del precio)")
        print(f"  Finca ({'vende ya o no puede secar: húmedo' if liquidez else 'seco'}): {pesos(r['EVB'])}")
        ih = r["i_humedo"]
        if ih is not None:
            print("  El húmedo le gana al seco " + ("con cualquier tasa" if ih == 0 else "con ninguna tasa" if ih == math.inf
                  else f"si el dinero cuesta más de {c(ih, 0)} % al año ({c(((1 + ih / 100) ** (1 / 12) - 1) * 100)} % al mes)"))
        print(f"  Precio que tendría que pagar la central, p*: {kg(r['pstar'])}"
              f" = {c(r['pstar_pct'])} % del valor de tu café como pergamino")
    else:
        print("  Sin beneficiadero: vende cereza.")
    print(f"  Piso sin beneficiadero (recoger y transportar): {kg(r['piso'])}")
    print(f"  Si la central paga igual a todos, tu calidad cede {pesos(r['S'])} por carga")
    if p:
        print(f"Precio de prueba {kg(p)}: E(V) central {pesos(r['EVA'])}"
              + (f" → {'vende a la central' if r['vende_central'] else 'beneficia'}" if benef else ""))
        if benef:
            print("Condiciones con ese precio (las demás variables quietas)")
            cs = r["c_estrella"]
            print("  Flete: " + ("beneficia con cualquiera" if cs <= 0 else f"beneficia si pasa de {pesos(cs)} por kg"))
            cb = r["Cb_estrella"]
            if cb is not None:
                print("  Costo de beneficio: " + ("vende a la central con cualquiera" if cb <= 0 else
                      f"beneficia si es menor que {pesos(cb)} por carga"))
            if liquidez:
                print(f"  Café húmedo: beneficia si se paga a más de {c(max(0, r['pi_h_estrella']), 0)} % del precio")
            else:
                d = r["d_estrella"]
                print("  Días hasta cobrar: " + ("beneficia con cualquiera" if d == math.inf else
                      "vende a la central con cualquiera" if d == -math.inf else f"beneficia si son menos de {d:.0f}"))
    print("Valores de ejemplo salvo los marcados 'con fuente' en supuestos.csv.")


if __name__ == "__main__":
    main(sys.argv[1:])
