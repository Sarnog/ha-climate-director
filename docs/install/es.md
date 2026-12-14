# Climate Director — Guía de instalación (Español)

[![Invítame a un café en Ko-fi](https://img.shields.io/badge/Ko--fi-Invítame%20a%20un%20café-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Patrocinar en GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)

Esta guía explica paso a paso cómo instalar y configurar Climate Director.
Sigue los pasos de arriba abajo; cada paso se apoya en el anterior.

## Contenido

- [Qué es Climate Director](#qué-es-climate-director)
- [Qué necesitas](#qué-necesitas)
- [Paso 1 — Instalar](#paso-1--instalar)
- [Paso 2 — Añadir la integración](#paso-2--añadir-la-integración)
- [El menú principal](#el-menú-principal)
- [Paso 3 — Ajustes generales](#paso-3--ajustes-generales)
- [Paso 4 — Zonas](#paso-4--zonas)
- [Paso 5 — Fuentes](#paso-5--fuentes)
- [Paso 6 — Circuitos de climatización](#paso-6--circuitos-de-climatización)
- [Paso 7 — Fuentes de calor compartidas](#paso-7--fuentes-de-calor-compartidas)
- [Paso 8 — Grupos exclusivos](#paso-8--grupos-exclusivos)
- [Paso 9 — Franjas de silencio](#paso-9--franjas-de-silencio)
- [Paso 10 — Residentes](#paso-10--residentes)
- [Paso 11 — Puertas y ventanas](#paso-11--puertas-y-ventanas)
- [Paso 12 — Guardar y cerrar](#paso-12--guardar-y-cerrar)
- [Qué obtienes en Home Assistant](#qué-obtienes-en-home-assistant)
- [Los interruptores y botones](#los-interruptores-y-botones)
- [Acciones](#acciones)
- [Ajustar la temperatura deseada](#ajustar-la-temperatura-deseada)
- [Preacondicionamiento](#preacondicionamiento)
- [Una anulación con duración](#una-anulación-con-duración)
- [Ver una anulación con duración en el panel](#ver-una-anulación-con-duración-en-el-panel)
- [Tomar el mando](#tomar-el-mando)
- [Evaluar una prueba en modo sombra](#evaluar-una-prueba-en-modo-sombra)
- [Blueprints y notificaciones](#blueprints-y-notificaciones)
- [Resolver problemas](#resolver-problemas)
- [Limitaciones conocidas](#limitaciones-conocidas)
- [Casos de uso](#casos-de-uso)
- [Glosario de la interfaz](#glosario-de-la-interfaz)
- [Idiomas](#idiomas)
## Qué es Climate Director

Climate Director es una integración de Home Assistant que gobierna aparatos de
climatización existentes. No posee hardware propio: dirige las entidades
`climate` que ya tienes — una caldera de gas, una bomba de calor, aires
acondicionados. En cada momento calcula un estado final coherente para toda la
casa y lo convierte en llamadas de servicio.

**El modo sombra está activado por defecto.** La integración calcula entonces
cada decisión y muestra lo que habría hecho, pero no gobierna nada. Así puedes
dejarla funcionar durante semanas junto a tus automatizaciones existentes y
cambiar solo cuando confíes en ella.

Tres conceptos forman la base:

| Concepto | Significado |
|---|---|
| **Zona** | Una habitación. Describe *lo que quieres*: temperatura objetivo, cuándo puede empezar a calentar o enfriar y en qué estación. |
| **Fuente** | Un aparato capaz de servir a una zona, con una función (calentar, enfriar o ambas), un orden de preferencia y una franja de temperatura exterior. |
| **Circuito de aire acondicionado** | Una unidad exterior y las unidades interiores que cuelgan de ella. Describe *qué es técnicamente posible a la vez*. |

La regla de oro para una unidad exterior compartida: todas las unidades
interiores de un circuito llevan la misma función — calentar, enfriar, apagado
o solo ventilar. Dos unidades interiores en una misma unidad exterior no pueden
tener una calentando mientras la otra enfría. Climate Director sabe qué
unidades van juntas y resuelve ese conflicto por ti.

## Qué necesitas

| Entidad | Obligatoria | Para qué |
|---|---|---|
| Una `climate.*` por zona | **sí** | sin aparato no hay nada que gobernar |
| Un sensor de temperatura por zona | **sí** | sin medición, la integración no distingue demasiado frío de demasiado calor; una `climate.*` con `current_temperature` sirve |
| `sensor.*` o `weather.*` temperatura exterior | no | solo para poner límites por temperatura exterior — gas por debajo de 3 °C, bomba de calor por encima, por ejemplo |
| `weather.*` o `sensor.*` precipitación | no | solo si las precipitaciones pueden levantar el límite de «abrir una ventana» |
| `person.*` o `device_tracker.*` por residente | sí, en cuanto configures residentes | si no, ese residente nunca puede estar en casa |
| Un sensor de sueño por residente | no | sin él, nadie cuenta nunca como dormido |
| `binary_sensor.*` presencia por zona | solo si una zona funciona por *la habitación en sí* | entonces es la única barrera de la zona |
| `binary_sensor.*`, `cover.*` o `sensor.*` puerta, ventana o claraboya | no | suspende las zonas vinculadas mientras está abierto |
| `calendar.*` | no | activa el horario de vacaciones por sí solo; solo funciona con una palabra clave |
| Una entidad de estación | no | solo si no quieres deducir la estación del mes |

No necesitas crear ningún helper. La integración fabrica ella misma todos sus
interruptores y controles.

**Unidad:** la integración sigue el sistema de unidades de Home Assistant. No
tienes que convertir nada: las mediciones y las consignas aparecen en la unidad
que configuraste en Home Assistant.

Una entidad que declara su propia unidad se lee en esa unidad — un sensor
mediante `unit_of_measurement`, una fuente meteorológica mediante
`temperature_unit`. Es justo lo que hace falta con un sensor sin
`device_class: temperature`: a ese Home Assistant no lo convierte por su
cuenta.

## Paso 1 — Instalar

**Versión mínima:** Home Assistant **2025.3** o más reciente. La integración
añade sus entidades mediante `AddConfigEntryEntitiesCallback`, una API
disponible desde 2025.3.

**Mediante el Marketplace** (Home Assistant 2026.11 o más reciente, recomendado):

1. Ve a **Ajustes → Marketplace**.
2. Elige **Add from link** arriba a la derecha.
3. Escribe `Sarnog/ha-climate-director` y elige **Add**. La primera vez el
   Marketplace pide conectar GitHub; hace falta para los repositorios
   personalizados. Si pregunta el tipo, elige **Integration**.
4. Abre el repositorio, instala **Climate Director** y reinicia Home Assistant.

**Mediante HACS** (Home Assistant anterior a 2026.11):

1. Abre HACS.
2. Ve a los tres puntos de arriba a la derecha y elige **Repositorios
   personalizados**.
3. Añade esta URL, con la categoría **Integración**:

   ```
   https://github.com/Sarnog/ha-climate-director
   ```

4. Busca **Climate Director** en HACS, instálalo y reinicia Home Assistant.

**Manualmente:**

1. Descarga o clona este repositorio.
2. Copia la carpeta `custom_components/climate_director` a la carpeta
   `custom_components` de tu configuración de Home Assistant.
3. Reinicia Home Assistant.

## Paso 2 — Añadir la integración

1. Ve a **Ajustes → Dispositivos y servicios → Añadir integración**.
2. Busca **Climate Director** y elígelo.
3. Dale un **nombre** a la instalación. Ese nombre se convierte en el título y
   precede al nombre de cada entidad que crea la integración.
4. Deja el **Modo sombra** activado. Así primero observas antes de que se
   gobierne nada de verdad.
5. Guarda. La instalación aparece en la pestaña **Integraciones**.

Todo lo demás se construye en **Configurar** de esa integración.

## El menú principal

En **Configurar** encuentras el menú principal, en este orden:

| Menú | Para qué |
|---|---|
| **Ajustes generales** | temperatura exterior, estación, barreras, franjas, calendarios, modo sombra |
| **Zonas y fuentes** | por habitación: temperatura, puntos de arranque y parada, y los aparatos correspondientes |
| **Circuitos de climatización** | qué unidades interiores comparten una unidad exterior |
| **Fuentes de calor compartidas** | una caldera o bomba de calor de la que tiran varias habitaciones |
| **Grupos exclusivos** | aparatos que nunca deben funcionar a la vez |
| **Franjas de silencio** | horas en las que el director no inicia nada por su cuenta |
| **Residentes** | quién está en casa, quién duerme y el horario de cada uno |
| **Puertas y ventanas** | qué aberturas silencian qué zonas |
| **✅ Guardar y cerrar** | solo aquí se guarda todo de verdad |

Dos cosas hacen el menú agradable:

- Cada pantalla termina con **Cuando termines aquí**, con la opción
  *Conservar estos cambios y volver* o *Descartar y volver*.
- Cada lista lleva una fila **← Volver al menú principal**.

Así que nada te atrapa. Volver atrás siempre funciona, incluso con una pantalla
a medio rellenar — lo que escribiste se pierde entonces. Y **nada** se guarda
hasta que eliges **Guardar y cerrar** en el menú principal.

## Paso 3 — Ajustes generales

| Ajuste | Qué hace |
|---|---|
| **Sensor de temperatura exterior** | alimenta cada límite exterior. Sin sensor, todo límite cuenta como no alcanzado y la instalación se queda quieta |
| **Banda muerta de temperatura exterior** | cuántos grados puede seguir una tarea en marcha más allá de su límite exterior antes de cambiar; 0,5 por defecto, cero la desactiva |
| **Sistema de calefacción** | *Central* o *Por zona*, ver abajo |
| **Origen de la estación** | de dónde sale la estación: el mes, una entidad, o fijada verano/invierno |
| **Entidad de estación** | solo si la fuente está en *entidad*; la entidad integrada `season.*` también se puede elegir. Con la fuente en *entidad* y sin ninguna elegida, la pantalla se niega a guardar: la estación queda entonces desconocida y cada tarea con una restricción de estación no hace nada |
| **Hemisferio** | qué meses cuentan como verano cuando la estación sale del mes: norte abril–septiembre, sur octubre–marzo |
| **Alguien en casa debe estar despierto** | activado = la casa espera a alguien en casa *y* despierto; desactivado = dormir no cuenta |
| **El horario de un residente debe estar abierto** | activado = la casa espera la primera franja de horario; desactivado = solo la presencia decide |
| **Calendarios de vacaciones** | qué calendarios pueden anunciar vacaciones; se permiten varios |
| **Palabra que indica vacaciones** | la palabra clave que debe llevar un evento; vacío = se ignoran los calendarios |
| **Tiempo máximo de preacondicionamiento (minutos)** | el tope de una sola petición; por defecto 120 minutos |
| **Modo invitados desde** | inicio de la franja en la que se aplica el modo invitados; vacío = todo el día |
| **Modo invitados hasta** | fin de esta franja; ambos vacíos = todo el día |
| **Días del modo invitados** | en qué días de la semana se aplica esa franja; vacío = todos los días |
| **Zona se considera atascada tras (minutos)** | tras cuántos minutos de espera una zona cuenta como atascada; 0 apaga el sensor |
| **Fuente de precipitaciones** | una entidad `weather.*` o `sensor.*` que dice si hay precipitaciones; vacío = la regla de precipitaciones no participa |
| **Estados que cuentan como precipitación** | qué estados de esa entidad significan precipitaciones; lluvia, nieve y granizo por defecto |
| **Cuánto tiempo siguen contando las precipitaciones (minutos)** | margen tras cesar las precipitaciones; 15 minutos por defecto |
| **Modo sombra** | activado = calcularlo todo, no gobernar nada |

### Energía y costes

Compara lo que cuesta un kWh de calor con gas y con los aires acondicionados. Da a la electricidad y al gas un precio
fijo o un sensor, e indica la curva de COP para activar la comparación. Con Cambiar según el coste, la fuente más
barata elige de verdad qué aparato calienta; sin ello, el sensor *Fuente de calefacción más barata* solo observa.

| Ajuste | Qué hace |
|---|---|
| **Entidad del precio de la electricidad** | el precio actual de un kWh de electricidad, por ejemplo de un contrato dinámico; tiene prioridad sobre el precio fijo mientras el sensor dé un número |
| **Precio fijo de la electricidad (por kWh)** | precio fijo por kWh de electricidad; cuenta sin sensor o cuando el sensor no da nada; 0 = sin configurar |
| **Entidad del precio de excedentes** | el precio que recibes por un kWh vertido a la red; cuenta como precio de la electricidad con excedente solar; con el precio fijo de excedentes también vacío = siempre el precio de la electricidad |
| **Precio fijo de excedentes (por kWh)** | compensación fija por kWh vertido a la red; cuenta sin sensor o cuando el sensor no da nada; 0 = sin configurar |
| **Sensor del excedente solar** | excedente solar en kW (positivo = excedente); vacío = nunca excedente |
| **Entidad del precio del gas** | el precio actual de un m³ de gas, por ejemplo de un contrato dinámico; tiene prioridad sobre el precio fijo del gas mientras el sensor dé un número |
| **Precio fijo del gas (por m³)** | precio fijo por m³ de gas, todo incluido; cuenta sin sensor o cuando el sensor no da nada; sin ninguno de los dos no se crea el sensor |
| **Poder calorífico del gas (kWh por m³)** | calor por m³ de gas; 9,77 por defecto |
| **Rendimiento de la caldera (0 a 1,2)** | qué parte de ese calor llega a los radiadores; 0,9 por defecto |
| **Curva de COP de los aires acondicionados** | puntos `temperatura exterior:COP` separados por comas, por ejemplo `-5:2.8, 7:3.8, 15:4.5`; vacío = no se crea el sensor |
| **Cambiar según el coste** | activado = la fuente más barata elige si calienta el gas o el aire acondicionado, en cada zona con una fuente de gas y una eléctrica; desactivado = solo observar |
| **Bloqueo de temporada** | activado = en verano el director elige siempre el aire acondicionado para calentar, el gas queda de respaldo; desactivado = coste y límite de frío deciden todo el año |
| **Límite de frío** | por debajo de esta temperatura exterior calienta siempre el gas; vacío = sin límite de frío; 2 °C por defecto |
| **Margen antes de cambiar (%)** | cuántos por ciento más barata debe ser la otra fuente antes de cambiar; 10 por defecto |

### Las precipitaciones dejan de lado el límite exterior

El límite exterior por zona es una regla de ahorro con una suposición debajo:
si fuera hace mejor tiempo que dentro, te conviene abrir una ventana antes que
encender el aire acondicionado. Cuando hay precipitaciones, esa ventana se
queda cerrada, así que no pasa nada, mientras la habitación sigue demasiado
caliente o fría.

Configura por eso una **fuente de precipitaciones**. Mientras informe de
precipitaciones, Climate Director omite el **límite exterior por zona** —
exactamente
como hace una petición de preacondicionamiento. La banda muerta, la estación y
el límite exterior **por fuente** siguen aplicándose; son ellos los que eligen
el aparato. El margen hace que un chaparrón de cinco minutos no haga oscilar la
regulación. Sin fuente, la regla de precipitaciones no participa.

Una habitación sin ventanas no gana nada con ello. Ahí, activa en la zona **Las
precipitaciones no levantan la regla de «abrir una ventana»**, y el límite
exterior sigue aplicándose incluso con precipitaciones.

### Sistema de calefacción: central o por zona

| Opción | Qué significa | Cómo se rellena |
|---|---|---|
| **Central** | Una fuente de calor para toda la casa. Encender para una habitación calienta el resto con ella. Piensa en un único termostato inteligente, con o sin válvulas de radiador. | Pon el **mismo** termostato como fuente en cada zona |
| **Por zona** | Cada parte de la casa puede recibir su calor por separado, mediante una válvula de zona o una fuente propia. | Da a cada zona su **propia** válvula o aparato como fuente; si hay una caldera compartida, añádela como fuente de calor compartida |

Las válvulas de radiador inteligentes por sí solas no son zonificación: la casa
sigue teniendo un circuito y una fuente de calor que se enciende o apaga para
todos a la vez. Elige entonces **Central**. Una caldera con tres válvulas de
zona es, en cambio, **Por zona**.

Este ajuste no cambia nada sobre quién puede funcionar. Registra lo que es tu
instalación, para que la comprobación de configuración pueda avisarte si tu
montaje no encaja.

## Paso 4 — Zonas

Una zona es una habitación. Por zona configuras:

| Ajuste | Qué hace |
|---|---|
| **Nombre** | la etiqueta que aparece en todas partes |
| **Sensor de temperatura interior** | sobre qué calcula la banda muerta; una `climate.*` que mida por sí misma sirve |
| **Prioridad en una unidad exterior compartida** | con qué fuerza reclama esta zona una unidad exterior compartida; **el más bajo gana**. En un circuito no puede repetirse ningún número |
| **Qué decide si esta zona funciona** | *el hogar* (horario, sueño, alguien en casa) o *la habitación en sí* (solo el sensor de presencia) |
| **Sensor de presencia de esta zona** | el sensor que indica que la habitación está ocupada |
| **Estado que significa ocupada** | el estado que ese sensor devuelve como ocupada |
| **Seguir contando como ocupada durante (segundos)** | el margen que absorbe detectores parpadeantes |
| **Las precipitaciones no levantan la regla de «abrir una ventana»** | actívalo en una habitación sin ventanas; ahí el límite exterior sigue aplicándose incluso con precipitaciones |
| **Sigue la regulación por coste** | desactivado = esta estancia no hace nada con el coste y las franjas exteriores de sus fuentes deciden; activado por defecto |
| **Límite de frío propio** | por debajo de esta temperatura exterior, el gas siempre calienta en esta estancia; vacío = el límite de frío de los ajustes de energía |
| **Esta zona puede calentar** | desactivado = esta habitación nunca se calienta |
| **Temperatura objetivo al calentar** | la consigna que recibe el aparato cuando calienta — no el punto de arranque |
| **Empezar a calentar en** | la calefacción arranca a esta temperatura interior o por debajo |
| **Banda muerta de calefacción** | cuánto por encima del punto de arranque se detiene la calefacción |
| **Calentar solo por debajo de esta temperatura exterior** | por encima, la calefacción sigue apagada; vacío = sin límite |
| **Esta zona puede enfriar** | desactivado = esta habitación nunca se enfría |
| **Temperatura objetivo al enfriar** | la consigna que recibe el aparato cuando enfría |
| **Empezar a enfriar en** | la refrigeración arranca a esta temperatura interior o por encima |
| **Banda muerta de refrigeración** | cuánto por debajo del punto de arranque se detiene la refrigeración |
| **Enfriar solo por encima de esta temperatura exterior** | por debajo, la refrigeración sigue apagada; vacío = sin límite |
| **Enfriar solo en verano** | liga la refrigeración a la estación de los ajustes generales |

### Cómo funciona la banda muerta

Encender y apagar ocurren a dos temperaturas distintas, para que un aparato no
conmute sin parar por una décima de grado:

- calentar arranca con `interior ≤ punto de arranque` y para con `interior ≥ punto de arranque + banda`;
- enfriar arranca con `interior ≥ punto de arranque` y para con `interior ≤ punto de arranque − banda`.

El punto de arranque cuenta como alcanzado, el de parada como superado. Un
grado de banda es un comienzo sensato.

Si una tarea para porque la habitación está a temperatura, el aviso de **Qué se
decidió** dice exactamente eso. Si un límite exterior frena una tarea, el aviso
nombra esa tarea: *hace demasiado calor fuera para calentar* con **Calentar solo
por debajo de esta temperatura exterior**, y *hace demasiado frío fuera para
enfriar* con **Enfriar solo por encima de esta temperatura exterior**.

### Lo que la pantalla rechaza

Cuatro cosas se rechazan al guardar, porque cada una produce una zona que está
ahí pero nunca hace nada:

- un **nombre vacío** — el nombre fija el id interno de una zona nueva;
- un **objetivo en el lado equivocado del punto de arranque** — el aparato
  recibe entonces una temperatura para la que no tiene nada que hacer;
- **bandas que se tocan o se solapan**: el punto de parada de calentar está en el
  punto de arranque de enfriar o por encima, o el de enfriar está en el punto de
  arranque de calentar o por debajo — la habitación calentaría y enfriaría
  entonces por turnos;
- la zona en **la habitación en sí sin sensor de presencia**, o una zona que
  **no puede calentar ni enfriar**.

### El hogar o la habitación en sí

- **El hogar** (por defecto): horario, sueño y alguien-en-casa cuentan. Si
  pones además un sensor de presencia, actúa como condición extra: el hogar
  debe permitirlo **y** la habitación debe estar ocupada.
- **La habitación en sí**: horario, sueño y alguien-en-casa se omiten. Solo el
  sensor de presencia decide. Esto exige un sensor de presencia, o la zona
  nunca puede funcionar.

Así, una habitación puede ir por horario y otra por presencia.

## Paso 5 — Fuentes

Una fuente es un aparato capaz de servir a la zona. Tras guardar una zona,
eliges enseguida sus fuentes.

| Ajuste | Qué hace |
|---|---|
| **Nombre** | un nombre propio para esta fuente; vacío = el selector nombra el aparato en sí |
| **Entidad climate** | el aparato en sí |
| **Lo que puede hacer este aparato** | solo calentar, solo enfriar, o ambas cosas. Una caldera es *solo calentar* |
| **Fuente de energía de este aparato** | gas o eléctrico, para la comparación de costes; vacío = decide la franja exterior, como siempre |
| **Encender este aparato automáticamente** | desactivado lo deja en paz, ver abajo |
| **Orden dentro de esta zona** | qué fuente se prefiere; **el más bajo gana** |
| **Usar a partir de esta temperatura exterior** | el límite inferior; incluido en el rango |
| **Usar hasta esta temperatura exterior** | el límite superior; excluido del rango |
| **Zonas que este aparato también atiende** | las habitaciones que calienta o enfría de paso en cuanto funciona; vacío = solo esta zona |
| **Esperar este tiempo antes de asumir el relevo (minutos)** | cuánto tiempo debe llevar inalcanzable una fuente de ese ámbito; cinco minutos por defecto, cero de inmediato |

### Límites exteriores: medio abiertos

El límite inferior pertenece a la franja, el superior no. Dos fuentes
adyacentes cubren así toda la escala, sin hueco ni solape.

¿Quieres gas por debajo de 3 °C y el aire acondicionado por encima? Entonces
**no** pongas la frontera en 3,0:

| Frontera | 2,9 °C | 3,0 °C | 3,1 °C |
|---|---|---|---|
| ambas en `3.0` | gas | **aire acondicionado** | aire acondicionado |
| ambas en `3.1` | gas | **gas** | aire acondicionado |

Pon la frontera igual en **cada** fuente, y nunca distinta — si no, aparece un
solape en el que ambas están permitidas.

### Cuando una fuente se cae: el ámbito se asume

Rellena **Zonas que este aparato también atiende** para un aparato que calienta o
enfría más de una habitación — una caldera con radiadores por toda la casa es el
caso corriente. Dejarlo vacío significa *solo esta zona*, que es exactamente lo
que ocurría antes de este ajuste; una instalación que deja el campo vacío no
nota nada.

Con un ámbito relleno, esto ocurre en cuanto una fuente de ese ámbito queda
inalcanzable:

- **este aparato asume la tarea**, y su franja exterior no se lo impide. La
  separación gas/aire acondicionado se mantiene, pero deja de ser motivo para
  dejar una casa fría;
- **nada más en ese ámbito calienta ni enfría** mientras este aparato funciona.
  Los aparatos que se detienen así informan `shared_source_took_over`. También se
  apaga un aparato que encendiste tú — aquí estorba a la física y no a una unidad
  exterior;
- **ninguna habitación del ámbito pasa a su siguiente fuente.** De lo contrario
  una estufa eléctrica calentaría en una habitación que la caldera ya está
  templando.

La habitación cuya fuente se cayó sigue informando de lo que realmente pasa: el
sensor *en reserva* se enciende y el motivo nombra el aparato inalcanzable. Así
un termostato roto queda visible en lugar de disimulado.

**Esperar este tiempo antes de asumir el relevo** se cuenta desde el momento en
que el aparato quedó inalcanzable, para que una integración inestable no encienda
el quemador cada pocos minutos. Cinco minutos por defecto, cero asume el relevo
de inmediato — y un momento ilegible, justo tras un reinicio por ejemplo,
también.

Un aparato con **Encender este aparato automáticamente** desactivado no cuenta
aquí como disparador: el director nunca lo habría arrancado por su cuenta, así
que si queda inalcanzable no se pierde nada y nadie asume el relevo. Un aire
acondicionado de dormitorio manejado a mano que se desenchufa no pone, por
tanto, toda la casa a gas.

### Un aparato que enciendes tú

Desactiva **Encender este aparato automáticamente** para un aparato que manejas
a mano (un aire acondicionado en un dormitorio sin sensor de presencia, por
ejemplo). El director:

- **no lo enciende nunca**, por fría o caliente que esté la habitación;
- **lo deja** tal como tú lo pongas;
- **solo lo apaga** cuando ejecuta una función que la unidad exterior
  compartida no admite.

Si una función solo puede hacerla un aparato así, la integración lo avisa una
vez bajo *Reparaciones*. Confirma el aviso y no volverá — tampoco tras un
reinicio. Si la zona gana luego una nueva función manual, llegará un aviso
nuevo.

## Paso 6 — Circuitos de climatización

Solo necesario cuando unidades interiores comparten una unidad exterior. Si
cada unidad tiene la suya, déjalo vacío.

| Ajuste | Qué hace |
|---|---|
| **Nombre** | una etiqueta para distinguir circuitos |
| **Unidades interiores** | qué entidades `climate.*` cuelgan de esta unidad exterior. Incluye también unidades que el director no gestiona: también reclaman el compresor |
| **Puede calentar y enfriar a la vez** | desactivado para un multisplit normal; activado para un split simple o un VRF de tres tubos con recuperación de calor |
| **Regla de conflicto** | quién gana cuando dos habitaciones quieren funciones opuestas |
| **Una zona que pierde puede mover aire** | activado = la perdedora pasa a `fan_only` en vez de apagarse, pero solo si la unidad conoce ese modo; si no, se apaga |
| **Pausa al cambiar de tarea (segundos)** | cuánto tiempo está todo apagado antes del cambio |
| **Tiempo mínimo antes de cambiar de tarea (segundos)** | cuánto tiempo debe haber funcionado una función antes de que la otra pueda tomar el relevo |
| **Descanso antes de que una unidad pueda rearrancar (segundos)** | solo retrasa arranques, nunca paradas; por defecto 180 segundos |
| **Número máximo de unidades funcionando a la vez** | el límite de capacidad de la unidad exterior; vacío = sin tope |

### Políticas de conflicto

| Política | Comportamiento |
|---|---|
| **Prioridad** (por defecto) | gana la zona con el número de prioridad más bajo |
| **El primero** | la función ya en marcha conserva el circuito; una petición nueva espera |
| **Demanda** | gana la mayor desviación respecto a la consigna |
| **Estación** | la estación dicta la función; todo lo que vaya en contra se aparta |

### La prioridad, desde el circuito

Al guardar un circuito llegas a **Prioridades en este circuito**: las zonas que
están en esta unidad exterior, en el orden en que ganan ahora, con su número
detrás. Elige una para cambiar su prioridad. El campo se llama
**Prioridad en este circuito**.

Es el **mismo campo** que *Prioridad en una unidad exterior compartida* en la
pantalla de zona — dos entradas, un solo ajuste, así que nunca pueden
contradecirse. Aquí simplemente ves de un vistazo quién compite con quién. Dos
zonas de un mismo circuito no pueden compartir número; la pantalla lo rechaza.

## Paso 7 — Fuentes de calor compartidas

Una caldera o bomba de calor de la que tiran varias habitaciones mediante sus
propias válvulas. Déjalo vacío si el sistema enciende su propio quemador en
cuanto una válvula lo pide.

| Ajuste | Qué hace |
|---|---|
| **Nombre** | una etiqueta para distinguir fuentes de calor |
| **Entidad climate** | la caldera o bomba de calor en sí; no debe ser también fuente de una zona, o recibiría dos órdenes |
| **Zonas a las que sirve** | vacío = todas las habitaciones |
| **Temperatura objetivo fija** | vacío = sigue el objetivo más cálido entre las habitaciones que piden |

La fuente de calor funciona mientras una habitación a la que sirve se está
calentando, y se detiene cuando no queda ninguna.

## Paso 8 — Grupos exclusivos

¿Quieres que dos aparatos no funcionen **nunca** a la vez — una caldera de gas
y una bomba de calor, por ejemplo? No lo confíes solo a los límites exteriores.
Un valor olvidado basta para que arranquen juntos. Ponlos en cambio en un grupo
exclusivo: de los aparatos de un grupo, solo uno funciona a la vez. El campo
**Aparatos de este grupo** los enumera.

Atento a lo que significa un grupo: **un** aparato del grupo a la vez. Si
quieres que la caldera de gas no estorbe a ningún aire acondicionado, mientras
que dos aires del mismo circuito sí pueden enfriar juntos, haz un grupo por
pareja — el gas con uno, el gas con el otro.

Un grupo trata del **aparato**, no de la habitación. Si la misma caldera
está bajo tres habitaciones, basta con marcarla una vez: la elijas desde donde
la elijas, cuenta en todas partes. Y dos habitaciones que piden esa misma
caldera no se estorban: es un solo aparato funcionando.

Un grupo también ata a los aparatos que enciendes tú: cuando le toca a
otro miembro del grupo, el aparato manual se apaga. Y al revés: cuando un
aparato así ya está en marcha, ocupa el grupo y otro miembro espera.

## Paso 9 — Franjas de silencio

Horas en las que el director **no inicia nada por su cuenta**. Llegar a casa a
las once de la noche cuando estás a punto de acostarte no debe encender la
caldera.

Es un freno al **arranque**, no a la continuación:

- lo que ya funciona sigue regulado;
- enciende algo tú y se retoma;
- quien ya estaba en casa cuando empezó la franja no se silencia: sigue
  haciendo funcionar la casa, incluso con un aparato apagado. Quien llega a una
  casa vacía después del inicio permanece en silencio hasta que la franja termina.

Las franjas pueden cruzar la medianoche y llevan días de la semana. Un hogar
que se acuesta a las nueve entre semana y a las once el fin de semana pone dos:

| Silencio desde | Silencio hasta | Días en que se aplica |
|---|---|---|
| 21:00 | 09:00 | lun mar mié jue dom |
| 23:00 | 09:00 | vie sáb |

Sin franjas configuradas, el freno no actúa.

Cada franja lleva además una casilla **Esta es una franja de vacaciones**. Una
franja así solo se aplica con el horario de vacaciones activo, y entonces
sustituye a las ordinarias; sus días de la semana no cuentan. Si no configuras
ninguna, un día de vacaciones cuenta como un sábado.

## Paso 10 — Residentes

Déjalo vacío para un edificio donde no se sigue a nadie; las barreras de
presencia se omiten entonces en vez de bloquearlo todo para siempre.

| Ajuste | Qué hace |
|---|---|
| **Nombre** | una etiqueta para distinguir residentes |
| **Sensor de presencia** | normalmente una `person.*`; dice si este residente está en casa |
| **Sensor de sueño** | cuándo duerme este residente; vacío = no se sigue el sueño |
| **Estado que significa dormido** | el estado que el sensor de sueño informa al dormir |
| **El sensor de sueño cuenta desde** | inicio de las horas en las que ese sensor significa algo; vacío = todo el día |
| **El sensor de sueño cuenta hasta** | fin de esas horas; ambos vacíos = todo el día |
| **Días de la franja de sueño** | los días en los que se aplica esa franja; vacío = todos los días |
| **Dormir hasta** | hasta qué hora cuenta aún el sensor de sueño por la mañana; vacío = la franja de sueño lo dice todo |
| **Mañanas en las que duermes hasta tarde** | las mañanas mismas, no las noches anteriores; vacío = todos los días |
| **Dormir hasta tarde también en días de vacaciones** | marcado = se aplica en cada día que marque tu calendario de vacaciones |
| **Esperar a esta persona dormida hasta** | hasta qué hora este residente retiene la casa mientras duerme; vacío = no retiene a nadie |
| **Días en los que se espera** | los días en los que se aplica esa hora; vacío = todos los días |
| **Esperar a esta persona también en días de vacaciones** | desmarcado = los días de arriba se leen literalmente; marcado = la hora se aplica en todos los días de vacaciones |
| **Levantarse solo arranca la casa desde** | antes de esta hora este residente no cuenta como despierto y levantarse no arranca la casa; nunca en días de vacaciones; vacío = levantarse siempre la arranca |
| **Días en que levantarse no arranca la casa** | en qué días se aplica esa hora; vacío = todos los días |

### Dormir hasta tarde, y por qué no es simplemente una franja de sueño más larga

La franja de sueño hace dos cosas a la vez: dice cuándo «teléfono en el
cargador» significa que alguien está en la cama, y con ello apaga la casa por la
noche en cuanto todos los presentes se acuestan.

Si estiras esa franja hasta la una de la tarde, el cargador también cuenta como sueño un
miércoles cualquiera: quien llega a las diez, o trabaja desde casa, se encuentra
una casa fría. Si la recortas al fin de semana, entre semana ya nada apaga la
casa de noche y sigue calentando hasta que alguien se marcha.

Por eso dormir hasta tarde va aparte. La franja de sueño sigue siendo la noche -
en la mayoría de los casos algo como 21:00-08:00, todos los días. *Dormir
hasta* solo alarga la mañana, en las mañanas que marques. Fíjate en la
diferencia: una franja de sueño cruza la medianoche y por eso depende del día en
que empieza, mientras que dormir hasta tarde depende de la mañana misma. Dormir
hasta tarde el sábado es sábado.

Con la casilla **Dormir hasta tarde también en días de vacaciones** se aplica en cada
día que marque tu calendario de vacaciones. Pones *vacaciones* en la agenda y lo
demás va solo.

Dormir hasta tarde y la *hora límite de levantarse* hacen trabajos distintos y se
complementan: lo primero dice cuánto tiempo se cree al sensor, lo segundo cuánto
espera la casa a quien duerme. Si los dos seguís durmiendo, la casa sigue apagada
hasta que el primero se levanta de verdad; la hora límite no hace nada entonces,
porque no hay a quién esperar.

### Llegar a casa no es dormir

El sensor de sueño conoce el levantarse, no el llegar a casa. Si entras con el
teléfono todavía en el cargador del coche, esa lectura es anterior a tu llegada y
no dice nada del momento actual. Por eso la integración solo cuenta una lectura
de sueño posterior a la llegada: quien entra está despierto, hasta que vuelve a
dejar el teléfono en el cargador en casa.

### Esperar al último que duerme

Sin hora límite, la casa arranca en cuanto se levanta el primer residente. Si
pones una, la casa espera: si alguien está levantado mientras este residente
sigue durmiendo en casa, no ocurre nada. Pasada la hora indicada, la espera
termina y la casa sigue a quien esté levantado.

Dos residentes que pongan ambos las 11:00 el sábado y el domingo obtienen esto:
uno se levanta a las 10:00 y no ocurre nada; si el otro se despierta a las
10:30, arranca a las 10:30; si sigue durmiendo, arranca a las 11:00. Funciona en
ambos sentidos: da igual cuál de los dos se quede en la cama.

La espera pertenece a la mañana, no a la noche anterior. Solo empieza cuando
todos los que están en casa se han ido a la cama: si uno se acuesta a las once
mientras el otro sigue levantado, la casa sigue funcionando para quien está
levantado, también pasada la medianoche. Si ese momento se desconoce, por ejemplo
tras un reinicio mientras alguien estaba levantado, la casa no espera a nadie esa
mañana. **Esperar a esta persona dormida hasta** lo hace por sí solo; no hay
nada más que ajustar.

Un residente en casa sin sensor de sueño nunca duerme, y una casa con alguien así
nunca se duerme: por la mañana no espera a nadie, y el freno **Levantarse solo arranca
la casa desde** tampoco hace nada.

Esto es independiente del horario. Un horario también dice cuándo debe
*apagarse* la casa; esta hora solo dice cuándo ya no hace falta esperar a
alguien. Mientras todos los presentes duermen, la casa sigue apagada: eso es la
barrera del sueño, no esta hora, así que la casa solo arranca cuando la primera
persona se levanta de verdad.

**Aquí un día de vacaciones no cuenta como sábado**, a diferencia de los horarios. El
día libre de uno es el día laboral del otro: si unas vacaciones escolares
contaran como sábado, quien se levanta tarde retendría la casa mientras el otro
trabaja desde casa. Los días significan literalmente lo que dicen. Quien quiera
que también le esperen en un día libre entre semana marca *Esperar a esta
persona también en días de vacaciones*; entonces la hora se aplica en todos los días
de vacaciones, sea cual sea el día de la semana. Un día de vacaciones que caiga en sábado
sigue siendo un sábado.

Ojo con la franja de sueño: si la hora límite cae fuera de ella, este residente
ya no cuenta como dormido en ese momento y no retiene a nadie. Deja que la
franja de sueño siga más allá de la hora límite.

### Madrugar sin arrancar la casa

Quien se levanta a las seis menos cuarto un día laborable y sale a las seis y
media no necesita arrancar la casa. Rellena para ese residente **Levantarse solo
arranca la casa desde**, por ejemplo 07:00, y de lunes a viernes en **Días en que
levantarse no arranca la casa**. Si se levanta antes, todavía no cuenta como
despierto. Si no hay nadie más levantado, la casa sigue apagada, con el motivo
*quien madruga todavía no arranca la casa*. Si se levanta otra persona sin este
freno, la casa arranca con normalidad.

Es un freno al **arranque**, igual que la franja de silencio: una zona que ya
funciona sigue funcionando. En días de vacaciones el freno nunca se aplica, así que
no hay casilla para ello. Quien sigue levantado tarde por la noche no se está
levantando mientras este residente tenga una franja de sueño: el freno solo se
aplica entonces tras una noche en la que todos los que estaban en casa se han ido a
la cama. Sin franja de sueño el sensor de sueño cuenta las veinticuatro horas, y
entonces el freno también frena a quien siga levantado tras la
medianoche. Dentro de la franja de invitados el freno tampoco se
aplica, y una petición de preacondicionamiento siempre hace arrancar la casa.

### Iniciar manualmente

Si enciendes tú mismo un aparato mientras su zona aún espera al último que
duerme, al freno de madrugar o a la franja de silencio, el director toma esa
habitación: la regula según la temperatura interior y exterior, apagando y
volviendo a encender, hasta que la espera termine sola. Funciona en el aparato
mismo y con el botón *Iniciar {zone} manualmente*.

Solo esos tres frenos se apartan. El interruptor principal, una abertura, los
límites exteriores, la estación, la protección contra ciclos cortos y los
circuitos siguen aplicándose. Una caldera compartida arranca cada zona que
atiende; un aparato con *Encender este aparato automáticamente* desactivado no
cuenta, porque el director nunca regula allí el encendido. En una zona que no
espera nada, el botón no hace nada. El inicio manual también caduca al dormir,
con la casa vacía o al día siguiente. Si el sensor de sueño o de presencia
desaparece un momento, el inicio manual se mantiene hasta que vuelva una lectura; la primera
pasada legible vuelve a aplicar la regla habitual. Si el calendario de vacaciones
desaparece, el inicio manual también se mantiene hasta que vuelva una lectura; el
calendario solo cuenta si *Palabra que indica vacaciones* está rellenada. La decisión nombra la zona en el
atributo `hand_starts`.

### Horarios

Tras guardar un residente, configuras sus horarios:

| Ajuste | Qué hace |
|---|---|
| **Esta es una franja de vacaciones** | solo se aplica durante el horario de vacaciones, sustituyendo entonces las franjas normales |
| **Desde** | inicio de la franja; puede cruzar la medianoche |
| **Hasta** | fin de la franja; ambos vacíos = todo el día |
| **Días** | vacío = todos los días |

Un residente sin horario no participa en la barrera de horario. Quien no tiene
franja un día no retiene la casa ese día.

### Sensor de sueño: ¿sin sensor, pero con un botón?

Un botón (`button` o `input_button`) no puede decir si duermes — su estado es
el instante de la última pulsación. Lo que sí funciona es un `input_boolean`
que conmutas con un botón: crea el interruptor, elígelo como sensor de sueño
con `on` como estado de dormir y deja que un botón lo conmute. Quien sí tiene
un sensor de sueño (un sensor de cama, un cargador inalámbrico) usa ese: es más
preciso.

Deja el sensor de sueño vacío y ese residente nunca cuenta como dormido.

## Paso 11 — Puertas y ventanas

Una abertura abierta el tiempo suficiente suspende las zonas afectadas.

| Ajuste | Qué hace |
|---|---|
| **Nombre** | un nombre para distinguir aberturas |
| **Sensor** | el contacto de puerta, ventana o claraboya; un `binary_sensor.*`, `cover.*` o `sensor.*` |
| **Estado que significa abierto** | para un contacto de ventana suele ser `on`; para una claraboya o persiana, `open`; `on` por defecto |
| **Zonas afectadas** | vacío = toda la instalación |
| **Retardo antes de suspender (segundos)** | vacío o 0 = en el momento de abrirse |

Si eliges `open` como estado abierto, también `opening` y `closing` cuentan como
abierto: una persiana en movimiento no está cerrada.

**Un aparato compartido sigue la demanda, no el silencio.** Cuando la misma
caldera figura como fuente en varias zonas, no se detiene en cuanto una de ellas
queda suspendida: si otra zona pide calor en ese momento, esa demanda gana y la
caldera sigue funcionando. Un sistema cerrado sencillamente no tiene forma de
calentar una habitación y la otra no.

Para eso, la pantalla de lista de aberturas ofrece un segundo campo:

| Campo | Significado |
| --- | --- |
| **Aparatos que se detienen con cualquier abertura** | vacío = todo sigue regulado por zona |

Lo que marques ahí se detiene en cuanto cualquier abertura de la instalación
queda abierta, esté donde esté y con su propio retardo, mientras todo lo demás
sigue regulándose por zona. Pensado justamente para la caldera: vincular esa
abertura a **todas** las zonas detiene también los aires acondicionados de esas
habitaciones, todo el año, cuando esos corresponden al ajuste por habitación. Si
lo dejas vacío, no cambia nada de cómo se comporta hoy tu instalación.

La habitación indica entonces `opening_open_elsewhere` como motivo, para que
veas por qué no ocurre nada. Dos cosas siguen como siempre: una zona con
anulación y una fuente manual no se gobiernan, tampoco por esta lista.

Cada abertura tiene su propio identificador, guardado de forma invisible, y de
él cuelga el interruptor de puenteo. Sigue existiendo al cambiar el sensor; el
**Nombre** es solo la etiqueta que ves tú. Si una abertura aún no tenía
identificador, ese identificador es el sensor y el interruptor se llama como el
nombre que muestra el propio sensor: si aparece más tarde o lo renombras, el
nombre del interruptor lo sigue sin recargar.

El interruptor se llama `switch.*_puenteo_<opening>`. Activado = el director
hace como si esta abertura no existiera: sus propias zonas y la parada global la
ignoran. No hay duración, se mantiene hasta que lo apagues tú. Mientras siga
activo con la abertura realmente abierta, el director lo informa en
*Reparaciones*.

## Paso 12 — Guardar y cerrar

Elige **✅ Guardar y cerrar** en el menú principal. Solo entonces se escribe la
instalación.

Si algo está estructuralmente mal — una zona sin fuente útil, dos fuentes sobre
la misma entidad, una franja exterior que no admite nada — llegas a la pantalla
**Algo llama la atención**. Allí el campo **Y ahora** ofrece dos opciones.
*Conservar estos cambios y volver* escribe la instalación igualmente y vuelve al
menú principal; *← Descartar y volver* descarta tu cambio y te devuelve para
ajustarlo.

Es una **advertencia, no una negativa**: una instalación puede ser
deliberadamente peculiar, y solo tú sabes si es así. La misma lista aparece
también bajo **Reparaciones** mientras se aplique.

## Qué obtienes en Home Assistant

Un dispositivo por instalación, con debajo:

| Entidad | Para qué |
|---|---|
| `sensor.*_ultima_decision` | cuántas zonas están siendo servidas, con el plan completo como atributos |
| `sensor.*_gobernaria_<entity>` | el modo en que el director pondría este aparato — un sensor por aparato |
| `sensor.*_discrepancias` | cuántos aparatos están ahora en un sitio distinto del que el plan quiere; 0 = director y casa de acuerdo |
| `sensor.*_fuente_de_calefaccion_mas_barata` | qué fuente entrega un kWh de calor al menor coste ahora (gas o electricidad), con ambos costes como atributos; solo existe si están configurados el precio del gas, el precio de la electricidad y la curva de COP. Solo observación: no se controla nada con él |
| `sensor.*_temperatura_de_cambio_entre_gas_y_aire_acondicionado` | la temperatura exterior por debajo de la cual el gas es más barato que el aire acondicionado con los precios de hoy (el atributo `verdict` dice: cambio, eléctrico en todas partes o gas en todas partes); solo existe si están definidos el precio del gas, el de la electricidad y la curva de COP. Solo observar |
| `sensor.*_horas_de_calefaccion_con_gas` | un contador de las horas que el gas ha calentado (gas: la caldera; eléctrico: un aire acondicionado); solo existe si están ajustados el precio del gas, el de la electricidad y la curva COP; solo sube, así que Home Assistant lo guarda como estadística horaria, para usarlo junto al contador de gas y el consumo de los aires acondicionados al calcular la curva COP. Solo lectura |
| `sensor.*_horas_de_calefaccion_electrica` | un contador de las horas que la electricidad ha calentado (gas: la caldera; eléctrico: un aire acondicionado); solo existe si están ajustados el precio del gas, el de la electricidad y la curva COP; solo sube, así que Home Assistant lo guarda como estadística horaria, para usarlo junto al contador de gas y el consumo de los aires acondicionados al calcular la curva COP. Solo lectura |
| `sensor.*_fuente_<zone>` | qué fuente sirve esta zona, con lo que la zona quería, obtuvo y por qué |
| `binary_sensor.*_<zone>_bloqueada` | activado cuando una zona recibió menos de lo pedido, o quería funcionar pero una circunstancia la retuvo; las barreras cerradas están en los atributos |
| `binary_sensor.*_<zone>_en_equipo_suplente` | activado cuando una zona funciona con un aparato suplente porque la primera opción es inalcanzable |
| `binary_sensor.*_atascado` | activado cuando una zona lleva demasiado tiempo con el mismo motivo de espera |
| `switch.*_director` | el interruptor principal; apagado = no se regula nada |
| `switch.*_horario_de_vacaciones` | hace que cada día cuente como sábado, o como su propio horario de vacaciones |
| `switch.*_modo_invitados` | sigue regulando mientras los residentes están fuera |
| `switch.*_anulacion_<zone>` | devuelve una zona por completo a ti |
| `sensor.*_fin_de_la_anulacion_<zone>` | cuándo termina la anulación de esta zona; una tarjeta de temporizador cuenta hasta ahí |
| `switch.*_puenteo_<opening>` | activado = esta abertura ya no cuenta en ninguna parte; ni para sus propias zonas, ni para la parada global |
| `number.*_prioridad_<zone>` | la precedencia de esta zona; también configurable desde una automatización |
| `number.*_duracion_del_preacondicionamiento` | cuánto dura una pulsación de un botón de preacondicionamiento |
| `number.*_deseada_calefaccion` | hasta qué temperatura calienta esta zona; su punto de arranque y su consigna la siguen |
| `number.*_deseada_refrigeracion` | hasta qué temperatura enfría esta zona; su punto de arranque y su consigna la siguen |
| `number.*_banda_muerta_calefaccion` | cuánto puede bajar la habitación antes de que vuelva a empezar la calefacción (en *Configuración*) |
| `number.*_banda_muerta_refriger` | cuánto puede subir la habitación antes de que vuelva a empezar la refrigeración (en *Configuración*) |
| `number.*_desplaz_calefaccion` | grados que se suman a la temperatura deseada de calefacción de todas las zonas a la vez; +2 con visitas |
| `number.*_desplaz_refriger` | grados que se suman a la temperatura deseada de refrigeración de todas las zonas a la vez |
| `number.*_restablecer_tras_horas` | pasadas estas horas todo lo pedido aquí vuelve a lo que dice el menú; 0 = nunca |
| `switch.*_restablecer_al_dormir` | deja caducar todo lo pedido aquí en cuanto la casa se va a dormir |
| `switch.*_restablecer_si_ausentes` | deja caducar todo lo pedido aquí en cuanto todos se han ido |
| `button.*_restablecer_ya` | devuelve de golpe todas las temperaturas deseadas a lo que dice el menú |
| `button.*_preacondicionar_<zone>` | preacondiciona esta zona |
| `button.*_iniciar_<zone>_manualmente` | inicia esta zona a mano a través de la espera de quien duerme, el freno de madrugar o la franja de silencio |
| `select.*_estacion` | pone la estación a mano en Automático, Verano o Invierno; la elección sobrevive a un reinicio |

Las entidades de zona cuelgan del dispositivo de la zona (por ejemplo *Desván*), las de toda la casa del
dispositivo de la instalación. Arriba figuran los patrones de id; el id de entidad sigue el nombre, así que en
una zona va primero el nombre de la zona (por ejemplo `number.desvan_deseada_refrigeracion`). Las instalaciones
existentes conservan sus ids antiguos.

Los nombres de estas entidades están traducidos, y Home Assistant deduce el id
de entidad del nombre. Si tu Home Assistant está en otro idioma, allí se llaman
de otra forma; busca entonces por el nombre tal como aparece en la interfaz.

También hay una exportación de diagnóstico descargable con la configuración, la
última instantánea leída y el último plan.

El director vuelve a decidir en **cada cambio de estado** que le importa —una
temperatura, una ventana, la presencia, una anulación— y además según el
**reloj**: una reevaluación fija como red de seguridad, y justo en los momentos
que él mismo espera en el futuro (el final de un retardo, de un tiempo de reposo
o de una petición). Así, una zona donde nada cambia se queda en paz, y aun así
interviene en cuanto vence un límite de tiempo.

## Los interruptores y botones

- **Interruptor principal** (`switch.*_director`): apagado = el director no hace
  nada en absoluto. Lo suelta todo y ya no envía nada — tampoco un apagado. Lo
  que esté funcionando en ese momento sigue funcionando; si quieres apagarlo
  todo, apágalo tú.
- **Modo invitados** (`switch.*_modo_invitados`): hay alguien no seguido alojado,
  así que «casa vacía» no dice nada. Dentro de la franja de invitados, el modo
  invitados también levanta la franja de silencio. El sueño de los presentes sigue contando, y
  fuera de la franja de invitados toman el relevo las barreras normales.
- **Horario de vacaciones** (`switch.*_horario_de_vacaciones`): cada día cuenta como
  sábado, o como su propia franja de vacaciones. También se activa solo en
  cuanto un calendario configurado tiene un evento en curso con la palabra
  clave. Sin palabra clave, los calendarios se ignoran.
- **Anulación** (`switch.*_anulacion_<zone>`): devuelve una zona por completo a
  ti. El director no envía nada a esa zona — ni siquiera un apagado. Las reglas
  del circuito siguen aplicándose a las demás habitaciones. Se mantiene hasta
  que lo apagues tú, también a través de la noche y de una casa vacía: es
  una decisión que deshaces, no la decisión de esta noche. Eso es lo que permite
  dejar una zona a tus propias automatizaciones durante días. Apagar un aparato
  en el aparato *mismo* sí caduca al acostarse o con la casa vacía; eso está más
  abajo.
- **Puenteo** (`switch.*_puenteo_<opening>`): activado = esta abertura no existe
  para el director. Se mantiene hasta que lo apagues tú; mientras siga activo con
  la abertura realmente abierta, el director lo informa en *Reparaciones*.
- **Botón de preacondicionamiento** (`button.*_preacondicionar_<zone>`) y
  **duración** (`number.*_duracion_del_preacondicionamiento`): ver abajo.
- **Iniciar manualmente** (`button.*_iniciar_<zone>_manualmente`): inicia esta
  zona tú mismo mientras la casa aún espera; ver *Iniciar manualmente* en el
  paso 10.

## Acciones

| Acción | Para qué |
|---|---|
| `climate_director.evaluate` | decidir de nuevo ahora mismo, sin esperar un cambio de estado |
| `climate_director.precondition` | iniciar el preacondicionamiento |
| `climate_director.cancel_precondition` | cancelar una petición de preacondicionamiento en curso |
| `climate_director.set_override` | entregar una zona durante un tiempo, ajustar su aparato y ejecutar la elección al vencer (`turn_off` / `leave`) |
| `climate_director.clear_override` | terminar la anulación de una zona como lo hace el interruptor: en silencio |

`climate_director.evaluate` es práctico durante la puesta en marcha. En modo
sombra sigue sin ejecutar nada — solo recalcula.

## Ajustar la temperatura deseada

Los ajustes de una zona tienen tres números por tarea: la consigna, el punto de arranque y la banda muerta. Cambiarlos
uno a uno en el menú da mucho trabajo cuando llegan visitas, así que el director también los ofrece como entidades que
puedes poner en un panel. Lo que ajustas en el menú sigue siendo el valor por defecto; lo que pides aquí va encima.

- **Por zona y tarea**: `number.*_deseada_calefaccion` y
  `number.*_deseada_refrigeracion` son la temperatura hasta la que la zona calienta o enfría. El
  punto de arranque y la consigna la siguen, así que los números encajan entre sí.
  `number.*_banda_muerta_calefaccion` y `number.*_banda_muerta_refriger` dicen cuánto puede
  desviarse la habitación antes de que la tarea vuelva a empezar.
- **Para toda la casa**: `number.*_desplaz_calefaccion` y
  `number.*_desplaz_refriger` suman grados a todas las zonas a la vez, encima de la
  temperatura deseada de cada zona.
- **Por zona**: cada zona tiene además su propio desplazamiento de calefacción y refrigeración, que se suma. Junto
  con el de toda la casa, el máximo es ±5 °C: casa +5 y zona +5 da +5, no +10.
- **Calentar y enfriar siguen separados**: si pides una calefacción más alta que el punto donde empieza la
  refrigeración, el director la recorta justo por debajo, con al menos medio grado de margen. La entidad muestra
  entonces `capped_to_celsius` como atributo y el registro lleva un aviso. Una zona con valores inutilizables vuelve a
  lo que dice el menú.
- **Volver atrás**: `number.*_restablecer_tras_horas` cuenta desde el último cambio, y 0
  significa nunca. `switch.*_restablecer_al_dormir` y
  `switch.*_restablecer_si_ausentes` son opcionales, y
  `button.*_restablecer_ya` lo hace a mano. Sin ellos los valores se quedan hasta que los cambies
  tú; también sobreviven a un reinicio.

Hay un ejemplo de panel en [`docs/gewenste-temperatuur.md`](../gewenste-temperatuur.md).

## Preacondicionamiento

La única forma de hacer funcionar una casa vacía, y deliberadamente la única
que debes activar a mano.

- **Con un botón**: cada zona tiene `button.*_preacondicionar_<zone>`. Cuánto
  dura una pulsación así está en `number.*_duracion_del_preacondicionamiento` (60
  minutos por defecto, de un cuarto de hora a dos horas).
- **Con la acción**:

  ```yaml
  action: climate_director.precondition
  data:
    zone_ids: [<zone>]
    minutes: 45
  ```

**Importante:** no dices qué debe pasar. La petición solo abre la puerta;
después la integración decide exactamente igual que siempre — la banda muerta
comprueba si hace demasiado frío o calor, la estación y la franja exterior por
fuente eligen el aparato. Si la habitación ya está bien, el aparato sigue
apagado.

Durante una petición de preacondicionamiento siguen aplicándose el interruptor
principal, una anulación, la banda muerta, la estación, la franja exterior por
fuente, puertas y ventanas, el circuito y los grupos exclusivos. Se omiten:
*alguien en casa*, *despierto*, *horario*, *presencia en la habitación*, la
franja exterior por zona y la franja de silencio.

Una ventana o puerta abierta **rechaza** una petición. Quien abrió la ventana
puede decir: hazlo de todos modos.

```yaml
action: climate_director.precondition
data:
  zone_ids: [<zone>]
  minutes: 90
  ignore_openings: true
```

Un único límite imposible de olvidar: **expira solo.** Pide más del máximo
configurado y tu petición se acorta. No indicar tiempo te da el máximo; cero o
menos se rechaza, porque eso no es una petición sino una errata.

Una petición pasa siempre por delante, a cualquier hora del día. Solo una puerta
abierta pide confirmación: sin *Hazlo de todos modos*, la puerta rechaza la
petición.

Cancélalo con `climate_director.cancel_precondition`.

## Una anulación con duración

El interruptor de anulación de arriba te devuelve una zona hasta que lo
apagues tú. Si quieres ajustar una zona por tu cuenta durante una hora — «aire
acondicionado del dormitorio, una hora a 18 °C» — eso es una sola acción, no un
script con un temporizador al lado:

```yaml
action: climate_director.set_override
data:
  zone_id: dormitorio
  hvac_mode: cool
  temperature: 18
  minutes: 60
  when_done: turn_off
```

La acción hace tres cosas en la misma ronda de decisión: te entrega la zona (el
interruptor de anulación se enciende), pone el aparato en el **Modo** y la
**Temperatura** pedidos, y recuerda la **Duración**. Como la entrega y el modo
van juntos, el director no puede volver a apagar tu petición entre medias. La
duración sobrevive a un reinicio.

| Campo | Significado |
|---|---|
| **Zona** (`zone_id`) | el id de la zona, como en los ajustes |
| **Modo** (`hvac_mode`) | `heat`, `cool`, `fan_only` u `off`; la zona elige su fuente de mayor prioridad capaz de dar ese modo |
| **Temperatura** (`temperature`) | la consigna, en la unidad de tu Home Assistant; si la omites, solo el modo |
| **Duración** (`minutes`) | cuánto tiempo; si la omites, la anulación nunca vence por sí sola, igual que el interruptor |
| **Al vencer** (`when_done`) | `turn_off` (por defecto): el aparato se apaga; `leave`: se queda como está |

Al vencer, el director envía exactamente una orden según *Al vencer* y después
vuelve a decidir sobre la zona con normalidad. Si entre medias apagas el
interruptor de anulación a mano, o llamas a `climate_director.clear_override`,
la duración vence en silencio: no va ninguna orden al aparato, el director
retoma la zona y solo apaga el aparato si su propia decisión lo exige. Una
fuente con *Encender este aparato automáticamente* desactivado sigue por tanto
funcionando hasta que estorbe.

Esto sustituye a un botón del panel con un script temporizador: un botón, una
llamada a `set_override`. Dos cosas que conviene saber: si la zona no tiene
ninguna fuente capaz de dar el modo pedido, la llamada falla con un error que
nombra la zona y el modo; y en modo sombra el interruptor cambia pero el aparato
no — ahí no se ejecuta nada, tampoco esto.

Y una **Temperatura** que el aparato no admite se lleva al límite más cercano:
el director no rechaza nada, pide lo que el aparato sí admite.

## Ver una anulación con duración en el panel

**Lo que necesitas.** Los ejemplos de abajo usan la tarjeta personalizada
**Simple Timer Card** (<https://github.com/eyalgal/simple-timer-card>), que está
en el Marketplace: Ajustes → Marketplace → busca «Simple Timer Card»
→ Instalar → y después refresca la página (anterior a 2026.11: HACS → Frontend
→ buscar → Descargar). A mano también: pon
`simple-timer-card.js` de la última versión en `config/www` y añade
`/local/simple-timer-card.js` como recurso del panel de tipo `module`. La
integración funciona también sin esta tarjeta — el sensor de hora de fin está en
cualquier caso; la tarjeta es solo para el panel.

El sensor `sensor.*_fin_de_la_anulacion_<zone>` lleva el momento en que termina
la anulación de una zona. Es todo lo que necesita una tarjeta de temporizador:
con `mode: timestamp` la tarjeta lee el estado como hora de fin, y `unknown`
significa que no hay nada que descontar — ni anulación, ni una anulación sin
duración, ni una que acaba de expirar. El atributo `start_time` lleva el momento
en que se puso la anulación; es el valor por defecto de `start_time_attr`, y la
tarjeta lo usa para su anillo de progreso.

Este es ese panel: primero un botón que arranca la anulación, debajo la tarjeta
con el botón de cancelar. Un botón, una llamada — este es el botón que sustituye
a los antiguos scripts temporizador, y haces uno por duración que quieras:

```yaml
type: vertical-stack
cards:
  - type: button
    name: Dormitorio enfriar 1 hora
    icon: mdi:snowflake
    tap_action:
      action: perform-action
      perform_action: climate_director.set_override
      data:
        zone_id: slaapkamer
        hvac_mode: cool
        temperature: 21
        minutes: 60
        when_done: turn_off
  - type: custom:simple-timer-card
    entities:
      - entity: sensor.<device>_fin_de_la_anulacion_slaapkamer
        mode: timestamp
        name: Dormitorio
        icon: mdi:timer
        buttons:
          - action:
              action: perform-action
              perform_action: climate_director.clear_override
            icon: mdi:close
            name: Cancelar
            show_when: [running, finished]
    show_timer_presets: false
    show_active_header: false
    expire_action: remove
    visibility:
      - condition: state
        entity: sensor.<device>_fin_de_la_anulacion_slaapkamer
        state_not: unknown
      - condition: state
        entity: sensor.<device>_fin_de_la_anulacion_slaapkamer
        state_not: unavailable
```

Los presets de la tarjeta (`timer_presets`) no funcionan aquí: la tarjeta no
puede arrancar por sí misma un sensor timestamp — eso está en la documentación de
configuración de la tarjeta — y por eso el botón de arranque está al lado, como
tarjeta aparte.

El botón no lleva `data`: `simple-timer-card` envía el propio sensor como
objetivo, y `climate_director.clear_override` lo acepta. Esa es la segunda forma
de nombrar una zona: junto a **Zona** (`zone_id`), las dos acciones aceptan
también **Entidad** (`entity_id`) — el interruptor de anulación
(`switch.*_anulacion_<zone>`) o el sensor de fin de una zona. Una
automatización puede apuntar así a lo que ya tiene, sin nombrar la zona. Solo
cuenta una entidad de anulación de esta integración; cualquier otra entidad se
rechaza con un mensaje.

Una anulación que ya estaba en marcha antes de instalar esta versión no tiene
hora de inicio en el archivo de estado: el sensor sigue mostrando su hora de fin,
y solo el anillo de progreso se queda al principio hasta que expire.

## Tomar el mando

- **Apagar un aparato a mano** (en el aparato o con el mando) silencia esa
  zona. El director no lo vuelve a encender dos segundos después. La zona
  vuelve a participar en cuanto la enciendes tú, en cuanto alguien llega a una
  casa vacía, en cuanto todos los presentes se acuestan, o en cuanto es el día
  siguiente (pasada la medianoche).
- **Encender un aparato a mano unas horas** se hace con
  `climate_director.set_override` (ver arriba): una sola llamada entrega la
  zona y pone el aparato, y tras la duración el director recoge él mismo. Un
  script al lado que ponga el aparato directamente solo funciona si te
  devuelves esa zona con la anulación durante ese tiempo; sin anulación, el
  director recalcula su propio plan en la siguiente evaluación y apaga tu
  aparato. Un aparato con *Encender este aparato automáticamente* desactivado
  no necesita anulación.
- **Una habitación que manejas siempre a mano**: haz de ella una zona igual
  (si no, la integración no sabe de ese aparato), elige la entidad `climate.*`
  del propio aparato como sensor interior y desactiva *Encender este aparato
  automáticamente* en la fuente.

## Evaluar una prueba en modo sombra

Tres sensores hacen que una prueba en modo sombra sea evaluable después:

- **`sensor.*_discrepancias`** es la cifra clave. Cero significa que el director está
  de acuerdo con lo que funciona en ese momento. Un pico breve es normal; un
  valor que se mantiene es un desacuerdo real. Pon este sensor en un gráfico de
  historial.
- **`sensor.*_gobernaria_<entity>`** se coloca junto al historial de la
  entidad `climate` del mismo nombre. Dos líneas que se siguen = el director
  decidió lo mismo que tus automatizaciones.
- **`sensor.*_fuente_<zone>`** y **`binary_sensor.*_<zone>_bloqueada`** dicen
  después *por qué*: qué fuente se eligió y qué barrera retuvo una zona.

## Blueprints y notificaciones

Climate Director no envía mensajes por su cuenta. A dónde va una notificación,
cómo suena y si puede llegar de noche difiere por hogar. En su lugar, la
integración prepara eventos y sensores para colgar tu propia automatización.
Tres de ellos no deberías saltártelos:

| Blueprint | Por qué no puedes prescindir de él | Enlace de importación |
|---|---|---|
| **Supervisión** | avisa de fallos silenciosos: una zona atascada, o una zona funcionando con un aparato suplente más caro | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/monitoring.yaml` |
| **Preacondicionamiento rechazado** | pulsaste un botón y no pasó nada; este lo avisa, con un botón *Hazlo de todos modos* | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/precondition_refused.yaml` |
| **Qué se decidió** | la herramienta más práctica durante la configuración y en modo sombra | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/decisions.yaml` |

La importación va por **Ajustes → Automatizaciones y escenas → Blueprints →
Importar blueprint**, con el enlace de arriba.

> **Importar solo no basta.** Un blueprint es una plantilla; nada escucha hasta
> que construyes una automatización a partir de él. Hazlo justo después de
> importar.

Mientras nadie escuche una petición de preacondicionamiento rechazada, Home
Assistant muestra un aviso de reparación al respecto. Desaparece solo en cuanto
una automatización se apoya en ese evento.

El aviso de **Qué se decidió** habla por defecto en lenguaje llano: la
integración construye la frase ella misma, en el idioma de tu interfaz, con la
habitación, lo que ocurre, el aparato con el nombre que tú le diste y el motivo
como una frase corriente — por ejemplo *Salón: va a calentar con Caldera a
23.0 °C — la habitación lo pide.* El campo *Bericht / Message* sigue siendo una
plantilla: si lo dejas como está, obtienes esa frase, y si escribes tu propio
texto, se respeta. El motivo sigue siendo en ambos casos un valor estable para
filtrar. El evento
`climate_director_decision` lleva ya esos cuatro campos — `reason_text`,
`action_text`, `source_name` y `message` — para que una automatización componga
un mensaje legible sin plantillas; `reason` sigue siendo la palabra de filtro y
`reason_text` es ese mismo motivo como frase corriente.

Si solo quieres enterarte cuando algo cambia de verdad, rellena *Alleen deze
acties / Only these actions* en el blueprint. El evento lleva para ello el campo
fijo `action`, con uno de estos cinco valores: `heat` (*va a calentar*), `cool`
(*va a enfriar*), `off` (*se apaga*), `stays_off` (*sigue en reposo*) o
`left_alone` (*se deja en paz*). Si eliges solo `off`, recibes un aviso en cuanto
un aparato se apaga, con el motivo, y no cada vez que una habitación sigue en
reposo. Si dejas ese campo vacío, recibes todas las acciones.

## Resolver problemas

- **`binary_sensor.*_atascado`** se enciende cuando una zona lleva demasiado tiempo
  con el mismo motivo de espera (15 minutos por defecto) — y solo por eso. Una
  unidad exterior llena no cuenta: solo se libera cuando otra habitación deja de
  pedir, y eso puede durar horas. Esa habitación sí queda registrada como
  bloqueada. El atributo `unusable_entities` indica además qué entidades
  configuradas no se pueden leer — mal escritas, borradas o temporalmente
  `unavailable`, y también un sensor legible que no da ningún número
  (`no number`). Eso no enciende el sensor; para ello llega un aviso de
  reparación al cabo de cinco minutos.
- **`binary_sensor.*_<zone>_en_equipo_suplente`** se enciende cuando una zona funciona
  con una fuente que no era la primera opción, porque la primera opción es
  inalcanzable. La habitación simplemente se calienta — y por eso mismo, sin
  sensor, no notas nada hasta la factura de la luz.
- **Los avisos de reparación** bajo *Reparaciones* muestran errores
  estructurales de la configuración. Las zonas sanas se siguen regulando; una
  zona rota no detiene la instalación.
- **Una entidad que no se puede leer durante cinco minutos** también aparece
  ahí, con la lista. No es un error de la configuración sino de la realidad: un
  sensor con la pila agotada, un aparato fuera de la red, o una entidad
  renombrada. La espera deja fuera un tropiezo breve durante un reinicio. Esto importa
  sobre todo cuando la temperatura interior es ilegible, porque entonces el director
  deja en paz un aparato en marcha y ese aparato mantiene su unidad exterior en
  su tarea.
- **Un rol que pide un modo que el aparato no puede ejecutar** también aparece
  ahí, tras cinco minutos. Por ejemplo una fuente con el rol *calefacción y
  refrigeración* en una unidad que solo notifica `heat` y `off`: el director la
  omite para refrigerar, y desde fuera eso parece una habitación sin necesidad.
  Comprueba el rol en *Configurar*, o los `hvac_modes` del aparato en
  *Herramientas de desarrollo*.
- **Un aparato que no ejecuta su orden** genera un aviso al cabo de unos
  diez minutos. El director lleva todo ese tiempo pidiendo lo mismo y el aparato
  sigue notificando otra cosa: la llamada se acepta y no pasa nada, o el aparato
  se vuelve a poner como estaba. Comprueba si el aparato está accesible, si
  acepta el modo, y si algo más lo devuelve a su sitio: un programa del
  termostato u otra automatización. En modo sombra este aviso no aparece nunca:
  ahí no se ejecuta nada a propósito.
- **Un estado guardado que hubo que apartar** también aparece como aviso en
  *Reparaciones*. En el archivo de almacenamiento están las peticiones de preacondicionamiento en
  curso y los aparatos que apagaste a mano. Si resulta ilegible, se renombra y
  el director empieza con un estado vacío: esas peticiones y apagados se
  pierden, el resto de tu instalación no. Para recuperarlos, restaura el archivo
  desde una copia de seguridad y recarga la integración.
- **Ajustes de sueño sin sensor de sueño** — una franja de sueño, un despertar tardío o una hora límite sin
  sensor de sueño nunca pueden funcionar; el aviso nombra los ajustes muertos. Añade un sensor de sueño o quita
  esos ajustes.
- **Una franja que nunca se abre** — el inicio y el final coinciden; el aviso nombra la franja. Elige otra hora
  de inicio o de fin.
- **Una franja de invitados a medias** — solo un extremo está rellenado, así que el modo invitados se aplica
  todo el día. Rellena ambos extremos o deja la franja vacía.
- **Un cover con el estado de abertura equivocado** — un cover informa `open`; con cualquier otro estado nunca
  cuenta como abierto. Pon el estado de abertura en `open`.
- **Un tiempo de detección de bloqueo por debajo del descanso configurado** — el aviso de bloqueo llega mientras
  un circuito o una fuente toma su descanso. Sube el tiempo de bloqueo o baja el descanso.
- **El bloqueo de horario sin horario en un día de la semana** — ese día no puede empezar nada; el aviso nombra
  los días. Añade un horario normal o desactiva el bloqueo de horario.
- **Una fuente sin encendido automático en el ámbito de una caldera** — si *Encender este aparato automáticamente*
  está desactivado y la fuente cae en las *Zonas que este aparato también atiende* de una caldera, sin que ambas
  estén en un mismo grupo exclusivo, nada frena la fuente mientras la caldera funciona; el aviso nombra la fuente y
  la caldera. Pon ambas en un mismo grupo exclusivo.
- **Una caldera bajo más de una zona sin ámbito** — una fuente con *Solo calefacción* que figura bajo dos o más zonas
  mientras *Zonas que este aparato también atiende* no está rellenado en ninguna parte: sin ámbito nada impide que otro
  aparato funcione junto a la caldera. El aviso nombra el aparato. Rellena las zonas que la caldera también atiende.
- **El diagnóstico** (descargable en la integración) contiene la configuración,
  la última instantánea leída y el último plan. Con esos tres, cualquier
  decisión es exactamente reproducible.

En **Reparaciones** puedes encontrarte con estos avisos, con lo que significan y lo que puedes hacer:

- **Climate Director: <count> abertura(s) de <name> están puenteadas mientras están abiertas**
  — has puenteado una abertura mientras está realmente abierta; cierra la
  abertura o desactiva el puenteo.
- **Climate Director: <count> aparato(s) de <name> no ejecutan su orden**
  — un aparato acepta la llamada pero no cambia; comprueba que sea accesible y
  que nada lo devuelva a su estado anterior.
- **Climate Director: <name> tuvo que apartar su estado guardado**
  — el archivo de estado era ilegible y se ha renombrado; las peticiones y los
  ajustes manuales anteriores al reinicio se han perdido, restaura el archivo
  desde una copia si los necesitas.
- **Climate Director: <name> tiene un problema de configuración**
  — la instalación no es correcta; las zonas que sí lo son siguen regulándose,
  así que revisa la configuración.
- **Climate Director: <name> tiene tareas manuales**
  — una zona solo tiene fuentes que nunca arrancan solas; activa *Encender este aparato
  automáticamente* o confirma el aviso.
- **Nadie escucha una petición de preacondicionamiento rechazada**
  — ninguna automatización escucha el evento de rechazo; importa el blueprint
  *Preacondicionamiento rechazado* (`precondition_refused.yaml`) y crea una
  automatización.
- **Climate Director: <name> fija una estación que excluye <count> tarea(s)**
  — la estación está puesta en una en la que una tarea configurada nunca puede
  funcionar; cambia la estación o la tarea.
- **Climate Director: <name> no puede leer <count> entidad(es)**
  — una entidad configurada no existe, se ha ido o no da un número; corrige la
  entidad o recupera el sensor.
- **Climate Director: <name> pide un modo que <count> aparato(s) no pueden ejecutar**
  — un rol pide un modo que el aparato no declara; cambia el rol o elige otro
  aparato.

## Limitaciones conocidas

- El modo sombra existe para que el director observe primero tu instalación
  unas semanas antes de poder conmutar nada. Juzga cada ronda con la prueba en
  modo sombra: lo que está probado en una casa aún no lo está en la tuya.
- Un aparato **sin circuito** puede tener su propio tiempo de reposo: el campo
  **Descanso antes de que este aparato pueda reiniciarse (segundos)**
  (`min_cycle_time` por fuente). No se rellena solo: ajústalo a mano en cada
  fuente sin circuito.
- Un sensor interior por zona: toda la zona sigue esa única lectura.
- El modo Dry no es una tarea propia del director.
- La lluvia cuenta como sí/no: no hay umbral.

## Casos de uso

La integración conoce tres formas:

1. **Gas por zona.** Cada zona tiene su propia caldera o estufa de gas como
   fuente.
2. **Un multi-split.** Varias zonas cuelgan del mismo circuito de aire
   acondicionado, con una prioridad por zona.
3. **La combinación.** Circuitos de climatización para las habitaciones,
   una fuente de calor compartida (una caldera, por ejemplo) para el resto.

## Glosario de la interfaz

Las pantallas y los botones usan las palabras de abajo. Están juntas aquí
porque el texto de arriba no las nombra todas literalmente.

| Palabra | Pantalla |
|---|---|
| Eliminar este circuito | Circuito de climatización |
| Eliminar este grupo | Grupo exclusivo |
| Eliminar esta fuente de calor | Fuente de calor compartida |
| Fuente de calor | Fuentes de calor compartidas |
| Eliminar esta abertura | Abertura |
| Abertura | Puertas y ventanas |
| Eliminar esta franja | Franja de silencio |
| Eliminar este residente | Residente |
| Eliminar esta fuente | Fuente |
| Eliminar este horario | Horario |
| Eliminar esta zona | Zona |

## Idiomas

La explicación bajo cada campo sigue el idioma de tu Home Assistant.
Incluidos: neerlandés, inglés, alemán, francés, español y árabe.

[![Invítame a un café en Ko-fi](https://img.shields.io/badge/Ko--fi-Invítame%20a%20un%20café-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Patrocinar en GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)
