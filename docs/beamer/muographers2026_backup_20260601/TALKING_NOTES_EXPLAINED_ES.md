# Guía Narrativa para el Expositor
## Muographers 2026 — Caracterización de un detector compacto 16×16 de barras centelladoras

> Escrita para alguien que está cansado y necesita entender el relato desde cero.
> Sin tono grandilocuente. Simple, honesto, defendible.

---

## 1. Mensaje central de la charla

Esta charla **no** es una charla de inversión. Es una charla de **caracterización
del detector** con un roadmap de análisis honesto hacia muografía de corto alcance.

En una sola frase:

> "Tenemos un detector con herencia experimental real del CERN, hemos
> caracterizado su geometría con simulación, y hemos construido un pipeline
> de análisis que corre de extremo a extremo — aunque la validación completa
> de la inversión sigue siendo trabajo futuro."

Si alguien intenta convertirla en una charla de inversión, redirige amablemente
hacia el detector y la caracterización.

---

## 2. Narrativa en 5 pasos

### Paso 1 — NA64 entrega una base experimental controlada
El equipo chileno construyó HOD2 (Hod2018) para rastrear el haz de electrones
de 100 GeV en el experimento NA64 del CERN. Ese detector compacto de barras
centelladoras con MPPC produjo datos reales bajo condiciones controladas:
- Eficiencia de sistema: 99.28% (run 3661)
- 32 canales activos (16X + 16Y)
- Mapa 2D de impacto del haz

Esos datos son la primera capa de evidencia: la tecnología funciona.

### Paso 2 — El detector compacto motiva estudiar la geometría
El mismo concepto de diseño — barras intercaladas, MPPC, compacidad —
se adapta a muografía de corto alcance. La compacidad no es una elección
arbitraria: es la restricción del entorno (sondajes, galerías mineras).

Pero un detector compacto tiene poca aceptancia. Por eso la geometría importa:
la separación D entre estaciones, las inclinaciones, los desplazamientos laterales.
Todo eso afecta cuántos muones se registran y con qué precisión angular.

### Paso 3 — La geometría define aceptancia y sensibilidad
Con simulación calculamos:
- **T(θ,φ)**: aceptancia adimensional por par de píxeles
- **Ω(θ,φ)**: ángulo sólido [sr] del par detector-detector
- **∂Ω/∂ξᵢ**: cómo cambia Ω ante cada perturbación mecánica

Eso nos da el presupuesto de tolerancias de primer orden y el benchmark
de sensibilidad: 19.5 m a 5σ para una cavidad de 2 m en 30 días.

### Paso 4 — El modelo directo conecta densidad con opacidad
La relación γ = F·ρ dice:
- ρ [g/cm³] es la densidad en cada vóxel (lo que queremos)
- F [cm] es la matriz geométrica (la construimos con DDA)
- γ [g/cm²] es la opacidad de cada rayo (lo que el detector mide indirectamente)

El operador DDA construye F de forma eficiente: 138× más rápido que el método
de referencia. Esto permite estudios de geometría perturbada.

### Paso 5 — La inversión existe como prototipo, validación completa en curso
Tenemos un smoke test de inversión MAP que corre de extremo a extremo.
El resultado actual: CRF = 3.2% (la cavidad apenas se distingue).
¿Por qué tan bajo? Porque solo el 6.7% de los vóxeles está cubierto por algún rayo.

El mensaje honesto:
- El pipeline existe.
- El resultado es un diagnóstico de partida, no un resultado de campo.
- La validación completa (grilla compartida, covarianza posterior) es el paso siguiente.

---

## 3. Versión corta — 30 segundos

"Esta charla tiene dos capas. La primera: resultados experimentales reales
del detector HOD2 en NA64, incluyendo eficiencia de 99.28%.
La segunda: geometría, aceptancia y un pipeline de inversión MAP prototipo
que demuestra que el análisis de extremo a extremo es posible.
La validación completa de la inversión, incluyendo incertidumbre de densidad,
sigue en curso. Esto es caracterización del detector con un roadmap honesto."

---

## 4. Versión media — 2 minutos

"El detector HOD2 fue construido por el equipo chileno para rastrear el haz
de electrones de 100 GeV en NA64, en el CERN. Bajo esas condiciones controladas
obtuvo una eficiencia de sistema del 99.28%, con 32 canales activos y un mapa 2D
del perfil de impacto del haz.

El mismo concepto de diseño — barras centelladoras intercaladas con MPPC —
se adapta a muografía de corto alcance. La compacidad del instrumento
(área activa de ~33×33 mm²) lo hace apto para sondajes y galerías,
pero obliga a caracterizar bien la geometría: la separación entre estaciones,
las tolerancias mecánicas de ensamblaje, las derivadas de la aceptancia.

Con simulación trazamos esas dependencias y construimos el operador directo F,
que traduce una distribución de densidad 3D en las opacidades que el detector
vería. La relación es simple: γ = F·ρ, donde F_ij es la longitud que recorre
el rayo i dentro del vóxel j.

La inversión MAP usa esa relación para hacer el camino inverso: a partir de las
opacidades observadas, estima la densidad 3D. El prior es roca homogénea de
2.7 g/cm³ y λ controla cuánto nos alejamos de él.

El resultado actual del smoke test tiene un CRF de 3.2% — honestamente bajo,
porque solo el 6.7% de los vóxeles tiene algún rayo. Es el punto de partida.
El pipeline corre de extremo a extremo; la validación completa de la inversión,
incluyendo covarianza posterior y grilla compartida, queda como trabajo futuro."

---

## 5. Versión extendida — 5 minutos

"Quiero contarles sobre un detector compacto de barras centelladoras con lectura MPPC,
desarrollado en la Universidad de La Serena con herencia directa del experimento NA64 del CERN.

**La base experimental.** El experimento NA64 busca mediadores del sector oscuro usando
un haz de electrones de 100 GeV en el SPS del CERN. Para rastrear ese haz, el equipo
chileno construyó el hodoscopio HOD2 (Hod2018): 16 barras en X y 16 en Y, con SiPM
y fibras WLS. Sus datos del run 3661 muestran una eficiencia de sistema del 99.28%
relativa al trigger S2, con 32 canales activos y un mapa 2D del impacto del haz centrado
en la posición (16.8, 15.3) mm. Esto no es eficiencia de muones cósmicos — es validación
de la tecnología bajo condiciones controladas, y eso ya es valioso.

**El contexto de muografía.** La misma tecnología se adapta a muografía de corto alcance:
cavidades, venas, rellenos en entornos mineros. La restricción clave es la compacidad.
En un sondaje no caben detectores grandes, así que usamos dos estaciones de 16×16 píxeles
separadas por D = 150 mm. Eso da una resolución angular de ~20 mrad y una aceptancia
que cae como 1/D².

**El modelo de tolerancias.** Pequeñas imperfecciones en el ensamblaje — una separación
ligeramente distinta de 150 mm, una inclinación de 5 mrad — se propagan en la aceptancia Ω.
Calculamos las derivadas parciales ∂Ω/∂ξᵢ para cada fuente y sumamos en cuadratura.
Los mapas de derivada muestran que D afecta uniformemente a todos los pares, mientras que
la inclinación en x produce un patrón rayado por el brazo de palanca.

**El operador directo.** La relación γ = F·ρ conecta la densidad del terreno con la opacidad
que mide el detector. La matriz F tiene una fila por trayectoria y una columna por vóxel;
el elemento F_ij es la longitud [cm] que recorre el rayo i dentro del vóxel j. Construimos F
con el algoritmo DDA: 138 veces más rápido que el método de referencia en Python.
Para una grilla de 48000 vóxeles y 256 trayectorias, el tiempo es 1.19 segundos.

**La inversión MAP.** Con F y las opacidades medidas, la inversión MAP estima la densidad
minimizando (γ - F·ρ)ᵀ Wγ (γ - F·ρ) + λ (ρ - ρ₀)ᵀ R (ρ - ρ₀). El prior es roca
estándar ρ₀ = 2.7 g/cm³; R = I es regularización Tikhonov simple; λ = 0.1 se selecciona
automáticamente por curva-L. MAP aquí es un estimador puntual — el máximo de la posterior —
no una inversión bayesiana completa.

**El smoke test.** El resultado actual: CRF = 3.2%. Eso significa que la cavidad sintética
de densidad cero apenas se distingue de la roca circundante en la imagen reconstruida.
La razón es directa: con 500 trayectorias solo el 6.7% de los vóxeles tiene algún rayo.
El objetivo del smoke test no es recuperar la cavidad con fidelidad; es demostrar que
el pipeline corre de extremo a extremo. Eso lo logra.

**El roadmap.** Lo que sigue: alinear F y ρ̂ en una grilla compartida, propagar la covarianza
posterior como resultado cerrado, reemplazar los estimados de tolerancia con mediciones reales
del ensamblaje, y medir la eficiencia con muones cósmicos. Esa es la hoja de ruta."

---

## 6. Notas slide a slide

### Título
Mensaje: detector compacto, herencia NA64, caracterización, muografía de corto alcance.
No empieces diciendo "esta es una charla de inversión".

### Herencia experimental de NA64
- HOD2 fue construido por el equipo chileno para rastrear el haz de electrones.
- Sus datos son reales y trazables.
- No extrapoles la eficiencia de haz a muones cósmicos.

### Eficiencia 99.28%
- Resultado cerrado: beam-test, run 3661, trigger S2.
- No es eficiencia de muones cósmicos.
- Si preguntan: "La medición cósmica dedicada está planificada."

### Mapa 2D de hits
- La dispersión de 5 mm es el tamaño del haz, no la resolución del detector.
- La grilla visible es el algoritmo de vecino más cercano, no la granularidad real.

### Geometría del hodoscopio
- D = 150 mm es el escenario base, no el óptimo.
- d/D ≈ 20 mrad de resolución angular.
- Más D → mejor ángulo, menos muones.

### Entradas de simulación
- Son estimados de ingeniería, no mediciones del prototipo.
- Reemplazarlos con metrología real es trabajo de seguimiento.

### Aceptancia T y Ω
- T = Ω/1 sr es adimensional.
- Ω [sr] cae como 1/D².
- No cites valores absolutos de Ω central (no están en los artefactos trazables).

### Formalismo de tolerancias
- Suma cuadrática de (∂Ω/∂ξ × σ_ξ)².
- Asume tolerancias independientes.

### Mapas de derivada
- ∂Ω/∂D: uniforme (afecta a todos los pares por igual).
- ∂Ω/∂α_x: rayado (brazo de palanca en y).
- Desplazamiento lateral: casi cancela por simetría.

### Operador directo DDA (matriz F)
- F_ij = longitud [cm] del rayo i en el vóxel j.
- γ = F·ρ: opacidad = suma de (densidad × longitud) para cada vóxel cruzado.
- Dispersa: la mayoría de entradas son cero.
- 138× más rápido que referencia Python.

### MAP inversion workflow (SLIDE MÁS IMPORTANTE)
Ver sección "¿Qué estamos invirtiendo realmente?" más abajo.

### Smoke test
- CRF = 3.2% es honesto: el pipeline corre, la cavidad no se recupera aún.
- 6.7% de cobertura = resultado esperado para este benchmark.
- No es un resultado de campo.

### Sensibilidad a 5σ (19.5 m)
- Benchmark de diseño, no medición.
- Escenario específico: cavidad 2 m, roca 2.7 g/cm³, 30 días, D = 150 mm.
- Cambiar cualquier parámetro cambia el número.

### Roadmap de reconstrucción
- Pipeline existe.
- Grilla compartida y covarianza posterior: trabajo futuro.

### Estado actual de la caracterización
- Columna izquierda: resultados cerrados (experimental + simulación).
- Columna derecha: plan de trabajo, no lista de fracasos.

### Mensajes principales
- Base experimental NA64: real.
- Pipeline de análisis: corre.
- Validación completa de la inversión: trabajo futuro.

---

## 7. ¿Qué estamos invirtiendo realmente?

Esta sección responde la pregunta más confusa de toda la charla.

### Lo que NO estamos invirtiendo
- No se invierten los muones individuales.
- No se invierte directamente la imagen del detector (el histograma de hits).

### Lo que SÍ estamos reconstruyendo
Queremos obtener una distribución de densidad 3D: ρ(x, y, z).
Es decir, saber cuánto pesa cada pedacito del terreno.

### Cómo los muones entregan información
Los muones atraviesan la materia. La cantidad de materia que atraviesan
se resume como **opacidad γ** [g/cm²]: materia integrada a lo largo del rayo.

Una oquedad tiene γ baja (poco material). Roca densa tiene γ alta.
El detector no mide γ directamente; mide cuántos muones llegan (flujo),
y de la diferencia respecto al flujo esperado infiere γ.

### La matriz F como traductor
F traduce una distribución de densidad 3D en las opacidades esperadas.
Cada fila de F corresponde a una trayectoria (rayo).
Cada columna de F corresponde a un vóxel.
F_ij = longitud [cm] del rayo i dentro del vóxel j.

Si el vóxel j tiene densidad ρ_j, ese vóxel contribuye F_ij × ρ_j [g/cm²]
a la opacidad del rayo i.
Sumando sobre todos los vóxeles: γ_i = Σ_j F_ij × ρ_j = (F·ρ)_i.

### La inversión: el camino de vuelta
La inversión hace el camino inverso: desde γ (observado) hacia ρ (desconocido).
El problema es **subdeterminado**: hay más vóxeles que rayos útiles.
Por eso se necesita el prior ρ₀ (roca estándar) y la regularización λ.

MAP resuelve: ρ̂ = argmin [(γ - F·ρ)ᵀ Wγ (γ - F·ρ) + λ (ρ - ρ₀)ᵀ R (ρ - ρ₀)]

En palabras simples: "encuentra la densidad que mejor explica las opacidades
observadas, sin alejarte demasiado de roca estándar."

### Por qué el resultado actual es un prototipo
Con 500 trayectorias en una grilla de miles de vóxeles:
- Solo el 6.7% de los vóxeles tiene al menos un rayo cruzando.
- La mayoría de los vóxeles están "ciegos" para la inversión.
- El prior domina en esos vóxeles → la reconstrucción es roca estándar.
- Resultado: CRF = 3.2%. La cavidad apenas se distingue.

Esto no es un fracaso del método. Es el punto de partida honesto cuando
la cobertura es baja. Más rayos → mejor CRF.

---

## 8. Cómo defender las limitaciones

### Si preguntan por qué el CRF es tan bajo
"Porque este benchmark tiene cobertura muy limitada: 500 trayectorias cubren
solo el 6.7% de los vóxeles. El objetivo del smoke test es demostrar que el
pipeline corre de extremo a extremo, no afirmar que la cavidad ya se
reconstruye con alta fidelidad."

### Si preguntan si ya hay incertidumbre de densidad
"Aún no como resultado cerrado. La propagación de covarianza posterior en
una grilla compartida queda como trabajo futuro. Tenemos la estructura del
pipeline, no el resultado final."

### Si preguntan si la eficiencia 99.28% aplica a muones cósmicos
"No. Es eficiencia de sistema en beam-test NA64 con electrones de 100 GeV
y trigger S2. La medición cósmica dedicada para la configuración final de
muografía sigue pendiente."

### Si preguntan qué aporta la simulación entonces
"Permite cuantificar geometría, aceptancia, sensibilidad esperada y los límites
del diseño antes de una validación de campo. Es el fundamento del análisis,
no un resultado en sí mismo."

### Si preguntan si el detector está listo para ir al campo
"Todavía no. Quedan la caracterización SiPM (bench), la eficiencia cósmica,
la resolución espacial y temporal, la metrología del ensamblaje, y la
validación compartida de la reconstrucción."

### Si preguntan si es una charla de inversión
"Es una charla de caracterización del detector con un roadmap de análisis.
La inversión aparece como diagnóstico de que el pipeline existe — no como
el resultado central."

### Si preguntan por múltiple scattering
"No está incluido en el modelo directo actual. Es una limitación conocida
de este prototipo y está en la lista de seguimiento."

### Si preguntan si MAP es lo mismo que Bayes completo
"MAP es la estimación puntual: el máximo de la distribución posterior.
Bayes completo daría toda la distribución de probabilidad, incluyendo la
incertidumbre. En esta tesis usamos MAP como estimador puntual; la
distribución posterior completa queda como trabajo futuro."

---

## 9. Cosas que NO debo decir

- ~~"La inversión recupera la cavidad."~~ → solo el 3.2% del contraste
- ~~"La eficiencia es 99.28% para muones."~~ → es eficiencia de beam-test
- ~~"La incertidumbre de densidad está calculada."~~ → es trabajo futuro
- ~~"Este es el mismo detector que NA64."~~ → es la misma línea tecnológica
- ~~"19.5 m es el alcance medido."~~ → es un benchmark de simulación
- ~~"La inversión está validada."~~ → es un smoke test prototipo
- ~~"Los valores de tolerancia son medidas del detector real."~~ → son estimados de ingeniería
- ~~"La posterior covariance está cerrada."~~ → es trabajo futuro
- ~~"La resolución es 5 mm."~~ → eso es el tamaño del haz, no la resolución del detector

---

## 10. Un diagrama mental de la charla

```
NA64 beam data (experimental)
        │
        ▼
HOD2 efficiency 99.28%
Channel maps, 2D hit map
        │
        ▼ (misma tecnología)
Compact 16×16 hodoscope design
        │
        ▼ (simulación)
Acceptance: T(θ,φ), Ω(D)
Tolerance derivatives ∂Ω/∂ξᵢ
        │
        ▼
Forward operator F (DDA)
γ = F·ρ
        │
        ▼
MAP inversion prototype
CRF=3.2% (smoke test, baja cobertura)
        │
        ▼ (work in progress)
Shared grid + posterior covariance
Field validation
```

La presentación sigue exactamente ese orden, de arriba hacia abajo.
Cada paso se apoya en el anterior.
El último paso (field validation) no está en la presentación porque aún no ocurre.
