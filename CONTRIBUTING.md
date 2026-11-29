# Cómo aportar

Este repositorio es un trabajo en proceso. Los aportes más útiles son datos que hoy faltan.

## Aportar un dato

Abre un issue con la plantilla **Aportar un dato** e incluye:

1. **Qué valor:** el `id` de `supuestos.csv` (por ejemplo `Cb`, `pic`, `R`).
2. **El valor y su unidad.**
3. **La fuente:** documento, enlace, página o tabla. Si es un dato propio (de una finca o de una central), di de dónde sale y para cuántas cargas.
4. **Región y año** a los que aplica.

No se publican datos de una persona o finca identificable sin su permiso.

## Corregir o mejorar el modelo

- Abre un issue con la plantilla **Corregir o proponer** describiendo el problema, o un pull request.
- El modelo existe en tres lugares: `index.html` (función `model`), `modelo.py` y `modelo.xlsx`. Un cambio de fórmula tiene que llegar a los tres.
- Comprueba que den lo mismo: `python modelo.py --umbrales` debe coincidir con la página y con la hoja *Árbol* del Excel para los mismos supuestos.

## Lo que no entra en este repositorio

Recomendaciones de venta para una finca en particular. El árbol muestra umbrales; la decisión es de cada productor.
