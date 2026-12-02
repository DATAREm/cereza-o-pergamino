"""Actualiza el precio interno de referencia de la FNC en el repositorio.

Descarga la tabla diaria de la Federación Nacional de Cafeteros, saca el precio
de la carga con factor 94 (P94) y la pendiente por punto de factor (s), y los
escribe en precio.json, supuestos.csv y modelo.xlsx. Si algo no cuadra, falla
sin tocar nada: la página sigue con el último precio válido.

Lo corre .github/workflows/precio.yml todos los días.
"""
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import urllib.request

URL = os.environ.get("FNC_URL", "https://federaciondecafeteros.org/wp-content/uploads/2026/03/precio_cafe.pdf")
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MESES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7,
         "agosto": 8, "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}
ABR = ["", "ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MILLONES = re.compile(r"\d{1,3}(?:[.,]\d{3}){2}(?![\d])")


def num(t):
    return int(re.sub(r"[.,]", "", t))


def descargar():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (cereza-o-pergamino; actualizacion diaria)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def texto_pdf(datos):
    import pdfplumber
    with pdfplumber.open(io.BytesIO(datos)) as pdf:
        return "\n".join((p.extract_text() or "") for p in pdf.pages)


def leer(texto):
    t = texto.replace("\xa0", " ")
    # fecha: "Diciembre 01 / 2026" (formato de la FNC) o "01 de diciembre de 2026"
    fecha = None
    for m in re.finditer(r"([A-Za-zñÑ]+)\s+(\d{1,2})\s*/\s*(\d{4})", t):
        if m.group(1).lower() in MESES:
            fecha = dt.date(int(m.group(3)), MESES[m.group(1).lower()], int(m.group(2)))
            break
    if not fecha:
        m = re.search(r"(\d{1,2})\s+de\s+([A-Za-zñÑ]+)\s+(?:de|del)\s+(\d{4})", t, re.I)
        if m and m.group(2).lower() in MESES:
            fecha = dt.date(int(m.group(3)), MESES[m.group(2).lower()], int(m.group(1)))
    if not fecha:
        raise ValueError("No encontré la fecha de la tabla.")
    # precio interno de referencia: "... pergamino seco FR 94 2,070,000 COP"
    m = (re.search(r"FR\s*94\s+(" + MILLONES.pattern + ")", t)
         or re.search(r"referencia[\s\S]{0,300}?(" + MILLONES.pattern + ")", t, re.I))
    if not m:
        raise ValueError("No encontré el precio interno de referencia.")
    ref = num(m.group(1))
    # tabla por factor: filas que empiezan por 88..100
    filas = {}
    for linea in t.splitlines():
        f = re.match(r"^\s*(8[89]|9\d|100)(?:[,.]0+)?\s+(.*)$", linea)
        if f:
            nums = [num(x) for x in MILLONES.findall(f.group(2))]
            if nums:
                filas.setdefault(int(f.group(1)), nums)
    if 94 not in filas:
        raise ValueError("No encontré la fila del factor 94.")
    if ref not in filas[94]:
        raise ValueError(f"El precio de referencia {ref} no aparece en la fila del factor 94: {filas[94]}")
    col = filas[94].index(ref)
    tabla = {f: v[col] for f, v in filas.items() if len(v) > col}
    if not (88 in tabla and 100 in tabla):
        raise ValueError("Faltan las filas 88 o 100 en la tabla.")
    s = round((tabla[88] - tabla[100]) / (12 * ref) * 100, 3)
    if not (1_000_000 <= ref <= 6_000_000) or not (0.2 <= s <= 1.2):
        raise ValueError(f"Valores fuera de rango: P94={ref}, s={s}")
    return fecha, ref, s, dict(sorted(tabla.items()))


def escribir(fecha, ref, s, tabla):
    texto_fecha = f"{fecha.day} {ABR[fecha.month]} {fecha.year}"
    nuevo = {"fecha": fecha.isoformat(), "fecha_texto": texto_fecha, "P94": ref, "s": s,
             "tabla": {str(k): v for k, v in tabla.items()}, "fuente": URL}
    ruta = os.path.join(AQUI, "precio.json")
    viejo = json.load(open(ruta, encoding="utf-8")) if os.path.exists(ruta) else {}
    if {k: viejo.get(k) for k in ("fecha", "P94", "s")} == {k: nuevo[k] for k in ("fecha", "P94", "s")}:
        print("Sin cambios:", texto_fecha, ref, s)
        return False
    json.dump(nuevo, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # supuestos.csv
    rcsv = os.path.join(AQUI, "supuestos.csv")
    filas = list(csv.reader(open(rcsv, encoding="utf-8")))
    for f in filas:
        if f[0] == "P94":
            f[3] = str(ref)
            f[6] = f"FNC, precio interno de referencia del {texto_fecha}: ${ref:,.0f} por carga con factor 94. Se actualiza a diario.".replace(",", ".")
        if f[0] == "s":
            f[3] = str(s)
            f[6] = (f"Pendiente de la tabla de la FNC del {texto_fecha}, de factor 88 (${tabla[88]:,.0f}) "
                    f"a 100 (${tabla[100]:,.0f}).").replace(",", ".")
    csv.writer(open(rcsv, "w", encoding="utf-8", newline="")).writerows(filas)
    # modelo.xlsx: solo las dos celdas de entrada; Excel recalcula al abrir
    try:
        import openpyxl
        rx = os.path.join(AQUI, "modelo.xlsx")
        wb = openpyxl.load_workbook(rx)
        ws = wb["Supuestos"]
        for fila in ws.iter_rows(min_row=4):
            if fila[1].value == "x_P94":
                fila[3].value = ref
                fila[6].value = f"FNC, precio interno de referencia del {texto_fecha}. Se actualiza a diario."
            if fila[1].value == "x_s":
                fila[3].value = s / 100
        wb.calculation.fullCalcOnLoad = True
        wb.save(rx)
    except Exception as e:  # el Excel no debe frenar la actualización del precio
        print("Aviso: no actualicé modelo.xlsx:", e)
    print("Actualizado:", texto_fecha, ref, s)
    return True


def main():
    datos = descargar()
    texto = texto_pdf(datos)
    if "--debug" in sys.argv:
        print(texto[:4000])
    fecha, ref, s, tabla = leer(texto)
    print("Leído:", fecha, ref, s, tabla)
    escribir(fecha, ref, s, tabla)


if __name__ == "__main__":
    main()
