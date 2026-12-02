# Cereza o pergamino: el precio de indiferencia de una carga

¿A qué precio de la cereza le da igual a un caficultor vender a una central de beneficio o beneficiar en su finca?

**Ver la página:** https://datarem.github.io/cereza-o-pergamino/

Trabajo en proceso. Es un análisis de punto de equilibrio con estructura de árbol de decisión, para una carga de 125 kg de pergamino seco (611 kg de cereza). El resultado es el precio por kilo de cereza que tendría que pagar la central para que al productor le dé igual, también como porcentaje del valor del café como pergamino: si paga menos, conviene beneficiar; si paga eso o más, vender cereza. Por encima de 100 %, la central pagaría más de lo que vale la cereza convertida en pergamino. Ese precio sale del valor del café como pergamino, menos lo que la finca se ahorra al no beneficiar y al no esperar el pago, más el flete de los 486 kg de más que pesa la cereza.

El árbol tiene dos condiciones y un nodo de azar:

- **Beneficiadero y secado.** Sin ellos no hay decisión: el árbol da el piso del precio, que es lo que cuesta recoger y transportar la cereza.
- **Vender ya o no poder secar.** Quien necesita la plata, o no tiene dónde secar en el pico de cosecha, vende el café húmedo el mismo día, que normalmente se paga al 50 % del precio de la carga sin importar la humedad ni el factor.
- **Reliquidación.** El único azar, con probabilidad 0,5 por convención y monto en 0 mientras no haya dato.

El resto de las incertidumbres (flete, días de secado, costos, precio) se exploran con palancas en la página. No incluye la lluvia: el daño puede ser poco o mucho y no hay cómo estimarlo.

El árbol no estima los costos ni la ganancia de la central, ni fija su precio. Para eso harían falta sus costos y saber cómo se reparten los fletes y los costos de beneficio entre las fincas de su zona.

De los 17 valores del árbol (las dos masas cuentan como uno), 6 tienen fuente, 3 son parciales, 3 son ejemplos y 5 no tienen dato público. El precio de la carga es el precio interno de referencia de la FNC del 1 dic 2026 ($2.070.000 con factor 94). Los costos de beneficio, recolección y producción vienen del informe de costos de producción de 2024 del Acuerdo Café, Bosque y Clima; las masas, de Cenicafé (Avances Técnicos 370). Los valores son de referencia para el ejercicio.

La página incluye también el balance de masa de la carga (beneficio tradicional y Becolsub) y las emisiones de la cuna a la tostadora.

## Archivos

| Archivo | Qué es |
|---|---|
| `index.html` | La página interactiva, con palancas y escenarios que se pueden compartir por enlace. |
| `modelo.xlsx` | El mismo modelo en Excel. Cambia las celdas azules de la hoja Supuestos; las condiciones y el precio de prueba están al final de esa hoja. |
| `modelo.py` | El mismo modelo en Python: `python modelo.py c=500 liquidez=si p=4200` |
| `supuestos.csv` | Los valores con unidad, estado (con fuente, parcial, ejemplo, falta dato), fuente y rango. |

La página, el Excel y el script dan el mismo resultado. Si cambias uno, cambia los tres.

## Precio del día

Una tarea de GitHub Actions (`.github/workflows/precio.yml`) lee tres veces al día (6:23 p. m., 10:23 p. m. y 8:23 a. m., hora de Bogotá) la tabla del precio interno de referencia de la FNC, saca el precio de la carga con factor 94 y la pendiente por punto de factor, y los guarda en `precio.json`, `supuestos.csv` y `modelo.xlsx`. La página lee `precio.json` al abrir. Si la tabla no se puede leer o los valores no cuadran, la tarea falla sin cambiar nada y la página sigue con el último precio válido. El script es `scripts/actualizar_precio.py`.

## Cómo aportar

- **Un dato con fuente:** abre un issue con la plantilla *Aportar un dato*.
- **Un error o una mejora:** abre un issue o un pull request. Ver [CONTRIBUTING.md](CONTRIBUTING.md).

Lo que más falta: el precio que paga la central por kilo de cereza, su regla de precio (por muestra o uniforme), si reliquida y cuánto, qué parte del costo de beneficio es secado, el flete por kilo de cereza en vías terciarias y los días de secado según la tecnología.

## Límites

Compara valores esperados para una carga aislada. Supone que el caficultor fija el precio por carga al recolectar y despulpar; el riesgo de bolsa de quien no fija y el de no entregar de quien fija quedan fuera. No incluye las inversiones en maquinaria ni en tiempo de ningún actor, la mano de obra familiar no pagada, ni externalidades como la contaminación difusa de las aguas mieles. La lista completa está en la página.

Elaboración: Emilio José Bonnet. Las fuentes y advertencias completas están en la página.

Licencia: [CC BY-NC 4.0](LICENSE) para la visualización, los textos, el modelo y los cálculos (uso no comercial con atribución; usos comerciales requieren autorización). Los datos de origen se rigen por los términos de cada fuente.
