# Glosario: Simulación e Inversión en Muografía

Definiciones en lenguaje simple para el expositor. Cuando aparezca alguno de estos
términos en la presentación, este glosario explica qué significa físicamente.

---

## Conceptos básicos del detector

**muografía**
Técnica de imagen que usa muones cósmicos (partículas que llegan del espacio
y atraviesan la materia) para "ver" el interior de estructuras densas:
volcanes, minas, pirámides. Funciona porque los muones se absorben más
en material denso que en oquedades.

**hodoscopio**
Detector que registra el paso de partículas y reconstruye su trayectoria.
En esta tesis: dos estaciones de barras centelladoras MPPC dispuestas
de forma intercalada. Cada coincidencia entre una barra X y una barra Y
define un "píxel lógico".

**MPPC / SiPM**
Multi-Pixel Photon Counter / Silicon Photomultiplier.
Es el sensor de fotones: convierte la luz producida en la barra centelleadora
en una señal eléctrica medible. Muy compacto, funciona a bajos voltajes.

**barra centelleadora**
Plástico que emite luz (fotones) cuando una partícula cargada lo atraviesa.
La luz viaja por una fibra WLS (wavelength-shifting fiber) hasta el SiPM.
Las barras miden 75 mm × 3 mm × 1 mm en este diseño.

**canal X / canal Y**
Las barras están orientadas en dos direcciones perpendiculares (X e Y)
para reconstruir la posición en 2D. Con 16 barras X y 16 barras Y
se tienen 256 píxeles lógicos posibles (16 × 16).

**píxel lógico 16×16**
Intersección virtual de una barra X con una barra Y. Hay 256 en total.
Cada píxel corresponde a una posición aproximada dentro del área activa.

---

## Conceptos de geometría y aceptancia

**aceptancia**
Fracción de los muones incidentes que el detector puede registrar.
Depende del ángulo sólido cubierto por el par de estaciones y del área activa.
En esta tesis: se usa T (adimensional) y Ω (en sr).

**ángulo sólido Ω [sr]**
Cuánto "cielo" ve un par de píxeles (uno en cada estación).
A campo lejano (D grande): Ω ∝ d²/D² donde d es el ancho de la barra y D
es la separación entre estaciones. Unidad: sterradian [sr].

**peso T (adimensional)**
T = Ω / 1 sr. Es el ángulo sólido normalizado. Se usa como peso por fila
en la matriz F. No incluye el área de la barra; es solo la fracción geométrica.

**trayectoria / rayo**
Línea recta que une un píxel de la estación 1 con un píxel de la estación 2.
Representa el camino probable de un muón. Cada par de píxeles define
una trayectoria con una dirección angular.

---

## Conceptos del modelo directo (forward model)

**vóxel**
"Píxel volumétrico": la celda mínima del volumen 3D que queremos reconstruir.
Si el volumen tiene 10×10×10 vóxeles, hay 1000 celdas con densidad propia.

**matriz F [cm]**
La matriz geométrica del sistema. Tiene una fila por trayectoria y una columna
por vóxel. El elemento F_ij es la longitud [cm] que recorre el rayo i dentro
del vóxel j. Si el rayo no cruza ese vóxel, F_ij = 0. Por eso F es dispersa
(sparse): la mayoría de entradas son cero.

**opacidad γ [g/cm²]**
Cuánta materia (en g/cm²) atravesó un muón a lo largo de su trayectoria.
Es la materia integrada: γ = Σ_j F_ij × ρ_j, o en forma matricial γ = F·ρ.
Se mide indirectamente a través de la atenuación del flujo de muones.

**densidad ρ [g/cm³]**
La densidad de masa en cada vóxel. Es lo que queremos reconstruir.
Para roca estándar: ρ ≈ 2.7 g/cm³. Para una oquedad: ρ ≈ 0.

**modelo directo**
La relación γ = F·ρ: dado que conocemos F (geometría del detector)
y ρ (densidad del terreno), podemos predecir las opacidades γ observadas.
"Directo" porque va de densidad → opacidad (el sentido fácil de calcular).

---

## Conceptos de inversión (MAP)

**prior ρ₀ [g/cm³]**
Lo que sabemos (o suponemos) de la densidad antes de ver los datos del detector.
En el escenario de tesis: ρ₀ = 2.7 g/cm³ (roca homogénea).
Si no hubiera datos, la mejor estimación sería simplemente ρ₀.

**regularización**
Mecanismo matemático que impide que la solución se vuelva inestable
cuando hay poco datos o cuando el problema está mal condicionado.
En MAP con Tikhonov: penaliza alejarse del prior. Sin regularización,
la inversión puede producir densidades sin sentido físico.

**λ (lambda)**
Parámetro de regularización (adimensional). Controla cuánto pesa el prior
respecto a los datos:
- λ grande → solución muy cercana a ρ₀ (dominan el prior).
- λ pequeño → solución determinada principalmente por los datos.
- λ = 0.1 en el escenario de tesis (seleccionado automáticamente por curva-L).

**MAP (Maximum A Posteriori)**
Método de estimación: busca el valor de ρ que maximiza la probabilidad
posterior p(ρ|datos) = p(datos|ρ) × p(ρ). Equivalente a minimizar la función
de costo (χ² de datos + penalización del prior). Produce un único estimador
puntual ρ̂ — no una distribución de probabilidad completa.
**Importante:** en esta tesis MAP es un estimador puntual, no una inversión
bayesiana completa (que daría la distribución posterior entera).

**Tikhonov**
Tipo de regularización: penaliza ∥R(ρ − ρ₀)∥² con R = I (identidad simple).
Equivale a penalizar vóxeles que se alejan del prior de forma independiente
(sin correlaciones espaciales entre vóxeles vecinos).

**matriz Wγ**
Matriz diagonal de pesos de confianza para cada opacidad observada.
En el caso Poisson: W_ii = 1/Var(γ_i). Pares con mayor estadística
pesan más en la inversión.

---

## Métricas de diagnóstico

**CRF (Contrast Recovery Fraction)**
Fracción de recuperación del contraste: cuánto del contraste verdadero
(diferencia de densidad entre la cavidad y la roca) recupera la inversión.
CRF = 1 significa recuperación perfecta. CRF = 3.2% (en el smoke test)
significa que la inversión apenas detecta la anomalía. Causa: baja cobertura.

**CNR (Contrast-to-Noise Ratio)**
Cociente entre el contraste recuperado y el ruido de la reconstrucción.
Similar al concepto en imágenes médicas. No se discute explícitamente
en el deck actual.

**smoke test**
Prueba de integración básica: verificar que el pipeline corre de extremo a
extremo con datos sintéticos controlados. No es una validación de campo.
En esta tesis: genera datos sintéticos con γ = F·ρ_true + ruido, los invierte
con MAP, y compara ρ_reco con ρ_true.

**posterior covariance (covarianza posterior)**
La incertidumbre en la estimación ρ̂, expresada como una matriz de covarianza.
Dice cuánto puede variar la densidad en cada vóxel dado el ruido de los datos.
En esta tesis: no está calculada como resultado cerrado. Es trabajo futuro.

**voxel-level precision (precisión a nivel de vóxel)**
La incertidumbre individual de la densidad reconstruida en cada celda del volumen.
Derivaría de la diagonal de la covarianza posterior. Queda como trabajo futuro.

**benchmark sintético**
Escenario de simulación con parámetros fijos y conocidos para evaluar el pipeline.
En esta tesis: cavidad de 2 m en roca de 2.7 g/cm³, D = 150 mm, 30 días.
El benchmark no es una medición real; es un punto de referencia de diseño.
