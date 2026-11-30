# Notas para presentar · Vigía Jalisco · Presentación final

## 1. Vigía Jalisco

Somos Brigada Binaria y presentamos Vigía Jalisco. En diez minutos vamos a contar el problema, las estrategias que implementamos en sus dos etapas, cómo las medimos con los mismos casos de prueba, los resultados y qué conviene usar según esos resultados. Al final mostramos la página pública con todas las evidencias.

## 2. De puntos sueltos a una decisión, en dos etapas

El Sistema de Información de Incendios para la Gestión de Recursos, llamado FIRMS, de la Administración Nacional de Aeronáutica y el Espacio de Estados Unidos, la NASA, publica puntos de calor: en dos años hubo casi 45 mil en Jalisco, y la Comisión Nacional Forestal registró 1,869 incendios. Casi todo pasa de marzo a junio, así que hay días con muchos incendios a la vez. El problema es que quien coordina recibe puntos sueltos. Lo resolvemos en dos etapas: primero identificar los incendios y su gravedad en todo el estado, y después, en la región piloto de La Primavera y Guadalajara, decidir cuántas brigadas mandar a cada uno. Esa segunda parte es un problema de asignación, y ahí comparamos tres estrategias.

## 3. Agrupar con DBSCAN y clasificar con reglas

El algoritmo base tiene dos piezas. DBSCAN agrupa los puntos cercanos en espacio y tiempo: el tiempo se convierte en metros, una hora vale 20.8 metros, y así mide una sola distancia. Con min_samples igual a uno, un incendio es una cadena de vecinos. Usa un árbol para encontrar vecinos, así que cuesta n log n más el número de parejas cercanas; el peor caso es n cuadrada. Después, reglas: si es forestal y se vio en dos pasadas o más, es real; el nivel sale de sumar puntos. Cuesta lineal. Lo medimos con los datos reales: al duplicar, las reglas tardan el doble y DBSCAN 2.3 veces, cerca de n log n.

## 4. Ajustada con 2024, probada con 2025

¿Qué tan bien clasifica? Las reglas se ajustaron solo con 2024 y se midieron con 2025, un año que nunca vieron. Las comparamos con dos referencias: adivinar siempre medio, que acierta el 27 por ciento, y una que solo cuenta puntos de calor. Contar puntos acierta un poco más el nivel exacto, pero las reglas quedan más veces a un nivel o menos, 93 por ciento, y sobre todo casi nunca llaman bajo a un incendio crítico: 2 de 47 contra 7. Ese es el error más caro. Lo más difícil es decidir si es real: de cada tres que llamamos reales, uno coincide con la Comisión Nacional Forestal, en parte porque la Comisión Nacional Forestal no registra todo.

## 5. Minutos de cada base a cada incendio

Para repartir brigadas primero hay que saber cuánto tarda cada base en llegar a cada incendio, y eso lo resuelve el algoritmo de Dijkstra. Bajamos la red de caminos del proyecto colaborativo OpenStreetMap y la tratamos como un grafo: los cruces son nodos, y cada tramo de calle es una arista que pesa los segundos que toma recorrerlo según su velocidad. Dijkstra parte de una base, avanza siempre al cruce pendiente más cercano y actualiza la distancia de sus vecinos; con una sola corrida obtiene el camino más rápido a todos los cruces. Por eso basta con seis corridas, una por base. Su costo es V más A por logaritmo de V. Esos minutos son los que usan las tres estrategias, y el trazo es lo que se dibuja en el mapa del plan de ataque. Aquí se ve el 2 de mayo de 2024 con el método húngaro: cada línea azul es una ruta por camino, la parte punteada va del último cruce de caminos al incendio, y los dos incendios del norte se quedaron sin brigada porque no alcanzaron. Todo esto se calcula una vez en Python; el navegador solo lo lee.

## 6. Repartir pocas brigadas entre varios incendios a la vez

Con esos minutos, la etapa dos es un problema de asignación. Tenemos los incendios reales con su nivel, quince brigadas en seis bases hipotéticas y los minutos de cada base a cada incendio que acaba de calcular Dijkstra. Cada nivel pide de una a cuatro brigadas y pesa el doble que el anterior: llegar tarde a un crítico cuesta ocho veces más que a uno bajo. Con eso definimos el costo de un plan: minutos por peso de cada brigada enviada, más un castigo grande por cada brigada pedida que no se manda. Así ningún plan gana por mandar menos.

## 7. La más cercana, voraz y húngaro

Comparamos tres estrategias con los mismos datos y el mismo formato de salida. La más cercana es la referencia ingenua: una brigada por incendio, la más cercana en línea recta. La voraz atiende primero a los más graves y cada uno toma las brigadas que llegan antes; es rápida pero nunca corrige una decisión. El húngaro arma una tabla de costos, brigadas contra lugares por cubrir, y encuentra el reparto de costo mínimo; es exacto. No usamos búsqueda exhaustiva ni retroceso porque dan el mismo óptimo en tiempo exponencial, ni programación dinámica porque el problema no se parte en etapas independientes.

## 8. 130 casos de prueba y cinco métricas

Para comparar de forma justa, las tres estrategias reciben exactamente los mismos casos. Son cuarenta días reales con dos a seis incendios a la vez en la región piloto, y noventa escenarios más grandes que juntan incendios reales de distintos días, con sus tiempos reales, para ver qué pasa cuando no alcanzan las brigadas. Para el tiempo de cálculo usamos escenarios de cinco a 320 incendios. Medimos cinco cosas: el costo del plan, qué parte de lo pedido se manda, cuántos incendios reciben al menos una brigada, cuánto tarda la primera brigada en llegar a los graves y cuántos graves se atienden en treinta minutos o menos. Todo se repite con un script.

## 9. El húngaro nunca pierde; el voraz queda muy cerca

Los resultados de calidad. Caso por caso, el húngaro nunca tiene más costo que las otras dos: es mejor que el voraz en 95 de 130 casos y empata en los demás, y una prueba automática lo comprueba cada vez. En los días reales, voraz y húngaro mandan casi todo lo pedido, mientras que la más cercana manda menos de la mitad porque da una sola brigada por incendio. Y el húngaro llega antes a los incendios graves en todos los grupos. La única métrica donde la más cercana sale mejor es incendios con al menos una brigada, justamente porque reparte de a una sin mirar la gravedad.

## 10. El óptimo cuesta más, pero sigue siendo instantáneo

¿Y el tiempo? Medimos las tres con escenarios de cinco a 320 incendios. Al duplicar el tamaño, la más cercana y la voraz tardan cuatro veces más, crecimiento cuadrático, y el húngaro cinco veces, n a la 2.3: crece más rápido, como se espera de un algoritmo cúbico. Pero con 320 incendios a la vez tarda 0.4 segundos, y un día real tiene como mucho seis incendios, así que en la práctica responde en menos de un milisegundo. El costo extra del óptimo no se nota.

## 11. Qué conviene usar, y cuándo

Entonces, qué conviene. Para identificar, DBSCAN y reglas: es rápido y explica cada decisión. Para repartir, el húngaro: es óptimo, nunca pierde y su tiempo no es problema. El voraz es un buen respaldo: manda lo mismo y queda a lo más 1.1 por ciento del óptimo, y es el más fácil de explicar. La más cercana no conviene. Y una lección importante: cuando faltan brigadas, el límite son los recursos, no el algoritmo. El húngaro concentra brigadas en los graves; si la política fuera que ningún incendio quede solo, lo que cambia es el costo que se minimiza, no el método.

## 12. Todo está en la página pública y en el repositorio

Todo lo que mostramos está en la página pública, sin iniciar sesión: el mapa de incendios, el plan de ataque con las tres estrategias, la prueba de la clasificación y la página de resultados, con la metodología, las tablas, las gráficas, los enlaces y el historial de cambios. El repositorio tiene el código, los datos procesados y la bitácora. Y hay cuatro pruebas automáticas que pasan: el agrupamiento, las reglas, el reparto calculado a mano y la evaluación. Si da tiempo, abrimos el plan de ataque con el 2 de mayo de 2024 y el método húngaro: da los mismos números que el script de Python.

## 13. Lo que aprendimos

Para cerrar, tres aprendizajes. Primero, medir antes de elegir: con los mismos casos de prueba y un costo bien definido, decidir qué algoritmo conviene deja de ser opinión. Segundo, el óptimo no siempre es caro: el húngaro es cúbico, pero con los incendios reales responde al instante. Y tercero, los datos tienen límites, y hay que decirlos: la Comisión Nacional Forestal no registra todos los incendios, las bases de brigadas son supuestas y todavía no usamos el clima. La herramienta recomienda; no sustituye a los sistemas oficiales. Gracias.
