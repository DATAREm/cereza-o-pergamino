# Cereza o pergamino: árbol de decisión de una carga

¿A qué precio de la cereza le da igual a un caficultor vender a una central de beneficio o beneficiar en su finca?

**Ver la página:** https://datarem.github.io/cereza-o-pergamino/

Trabajo en proceso. El árbol se resuelve hacia atrás para una carga de 125 kg de pergamino seco (611 kg de cereza) y despeja los umbrales donde cambia la decisión: el precio de la cereza, la distancia a la central, el costo de beneficio, la lluvia y la tasa de interés. La página incluye el balance de masa de la carga (beneficio tradicional y Becolsub) y las emisiones de la cuna a la tostadora.

De los 25 valores del árbol, 4 tienen fuente, 1 es parcial, 11 son ejemplos y 9 no tienen dato público. El costo de beneficio viene del informe de costos de producción de 2024 del Acuerdo Café, Bosque y Clima. Con los valores de ejemplo el árbol da una respuesta que vale solo para esos valores; lo útil son los umbrales.

## Archivos

| Archivo | Qué es |
|---|---|
| `index.html` | La página interactiva. |
| `modelo.xlsx` | El mismo árbol en Excel. Cambia las celdas azules de la hoja Supuestos. |
| `modelo.py` | El mismo modelo en Python: `python modelo.py --umbrales pic=95 Cb=180000` |
| `supuestos.csv` | Los 25 valores con unidad, estado (con fuente, parcial, ejemplo, falta dato) y fuente. |

La página, el Excel y el script dan el mismo resultado. Si cambias uno, cambia los tres.

## Cómo aportar

- **Un dato con fuente:** abre un issue con la plantilla *Aportar un dato*.
- **Un error o una mejora:** abre un issue o un pull request. Ver [CONTRIBUTING.md](CONTRIBUTING.md).

Lo que más falta: el precio que paga la central por la cereza, su regla de precio (por muestra o uniforme), la reliquidación y el costo de producción por carga en la región de la central.

## Límites

Compara valores esperados (neutral al riesgo) para una carga aislada. No incluye las inversiones en maquinaria ni en tiempo de ningún actor, ni externalidades como la contaminación difusa de las aguas mieles. La lista completa está en la página.

Elaboración: Emilio José Bonnet. Las fuentes y advertencias completas están en la página.

Licencia: [CC BY-NC 4.0](LICENSE) para la visualización, los textos, el modelo y los cálculos (uso no comercial con atribución; usos comerciales requieren autorización). Los datos de origen se rigen por los términos de cada fuente.
