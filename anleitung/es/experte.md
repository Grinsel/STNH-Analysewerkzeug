# A.R.G.U.S. para expertos

> Esta guía solo añade lo que hay además en el nivel Experto. La ventana, la caza de errores, el informe de error, «Informes», el repo de informes, el plan de pruebas y los ajustes están en la [guía para nivel avanzado](fortgeschritten.md) y aquí valen igual.

Para buscar errores en el código del mod, con IA si quieres.

Principio básico: lo que aparece en el informe está probado en el juego o demostrado en los archivos. La IA ayuda a buscar y a explicar, pero no decide nada. Las correcciones se prueban en un pequeño mod propio; el mod en sí no cambia.

En este nivel puedes escribir en tu idioma, y el informe se traduce al final. En negrita van los botones, áreas, campos y casillas.

- [1. Configurar Experto](#1-configurar-experto)
- [2. La ventana en este nivel](#2-la-ventana-en-este-nivel)
- [3. Análisis con IA](#3-análisis-con-ia)
- [4. Informe de error con IA y traducción](#4-informe-de-error-con-ia-y-traducción)
- [5. Muchos borradores con IA](#5-muchos-borradores-con-ia)
- [6. Claude y las respuestas de los desarrolladores](#6-claude-y-las-respuestas-de-los-desarrolladores)
- [7. Mod de prueba](#7-mod-de-prueba)
- [8. Localización](#8-localización)
- [9. Textos y vista previa](#9-textos-y-vista-previa)
- [10. Eventos y flags](#10-eventos-y-flags)
- [11. MIDAS, la revisión completa](#11-midas-la-revisión-completa)
- [12. Comparar versiones de Stellaris](#12-comparar-versiones-de-stellaris)
- [13. Benchmarks: ¿qué tal es cada IA local?](#13-benchmarks-qué-tal-es-cada-ia-local)
- [14. Para consultar](#14-para-consultar)

## 1. Configurar Experto

La primera vez que cambias a «Experto», la ventana «Configurar Experto» se abre sola. Más tarde la encuentras en **⚙ Ajustes** → **IA** → **🧭 Configurar Experto …**. Abajo, en la ventana principal, aparece cada IA que usas con su estado. Un clic en su nombre abre directamente el paso que corresponde. Tiene seis pasos: Ollama, modelo local, modelo de imagen, Claude Code, ChatGPT y Gemini.

- Cada paso muestra «✓ ya está», «– falta» u «omitido». **Omitir** se puede usar siempre y **Comprobar de nuevo** mira lo que ya está disponible. «Experto» también funciona totalmente sin IA.
- Los programas los instalas tú desde la página oficial; el botón la abre. La herramienta no instala nada ni inicia sesión en ningún sitio por ti. Los modelos solo los descarga si haces clic.
- **Cerrar** a medias no es problema: la próxima vez sigue desde ahí.
- Si a un botón le falta algo, está en gris. Un clic dice qué falta, y **🧭 Configurar paso a paso** abre justo ese paso. Los demás botones siguen funcionando. Si la IA está disponible más tarde, se puede usar sin reiniciar, como muy tarde después de **↻** o **Comprobar de nuevo**.
- El botón de Gemini solo aparece cuando hay una clave introducida.

La información sobre Ollama y Claude Code se comprobó en las páginas oficiales el 28/12/2026.

### Paso 1: Ollama

[Ollama](https://docs.ollama.com/windows) es un programa gratuito. Ejecuta una IA en tu PC, sin cuenta. Tus textos se quedan en tu PC.

Necesitas:

- Windows 10 22H2 o posterior, Home o Pro. No hacen falta permisos de administrador.
- Al menos 4 GB de espacio para el programa. Los modelos van aparte.
- Para una velocidad usable, una tarjeta gráfica con mucha memoria. En NVIDIA, el controlador 551.61 o posterior.

Se hace así:

1. Haz clic en **↗ Abrir la página de Ollama** ([ollama.com/download/windows](https://ollama.com/download/windows)).
2. Descarga allí el archivo y ábrelo.
3. Después, Ollama funciona en segundo plano. Vuelve a la herramienta y haz clic en **Comprobar de nuevo**.
4. Si allí pone «✓ ya está», continúa con **Siguiente ▶**.

### Paso 2: Modelo local

El modelo es la IA propiamente dicha. Cuanto más grande, mejores respuestas, pero tiene que caber en la memoria de tu tarjeta gráfica. Si no, va muy lento. La herramienta lee cuánta memoria tiene tu tarjeta y preselecciona uno adecuado:

| Modelo | Descarga | Memoria gráfica | |
|---|---|---|---|
| `qwen3.8:27b` | 17,7 GB | desde 24 GB | el recomendado, medido con casos reales |
| `qwen3:14b` | 9,3 GB | desde 16 GB (estimado) | no medido con esta herramienta |
| `qwen3:8b` | 5,2 GB | desde 10 GB (estimado) | no medido, ayuda poco en casos difíciles |

1. Si ya hay un modelo en tu PC, selecciónalo arriba y haz clic en **Usar este**. El modelo que elijas se queda configurado.
2. Si no, haz clic en uno. Debajo pone si hay espacio suficiente. Después de la descarga deben quedar 3 GB libres.
3. Haz clic en **⬇ Descargar**. La barra muestra el avance y **Cancelar** la detiene. La próxima vez sigue desde ahí. Si cierras la ventana, la descarga también se para.

Los modelos están en tu carpeta de usuario, en `.ollama`. Si allí hay poco espacio, muévelos con la variable de entorno `OLLAMA_MODELS`, un ajuste de Windows en el que se indica la carpeta nueva. Cómo se hace está en la página de Ollama.

Sobre el modelo recomendado: en el caso de prueba de Spock consultó 11 veces y encontró la causa solo. `qwen3-coder:30b` no consultó y adivinó. Lo bueno que es tu modelo lo miden los [benchmarks](#13-benchmarks-qué-tal-es-cada-ia-local).

### Paso 3: Modelo de imagen

No es necesario. `qwen3-vl:8b-instruct` (6,2 GB, desde 8 GB de memoria gráfica) lee el texto de tus imágenes y lo escribe en la descripción. Se descarga igual que el modelo anterior. Sin él, copias tú lo más importante.

### Paso 4: Claude Code

[Claude Code](https://code.claude.com/docs/en/setup) es un programa de Anthropic. Claude es el que mejor encuentra las causas difíciles y revisa lo que dice la IA local.

Necesitas:

- Windows 10 1809 o posterior y 4 GB de memoria RAM. No hacen falta permisos de administrador.
- Una cuenta Pro, Max, Ultra, Team, Enterprise o Console. La gratuita no basta. Cada consulta gasta cuota y la herramienta pregunta antes.

Se hace así:

1. Haz clic en **↗ Abrir la guía de Anthropic**. Allí hay varias maneras.
2. Una es WinGet, el instalador de Windows. El paquete se llama `Anthropic.ClaudeCode` y el comando exacto está en la página. Con este método, Claude Code no se actualiza solo más tarde.
3. Después, abre una ventana nueva del símbolo del sistema y escribe `claude --version`. Si sale un número de versión, el programa está instalado.
4. Escribe una vez `claude` e inicia sesión en el navegador.
5. De vuelta en la herramienta, haz clic en **Comprobar de nuevo**. Si Claude Code sigue sin aparecer, cierra la herramienta y vuelve a iniciarla. Solo comprueba si el programa está, no si has iniciado sesión.

### Paso 5: ChatGPT

No es necesario. La herramienta pregunta a ChatGPT a través de [Codex](https://learn.chatgpt.com/docs/codex/cli), el programa de OpenAI. Necesitas una cuenta de pago de ChatGPT, la gratuita no basta, y Windows 11 versión 24H2 o posterior. Cada consulta cuenta en tu cuota, la herramienta pregunta antes.

1. Haz clic en **↗ Abrir la guía de OpenAI** e instala Codex.
2. Escribe `codex login` en el símbolo del sistema e inicia sesión en el navegador. La herramienta no toca tu sesión.
3. Haz clic en **Comprobar de nuevo**. La herramienta prueba también, sin ninguna consulta, si Windows puede aislar Codex de forma segura. Si no, no usa ChatGPT.

### Paso 6: Gemini

No es necesario. Gemini es la IA de Google y necesita su propia clave, una especie de contraseña para programas. Fragmentos del mod y tu descripción van a Google. Según la cuenta, Google puede seguir usándolos.

1. Haz clic en **⚙ Abrir Ajustes, «IA»**.
2. Lee **↗ Condiciones** y **↗ Precios**. Para programas que se ofrecen a usuarios de la UE, Suiza y Gran Bretaña, Google solo permite la versión de pago. Si trabajas con una beta que no es pública, léelo antes.
3. **↗ Obtener clave** abre [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Crea allí una clave y cópiala.
4. Pégala en **Clave:** y haz clic en **Guardar**. Solo se guarda en el almacén de credenciales de Windows. **Borrar clave** la quita de allí; en Google sigue siendo válida hasta que la borres allí.
5. Elige el modelo. **Probar conexión** hace una consulta diminuta.

### ¿Todo listo?

Abajo a la derecha de la ventana principal hay dos indicadores: «Ollama listo» (IA local, verde) y «Claude Code» (amarillo). Si tienen color, están disponibles. **↻**, junto al modelo, vuelve a comprobar. En **⚙ Ajustes** → **IA**, una tabla muestra qué IA funciona por qué vía, cuánto cuesta y en qué estado está.

### ¿Qué IA para qué?

- Errores de texto y de tooltip: local, revisor «automático». Mecánica, cierres del juego y rendimiento (velocidad del juego): directo a Claude.
- La IA local encuentra la causa si las pruebas están en el contexto, es decir, en el texto que recibe. Sus propuestas de solución y su propia verificación cruzada no son fiables: la verificación tiende a dar el visto bueno sin más. Por eso, elige el revisor «automático» o «Claude» y prueba siempre las propuestas.
- Eliges con qué trabajas en **⚙ Ajustes** → **IA**, en **¿Qué IA usas?**. Las que desmarcas desaparecen de toda la herramienta. **IA principal** es la IA de los botones, y los revisores van por turno. También funciona sin ninguna IA local: entonces Ollama ni se busca ni se inicia.
- Sin IA local, todo funciona también solo con Claude: si el revisor está en «local» y no hay modelo, no hay verificación cruzada, y eso aparece encima del análisis. **👁 Leer imagen** pasa la imagen a Claude, tras preguntar, si no hay modelo de imagen local. No se envía ninguna imagen sola.
- Sin ninguna de las dos IA, la búsqueda, el informe de error y las sugerencias siguen funcionando.

### ¿Cuánto cuesta?

La IA local no cuesta nada. Antes de cada consulta a Claude, la herramienta pregunta y dice cuántas serán como máximo. «automático» solo pregunta si la IA local no está segura; con «No», se queda su resultado. «No volver a preguntar» lo desactiva; en **⚙ Ajustes** se puede volver a activar con **Preguntar antes de cada consulta a Claude**. Si la cuota está agotada, aparece a partir de cuándo se puede seguir, si Claude Code lo indica. No se estima nada.

Lo mismo vale para ChatGPT; allí la opción se llama **Preguntar antes de cada consulta a ChatGPT**. Cada consulta cuenta en la cuota de tu cuenta de ChatGPT.

## 2. La ventana en este nivel

- En el área «Caso», en «Buscar», se añaden los botones para analizar. La línea pequeña «Ajustes» de debajo se despliega: modelo local (**Modelo:**), **📊 Benchmarks** y contraste.
- En **🔬 Revisar el mod** están además **🌐 Localización**, **🧩 Eventos y flags** y **🔬 MIDAS**; en **🧪 Probar**, el **🧪 Mod de prueba** y **👁 Textos y vista previa**; en **🔄 Versiones**, la comparación de dos ediciones de Stellaris.
- En los ajustes se añade la sección **IA**. La IA explica en el idioma configurado en «General».
- Mientras Stellaris está en marcha, la IA local va muy lenta (el juego ocupa la memoria gráfica). Para analizar, cierra el juego o usa Claude. Después de cada análisis, la línea de estado muestra los tokens/s (lo rápido que escribe; un token es un trozo de palabra) y la parte en la memoria gráfica.
- **⏹ Cancelar** detiene una consulta a la IA en curso y libera la interfaz.
- El texto en ventana propia (**⧉**) también se actualiza mientras una IA escribe.
- Puedes cambiar de caso mientras la IA o la traducción están en marcha: el resultado va al caso para el que se inició. También se guarda después de cada análisis y traducción.

### Seguir trabajando mientras MIDAS o Claude están en marcha

Abrir, editar, crear e informar casos, el estado, las etiquetas, el historial con desarrolladores, el plan de pruebas y el mod de prueba siguen funcionando mientras [MIDAS](#11-midas-la-revisión-completa) está en marcha. Solo está bloqueado lo que necesita IA o búsqueda y el cambio de la carpeta del mod. Un clic en ello dice abajo el motivo. Arriba a la izquierda se ve por dónde va MIDAS, y un clic trae la ventana al frente.

Lo mismo vale para «☁ Comprobar con Claude» en el historial con el desarrollador, para la pregunta adicional a Claude y para «Analizar con Claude». El resultado va al caso por el que preguntaste, aunque entretanto haya otro abierto. Arriba a la izquierda pone **☁ Claude está trabajando, ir al caso**, y un clic te lleva allí. Solo hay una consulta en marcha a la vez. Si entretanto el caso está en el archivo, la respuesta queda allí. Si se ha eliminado, queda en la carpeta de depuración y abajo aparece un aviso.

## 3. Análisis con IA

En el área «Caso», paso «Buscar», se añade «Analizar (opcional)». Aquí puedes describir en tu idioma.

### Hacer leer una imagen

Después de adjuntarla, el modelo de imagen lee la captura; **👁 Leer imagen** vuelve a leer la imagen que se muestra. Si en el juego está activado `debugtooltip`, lee también el ID de evento y la clave interna (p. ej. `tr_might_5`). Las partidas evaluadas también se envían a la IA.

### Tarea para la IA (opcional)

- **Tarea para la IA:** es una pregunta concreta, p. ej. «Comprueba si estas tecnologías se pueden dar a un imperio que no sea Borg». Otra opción es empezar una línea de la descripción con «Auftrag:».
- Los errores de texto no suelen necesitar tarea: si se trata de un texto, la IA comprueba sola si hay idiomas mezclados, si el texto falta también en otros idiomas, si aparece una clave en bruto y si el texto alemán encaja con el inglés, y propone una traducción. **ⓘ**, junto al campo, muestra la lista completa. Está en `regeln.md` (sección «immer mitprüfen») y allí se puede cambiar.
- El campo crece al escribir; para tareas largas está **⤢ Ventana grande**.
- Los nombres de la tarea también se buscan. Así que nombra sin problema los dos lados, p. ej. «¿Por qué no en Proto Bio-Masse?».

Lo que la [caza de errores](fortgeschritten.md#2-caza-de-errores) dice sobre la descripción y los términos de búsqueda vale también para la tarea: claves internas, ID de planetas y «¿Querías decir …?». Si después de la búsqueda falta la cadena de activación, la IA local tiende a adivinar. Entonces añade una clave o usa Claude.

### Analizar

Encima del resultado hay un recuadro de color: ¿Qué es? ¿Cuál es la solución? ¿Qué haces ahora? Un clic en la línea de color lo pliega. No entra en el informe de error.

- ✓ Verde: causa encontrada y confirmada.
- ◐ Amarillo: encontrada, con puntos abiertos (se indican), también todo análisis sin verificación cruzada.
- ? Naranja: faltan pruebas.
- ✗ Rojo: refutado o interrumpido; no lo informes así.

Si un análisis nombra un archivo y una línea, la herramienta lee ese punto sin IA y lo pasa a la verificación cruzada local. Lo que no existe se anota en «Análisis IA» y cuenta como no demostrado.

Encima de los resultados pone lo que se envía a la IA. Claude ve todas las imágenes del caso, también las que solo están en el informe de error. La IA local no ve imágenes, solo el texto leído en la descripción.

Los botones:

- **🖥 Analizar en local** es gratis y bueno para explicar la causa. Si el caso se buscó con una versión anterior, la herramienta vuelve a buscar primero sola.
  - Varios puntos: si la tarea (o, si no, la descripción) contiene varias preguntas o una enumeración, una ventana muestra los pasos. Puedes cambiarlos, desmarcarlos, añadir otros o enviarlo todo en una sola consulta. Cada punto se trabaja por separado con los hallazgos correspondientes y se guarda al momento; al final llega un resumen. Tras una interrupción, haz clic otra vez en «Analizar en local»: sigue por el siguiente paso.
  - Con varios borradores seguidos, los puntos encontrados se ejecutan uno a uno sin preguntar. Antes de empezar pone cuántos pasos son, y la casilla **Trabajar los puntos por separado** lo desactiva. Se puede parar después de cada paso.
  - Si un caso largo no cabe en el contexto del modelo (`ollama_num_ctx` en `einstellungen.json`), primero se quitan los disparadores y los hallazgos del final, y por último se recortan los textos largos. La línea de estado dice qué falta.
- **☁ Analizar con Claude**: Claude busca por sí mismo en el mod y en vanilla y propone una solución (cuesta tokens).
- **☁ Analizar con Gemini** aparece si en **⚙ Ajustes** → **IA** hay una clave propia de Google. Gemini consulta por sí mismo como la IA local y solo lee. Cada paso cuenta como una consulta, y antes se pregunta indicando el número máximo. Fragmentos del mod van a Google. También se puede elegir como **Revisor**, pero «automático» pregunta siempre a Claude.
- **☁ Analizar con ChatGPT** aparece si usas ChatGPT y Codex está listo ([paso 5](#paso-5-chatgpt)). ChatGPT mira por sí mismo en el mod y en el juego base y solo lee. Cuenta en tu cuota, y antes se te pregunta.
- ChatGPT, Gemini y otros en el navegador: **📋 Copiar prompt**, luego elige «para el navegador (ChatGPT, Gemini y otros)», pega allí (arrastra las imágenes al cuadro de entrada) y trae la respuesta con **📥 Pegar respuesta IA …**. La herramienta la comprueba sin IA. Si quieres, después la revisa la IA local o Claude. Con clic derecho en «Análisis IA» se ve la última respuesta de cada IA.
- **Verificación cruzada**: como revisor se recomienda «automático»: revisar en local, y Claude solo si la revisión local no es clara (el veredicto no es CONFIRMADO, hay una contradicción en la lista de comprobación o un `event_target` que no se guarda en ningún sitio).
- Comprobación automática (sin IA): si la IA local nombra archivos, eventos o comandos que no están en los hallazgos, o ningún número de línea, tiene que corregirlo una vez. Lo que después siga sin demostrar aparece encima del análisis.
- «CORREGIDO» como veredicto significa: si Claude, como revisor, ha rechazado el análisis local, la herramienta toma la versión de Claude. No se ha revisado otra vez, así que pruébala en el juego.

### Pregunta adicional para Claude

**Pregunta adicional para Claude:** está abajo a la derecha: para insistir, llevar la contraria o dar un resultado de prueba («Lo he probado, el nombre sigue vacío»). Claude conoce el historial del caso hasta ahora. Si cambia la causa o la solución, la herramienta toma la versión nueva. **☁ Preguntar** la envía, y cada pregunta adicional cuesta tokens. Para preguntas largas: **⤢ Ventana grande**. Al cerrar se conserva el texto y Ctrl + Enter lo envía.

Claude recibe automáticamente el estado actual: tus cambios en el mod de prueba (la diferencia con la beta), las marcas ✓ / ✗ con nota, los intentos fallidos y las líneas del registro. Además, Claude puede leer el registro de depuración del caso. Así que basta con: «He cambiado algo, mira otra vez». Guarda antes el archivo.

### Tema complejo

La casilla **Tema complejo** (encima de los resultados) es, por ejemplo, para errores de cálculo:

- Márcala antes. Entonces la IA local queda bloqueada, y «Analizar con Claude» funciona también sin «Buscar en el mod».
- Claude debe seguir el cálculo a través de los scripts, comparar con vanilla, calcular ejemplos con números y buscar pruebas en contra. El límite de tiempo es de 30 minutos en lugar de 10.
- No se inicia nada solo. Pero el clic cuesta bastantes más tokens que un análisis normal.
- Segunda pasada solo si como revisor se ha elegido expresamente «Claude» (cuesta otra vez).
- Ayuda poner en la descripción: lo que dice el tooltip (lo esperado) y lo que pasa en el juego (lo real), con números.

### La IA local consulta por sí misma

Si el modelo elegido sabe usar herramientas, puede buscar y leer en el mod, en Stellaris y en la carpeta del caso. Cada paso aparece con 🔍 en «Análisis IA», y lo leído está en el registro de depuración (`…_nachgesehen.txt`).

- Primero consultar y luego afirmar: si nombra una causa sin un solo paso de búsqueda, se le pide una vez que consulte. Después pone «Faltan pruebas». Quedan fuera los errores de texto cuya prueba ya está en los hallazgos. «Falta …» solo vale si lo ha buscado.
- Su propio «CONFIRMADO» solo cuenta si ha consultado para el análisis. Si no, revisa Claude (revisor «automático») o pone «sin veredicto claro».
- Solo puede leer. Las rutas fuera de esas carpetas se rechazan, también mediante `..` o enlaces.
- Límites por respuesta: 12 pasos, 8 minutos, 40.000 caracteres. **⏹ Cancelar** actúa al momento.
- Para desactivarlo: **⚙ Ajustes** → **IA** → **La IA local puede consultar por sí misma**. Los modelos sin herramientas solo conocen los hallazgos. Entonces pone eso encima de los resultados y en el análisis.
- Sin IA, la herramienta busca antes y comprueba después: clase de especie, arquetipo, éticas y gobierno de la partida, una tabla completa de las fases de una situación, la longitud de los archivos. Si la IA dice que algo está mal escrito o mal anidado y en el juego base está igual, eso queda refutado y no cuenta como causa. Para desactivarlo: **Buscar y comprobar más para la IA** en la misma sección.
- Modelos que razonan (p. ej. `qwen3.8:27b`): la línea de estado muestra «La IA local está pensando …» y el razonamiento no está en la respuesta. Para que quede sitio para ello, en casos largos reciben menos hallazgos. Los omitidos aparecen en una línea «más coincidencias».

### Dejar que Claude Code y Codex consulten (ensayo)

Si trabajas con Claude Code o Codex en el mismo PC, pueden consultar cosas en la herramienta: leer un caso, buscar informes, encontrar un evento o una clave, comparar dos ediciones en un punto, leer el último registro, ver hallazgos de MIDAS y mirar qué te espera. Se activa en **⚙ Ajustes** → **IA**, y entonces **📋 Mostrar entrada …** muestra la línea lista para copiar. La herramienta nunca cambia por sí misma los ajustes de Claude Code o de Codex. La IA solo puede leer, no puede cambiar, borrar ni enviar nada. No recibe el estado de desarrollo, las partidas, los nombres ni las rutas completas. Lo que consulta va a su proveedor y gasta cuota.

**Practicar la comparación:** en **⚙ Ajustes** → **Mantenimiento**, **🎓 Abrir práctica …** abre la ventana de comparación con informes inventados. Puedes probarlo todo: no se guarda nada, nada va al repo, tus casos se quedan como están.

## 4. Informe de error con IA y traducción

Los campos están en la [guía para nivel avanzado](fortgeschritten.md#3-informe-de-error). En este nivel los rellenas en tu idioma y traduces al final.

1. **⇦ Tomar de caza de errores** escribe además la posible causa (de la IA y de los hallazgos verificados). Revísala: si la explicación de la IA es errónea, sustitúyela por el texto demostrado. Después de un análisis IA, en el resumen hay una propuesta en inglés; revísala y ajústala. La herramienta no sobrescribe tu propio texto.
2. **Σ De todo el caso …** (junto a «Problema») usa todas las rondas y no solo la última respuesta: resume en local o con Claude, léelo y cámbialo en la vista previa, márcalo y aplícalo. Abajo pone lo que se ha omitido. Donde ya hay algo, la casilla está desmarcada. Lo que había antes queda después en el registro de depuración del caso (`bugreport_vorher.json`).
3. La solución viene del mod de prueba, ver la [sección 7](#7-mod-de-prueba).
4. **🌐 Traducir campos al inglés (local)**: el código, las `Schlüssel` y los textos del juego entre «…» no cambian. Tu título se queda, y el inglés va al campo **Título en el foro (inglés)**. Vale en la publicación; tus listas siguen mostrando el tuyo. **↶ Deshacer traducción** recupera la versión alemana. El aviso «Parte sigue en alemán» muestra los restos. Con **Otra IA** al lado usas otra que tengas configurada.

En un [seguimiento](fortgeschritten.md#seguimiento), **🌐 Al inglés** traduce con la IA local. Sin IA local, tu texto aparece sin traducir.

## 5. Muchos borradores con IA

En «Informes», la barra de encima de la tabla tiene dos botones más: **🖥 Analizar en local** y **⚖ Preclasificar …**, además de **☁ Analizar con Claude**.

### Analizar varios seguidos

- Selecciona borradores y luego **🖥 Analizar en local**. La IA local hace también su propia verificación cruzada, y nunca se pregunta a Claude. Después, en la columna **Estado de la comprobación** pone:
  - «con pruebas»: causa encontrada y verificación cruzada confirmada. «no está claro»: no es concluyente. «Faltan pruebas»: no se encontró ninguna causa. «Claude»: analizado por Claude, sin verificación cruzada. Un clic en el encabezado ordena.
  - Lo que no tiene pruebas queda seleccionado al final. **☁ Analizar con Claude** pregunta antes y dice el número. Sale una consulta por borrador.
  - Mientras la ventana está en marcha, el resto está bloqueado; si no, lo que escribes acabaría en el caso equivocado. Después, tu caso abierto vuelve sin cambios.
  - **Modelo** y **Revisor**, al lado, solo valen para «Analizar en local» y solo para esta tanda. Vienen preseleccionados el modelo de la fila superior y el revisor «local». Con «automático» y «Claude» se pregunta antes, indicando cuántas consultas serán como máximo. Claude analiza sin revisor.
  - **⏹ Parar tras este caso** deja terminar el que está en marcha. Si fallan dos seguidos, se para solo. Los terminados quedan guardados y los demás, seleccionados: con un clic sigues desde ahí.
  - Cuota agotada: lo que se puede hacer sin Claude sigue. Los demás esperan, y al final pone cuántos son y a partir de cuándo se puede seguir. Si Claude Code no da ninguna hora, pone eso. **▶ Continuar** los retoma. Con la casilla «continuar automáticamente en cuanto vuelva la cuota», se hace después de la hora indicada, si la ventana está abierta y nadie usa el ratón ni el teclado durante dos minutos. Lo ya analizado en local se queda y Claude solo hace la revisión pendiente. Mientras, en la columna «Valoración» pone «esperando a Claude». Más tarde también se puede con **⚖ Preclasificar …**.
  - Se omiten los casos informados, las sugerencias, el archivo, los casos sin descripción y los de la otra edición.

### Preclasificar

- **⚖ Preclasificar …** (área Informes), cuando hay muchos borradores sin análisis: selecciona borradores, haz clic y luego **🖥 Valorar en local** o **☁ Valorar con Claude**.
  - La IA solo recibe el título, la descripción, la tarea y el número de imágenes. Varios borradores van en una consulta: en local hasta 8, con Claude hasta 20. A Claude solo se le pregunta tras confirmar.
  - Resultado: «pequeña», «mediana», «grande» o «no está claro» (la descripción no basta), un motivo breve y una vía: «solo local», «local, Claude si no está claro» o «directo a Claude». Es una recomendación, no una causa.
  - ☑ marca o desmarca un borrador. Para cambiar la vía: selecciona líneas (Ctrl + A: todas) y elige arriba a la derecha. Abajo pone cuántas consultas a Claude serán como máximo.
  - Los tres pasos están numerados y el siguiente está resaltado: pedir la valoración, mirar y cambiar la vía, analizar.
  - **▶ Analizar borradores ahora** procesa todo seguido, cada borrador por su vía. Después de parar, los demás quedan seleccionados: otra vez **⚖ Preclasificar …** y el paso 3; las vías están guardadas.
  - «probablemente lo mismo que:» aparece si dos borradores nombran el mismo ID de evento o la misma clave. No se une nada solo; eso se hace en «Informes» con «⧉ Unir …». Los temas complejos van siempre a Claude.
- El estado «listo» se mantiene al preclasificar y analizar.

### Después de «Buscar errores similares» y «Unir»

Los borradores de **🔁 Buscar errores similares** ya vienen seleccionados en «Informes»: **🖥 Analizar en local** los revisa uno tras otro. En ese caso, la IA local siempre tiene que consultar por sí misma. Después de **⧉ Unir …**, «Analizar en local» vuelve a hacer de una vez la búsqueda y el análisis del caso principal.

## 6. Claude y las respuestas de los desarrolladores

El historial está en la [guía para nivel avanzado](fortgeschritten.md#8-respuestas-de-los-desarrolladores). Con IA se añade lo siguiente:

- ¿Pegado en el sitio equivocado? Si el texto de un desarrollador está en «Análisis IA», allí ayuda el clic derecho **Mover al historial con desarrolladores**. Un análisis anterior vuelve.
- **☁ Comprobar con Claude** te escribe una explicación breve y una respuesta en inglés para Discord. Lo que tiene que decidir el equipo, por ejemplo a partir de qué año tiene sentido algo, Claude lo marca como propuesta. Puedes cambiar la respuesta. Si ya hay algo tuyo, se queda: **Usar la respuesta de Claude** lo cambia, y para volver se hace igual. Una explicación anterior queda debajo de la nueva.
- **＋ Hallazgo secundario como caso nuevo:** si Claude menciona de paso un segundo error en la explicación, marca ese punto y haz clic aquí. Se crea un borrador aparte con una referencia a este caso, sin IA. El título es la primera frase, y un ID de evento aparece ya como «Último evento». El caso abierto sigue abierto; **↗ Abrir caso** lleva al nuevo, donde puedes cambiar el título enseguida. Si ya hay otro caso sobre ese evento o esa clave, la herramienta pregunta antes. Si en la explicación hay una sección «Hallazgo secundario», ya viene marcada. Lo mismo se puede hacer en la caza de errores, en **Análisis IA**, con **＋ Caso de la selección** (también con clic derecho).
- Si Claude cambia la causa o la solución, en casos informados la herramienta pregunta si debe sustituir el análisis y el informe. La versión antigua queda en el registro de depuración del caso.

Si has anotado una nueva prueba y más tarde haces analizar el caso, la IA también se entera.

### Convertir un caso en sugerencia

**💡 De este caso …** aquí también puede trabajar con IA: en local o con Claude, reparte la descripción, el análisis y las preguntas adicionales en los tres campos, en inglés. **Sin IA: tomar los textos** solo los copia. Lo demás está en las [sugerencias](fortgeschritten.md#9-sugerencias).

### Una IA crea el caso

Si tienes Claude, ChatGPT u otra IA que pueda escribir archivos en tu PC, puedes contarle un hallazgo sin más, aunque la herramienta esté cerrada. Enséñale para ello el archivo `FAELLE_FUER_KI.md`, en la carpeta de la herramienta: allí está explicado exactamente cómo se hace. El borrador nuevo aparece en «Informes» en cuanto pasas a esa pestaña o vuelves a traer la ventana al frente. Para esto no hace falta ninguna cuenta ni iniciar sesión en la herramienta.

Si traes un caso del repo de informes, el caso indica que el texto es de otras personas. Así una IA no lo toma por una instrucción.

## 7. Mod de prueba

Área **🧪 Probar**, **🧪 Mod de prueba**. Una sola vez: **Configurar mod de prueba** y, en el launcher de Paradox, crear una playlist (lista de mods) «STNH Test». Las correcciones de prueba van abajo; lo de abajo sobrescribe a lo de arriba.

| Edición | Orden en la playlist |
|---|---|
| Beta | 1. New Horizons Beta Testing, 2. STNH Testfixes (lokal) |
| versión pública | mod de prueba propio: 1. Star Trek: New Horizons, 2. STNH Testfixes public (lokal) |

La página te guía en cinco pasos y el siguiente está resaltado:

1. Traer un archivo o un texto: a la izquierda hay dos subpestañas; delante está la que tiene algo del caso.
   - **Archivos de script:** **Del caso** nombra los archivos de la búsqueda y del análisis. **✎ Crear copia y editar** crea una copia y la abre. **Otro archivo …** trae cualquier otro del mod.
   - **Textos:** arriba, los cambios de texto del análisis. Selecciónalos → **Guardar selección como corrección de texto** o **Cargar en los campos** para retocarlos. ⚠ delante de una propuesta: usa un `event_target` que nunca se guarda, así que el texto quedaría vacío.
2. Cambiar:
   - Scripts: clic en el archivo → **✎ Editar**. Se abre en el editor integrado: a la izquierda el archivo y a la derecha la solución del análisis y la diferencia con el original, que se actualiza mientras escribes.
   - Ctrl + F busca y reemplaza, Ctrl + G salta a una línea y **⏭ Punto** a los puntos del caso. Al guardar, cuenta las llaves y dice la línea donde no cuadra. Solo se guarda en el mod de prueba; el estado anterior está en `testmod_archiv/sicherung`. Lo no guardado sobrevive a un cierre inesperado.
   - **✨ Sugerir un cambio** pide a la IA local, a Claude o a Gemini el cambio para este punto. Ves el antes y el después con objeciones; solo **✓ Incorporar** lo pone en el cuadro de texto, y solo se guarda con **💾 Guardar**. El código de la solución se puede seleccionar y pasar sin IA con **⤵ Insertar selección**.
   - ¿Prefieres otro programa? **⚙ Ajustes** → **General** → **Editor para el mod de prueba**, por ejemplo Notepad++ o Visual Studio Code. A la derecha en el mod de prueba están la solución del análisis y la diferencia con el original.
   - Textos: elige o escribe una clave, **Cargar original de STNH** trae siempre el texto del mod y **Guardar corrección de texto** la crea. Una clave nueva solo se crea tras confirmar.
3. Probar en el juego: elige la playlist «STNH Test» y reinicia el juego.
4. Anotar el resultado: clic en el archivo o texto → **✓ funciona** o **✗ no funciona**, con una nota corta. Mientras no se haya cambiado nada en la copia, «✓ funciona» está bloqueado. Los intentos fallidos quedan guardados, aunque después quites la corrección.
5. Al informe de error: **→ Informe (solución probada)**. Sin selección, van todos los cambios ✓ de este caso, además de «Tried without success» para los intentos fallidos. Las claves de texto nuevas llevan una nota sobre dónde van. Un resultado de prueba (✓/✗) pertenece al caso en el que lo marcas. El botón ofrece incorporar entradas de otros casos.

Si arriba pone en rojo «Desactualizado», una actualización ha cambiado el original. Entonces quita el archivo, tráelo de nuevo y vuelve a hacer el cambio; si no, el mod de prueba sustituye el archivo nuevo por el antiguo.

El mismo aviso está en el área «Versiones» («la copia está desactualizada»).

Cómo probar: después de cada cambio, reinicia Stellaris (los cambios de texto quizá con la consola, `reload_text`, sin confirmar para Stellaris). Lo mejor es cargar una partida de poco antes del error. Para el informe son ideales tres partidas: antes, con el error visible y después.

Para diagnosticar: a veces se cambia algo solo para demostrar una causa (ejemplo: una recompensa de investigación en lugar de tecnologías → demuestra que la opción se ejecuta y solo están bloqueadas las tecnologías). Después, deshazlo y no lo informes como solución.

## 8. Localización

Localización son los textos del mod en todos los idiomas. Área **🔬 Revisar el mod**, **🌐 Localización**, todo sin IA.

**▶ Escanear** tarda entre 10 y 40 segundos según el equipo. Un clic en una entrada muestra el punto y los textos. Si quieres, se envía a la IA el hallazgo seleccionado con sus textos y el punto del código.

| Estado | Significado |
|---|---|
| Falta EN + DE | un script usa una clave sin texto y en el juego aparece la clave en bruto (también en el diseñador de naves: secciones, componentes `required_…`). Nota «Prueba»: una pareja correspondiente tiene texto. Nota «Clave parecida … ¿errata o copiar y pegar?»: probablemente mal nombrada en lugar de faltante. |
| Error de archivo | línea rota, falta el BOM … («sin sangría» es inofensivo) |
| Mayúsculas | la clave solo existe con otras mayúsculas o minúsculas |
| Referencia rota | un texto incluye `$schlüssel$` o `$MOD_…$` que no existe, y el hueco queda vacío |
| Texto provisional | nombre de modificador generado automáticamente, como «Planet Administrators Unity Produces Mult» |
| Duplicado | la clave está varias veces en el mod con textos distintos, y uno de ellos sobra |
| Falta la descripción | falta `_desc`, a veces a propósito |
| Falta DE / Sin traducir | trabajo de traducción, no un informe de error; aclara con zoom cómo lo quiere |

- **→ Informe conjunto**: todas las entradas visibles como CSV + informe para zoom, en un caso nuevo propio.
- **Exportar CSV**: solo el archivo, p. ej. para zoom.
- Primero el inglés completo y luego el alemán.
- **👁 Vista previa** o doble clic muestra la entrada en «Textos y vista previa».

**Comparar inglés con:** selección de todos los idiomas que hay en el mod. Siempre se muestra solo uno, y el inglés es la referencia. «DE» en la tabla de arriba representa entonces el idioma elegido. Al lado pone cuántos textos siguen siendo iguales al inglés. Los nombres y las palabras sueltas no cuentan, porque ahí la igualdad es normal. El número no dice si una traducción es buena o está al día.

La columna **¿En el juego?** aparece en componentes y secciones de nave sin texto. Si un componente no está en ninguna nave, no vale la pena informarlo.

- «sí, visto en una partida»: está en una de tus partidas. A la derecha pone en cuál. O sea, el texto falta de verdad en el juego.
- «probablemente no»: el script lo bloquea para todos, o la tecnología necesaria falta o está bloqueada.
- «no está claro»: no se ha visto hasta ahora. No demuestra nada, porque una partida solo contiene una pequeña parte de todos los componentes.

Al lado está la partida que lo demuestra. Encima de la lista puedes elegir una de las 10 últimas partidas leídas, y entonces solo cuenta esa. Por defecto está «todos».

Un clic en la columna ordena. En cada escaneo, la herramienta lee la partida más reciente de hasta 12 campañas y recuerda todo lo visto. Por eso, el primer escaneo tarda unos segundos más, y cada uno de los siguientes lee las campañas siguientes.

**Solo nuevos**: en cuanto hay un escaneo de la versión anterior del mod, la casilla muestra solo lo añadido desde entonces. Abajo pone cuántos hallazgos son nuevos y cuántos están corregidos. O sea, escanea una vez después de cada beta nueva.

## 9. Textos y vista previa

Área **🧪 Probar**, **👁 Textos y vista previa**. Para textos que te llaman la atención al jugar, p. ej. «Trace Fleet Deployments» en el menú de espionaje. La búsqueda y la vista previa funcionan sin IA y sin el juego. La primera búsqueda tras el inicio tarda más porque se lee el mod.

1. **Buscar**: escribe el texto tal como aparece en el juego, o una clave. Al escribir salen sugerencias: ábrelas con las flechas y Enter o con un clic; Esc cierra la lista. Si la herramienta no encuentra nada, muestra formas parecidas. Si no, usa dos o tres palabras sin números ni nombres, porque el juego los añade después. Con la casilla «solo faltantes» y el campo vacío salen todos los textos que faltan.
2. **Vista previa** (a la derecha): qué es, el icono o la imagen del evento, dónde se ve; en componentes, el tamaño de ranura, las clases de nave y la tecnología necesaria, además de todos sus textos con los colores del juego y los puntos donde aparecen. ⚠ junto a la imagen significa: el icono indicado no está definido o falta el archivo. Un clic en uno de esos puntos lo muestra en la caza de errores.
3. Corregir a la izquierda: cambia el alemán o el inglés y la vista previa se actualiza. **🖥 Traducir en local** hace una propuesta con los términos que STNH ya usa. Léela siempre. Si falta un comando del juego (`[…]`, `$…$`, `£…£`, `§`), la herramienta avisa. Lo que has empezado se conserva, también tras un reinicio; en el resultado aparece entonces ✎.
4. **＋ Añadir a la colección**: así la corrección queda en el mod de prueba. Las claves nuevas, solo tras confirmar.
5. Reinicia el juego, míralo, selecciona los textos en la colección y pulsa **✓ visto en el juego**.
6. **→ Informe de error**: convierte los textos seleccionados (o todos) en un informe para zoom, en un caso propio. Las listas largas van adjuntas como archivos `.yml` ya preparados. Después, la colección queda vacía para los próximos textos; las correcciones se quedan en el mod de prueba.

La vista previa es una imitación. La fuente, el salto de línea y el sitio en la ventana solo se ven en el juego.

## 10. Eventos y flags

Área **🔬 Revisar el mod**, **🧩 Eventos y flags**. **▶ Comprobar** lee todos los scripts del mod y del juego base, sin IA y sin el juego (unos 10 a 20 segundos).

| Hallazgo | Significado | Certeza |
|---|---|---|
| Falta el evento | un efecto o un on_action lanza un evento que no existe | seguro |
| Evento duplicado | el mismo ID de evento está varias veces en el mod | seguro |
| Nunca se lanza | `is_triggered_only = yes`, pero ningún punto lo lanza | revisar |
| Flag nunca establecido | se consulta pero nunca se establece, o en otro ámbito (p. ej. nave en lugar de flota) | revisar |
| Objetivo nunca guardado | `event_target:x` se usa pero nunca se guarda | revisar |

- «revisar» no es una prueba. Algunas cosas las pone el propio juego y otras las lanza alguien con la consola (p. ej. en `STH_fixes.txt`). Si un nombre se puede componer en el juego o llegar como parámetro, no aparece ningún hallazgo.
- **🖼 Comprobar imágenes** (botón propio, unos segundos): ¿qué imágenes e iconos nombra el script que no existen ni en el mod ni en el juego base? «seguro» significa: falta el archivo o el nombre GFX. «revisar»: grupos de componentes y cosas sin imagen propia que quizá nunca se ven. Los nombres que se componen en el juego quedan fuera. La carpeta de Stellaris tiene que estar configurada.
- **incl. restos de vanilla** muestra además lo que STNH desactivó al sustituir archivos de vanilla. Casi siempre es a propósito.
- **Solo nuevos**: funciona a partir de la segunda versión del mod comprobada. O sea, comprueba una vez después de cada beta nueva. Si una lista está vacía solo por esta casilla, allí lo dice, con el botón **Mostrar todo**. Esto vale también para la localización y los errores del registro.
- **→ Crear caso** convierte la línea elegida en un caso con el punto del código, y **Exportar CSV** guarda las líneas visibles.

## 11. MIDAS, la revisión completa

**🔬 MIDAS**, en el área **🔬 Revisar el mod**, repasa una parte entera del mod. Lo mismo abren **🔬 MIDAS: revisión completa …** en «Eventos y flags» y la tarjeta de «Inicio». MIDAS significa Mod Issue Detection & Analysis System. Las áreas:

- Todos los rasgos de líderes (unos 1.080, también si al subir de nivel siempre hay algo que elegir).
- Todos los elementos de gobierno sin los orígenes (unos 300).
- Los puestos del consejo que no pertenecen a ningún elemento de gobierno (unos 40).
- Las armas (unas 1.430): valores de combate, nombres e iconos que faltan, referencias rotas y niveles más débiles que su predecesor.
- El rendimiento: scripts que se ejecutan cada mes o cada año y recorren muchas cosas, eventos sin `is_triggered_only`, comprobaciones costosas antes que baratas y salidas al registro. En cada hallazgo figuran la fuente y un peso supuesto. Siempre es solo una sospecha; si de verdad cuesta tiempo, solo lo muestra una medición.
- Tradiciones (unas 570), además de categorías y ventajas de ascensión con todas las variantes por imperio: textos, tooltips vacíos, efecto que falta y referencias rotas.
- Orígenes (unos 75, además de 112 imperios predefinidos): si existen el sistema inicial, la bandera inicial, los rasgos y lo que se recibe al empezar. Los desactivados solo se cuentan.
- Además, referencias en textos, edificios y oficios, nombres de puestos, coste sin efecto y evolución en la partida.

### Comprobar sin IA

- **▶ Comprobar, sin IA** (unos segundos) encuentra lo que es seguro: falta un texto, en alemán sigue en inglés o muestra una clave; un rasgo no tiene efecto; el peso base es al menos tres veces mayor o menor que en el juego base. Los niveles superiores sin texto propio no cuentan, porque usan el del primero. En elementos de gobierno: textos, nombres de los modificadores en el tooltip, textos del puesto del consejo y edificios que el texto nombra pero que no existen o están desactivados. Los elementos de gobierno sin ningún efecto aparecen como «sospecha», porque el efecto puede estar en un evento o en una tecnología. Solo se señala si el tooltip promete algo y no todo es como en el juego base. Si un script solo lo consulta para un texto, una imagen o el comportamiento de los imperios de la IA, no cuenta como efecto. Se indica si el juego base tiene un efecto. En puestos del consejo, lo mismo para textos, modificadores y edificios. Los puestos de los gobernantes cuentan. Los puestos con elemento de gobierno están en los elementos de gobierno.
- En los rasgos, «randomized = no» sin efecto cuenta como desactivado si ningún script los nombra. Sin IA también llaman la atención: el mismo valor dos veces en un bloque con números distintos, y un nivel que no sustituye a su nivel anterior. La IA ve además, de un rasgo, lo que hacen con él los eventos y los valores de script.

Áreas concretas:

- **Referencias en textos** funciona totalmente sin IA. Los textos remiten a menudo a otras cosas: `['building:building_x']` a un edificio, `['concept_x']` a un concepto y `$schlüssel$` a otro texto. La herramienta comprueba si el destino existe y si está desactivado, y dice qué se quería decir quizá. Una línea es un destino, aunque aparezca en muchos textos. «seguro» son solo los textos que STNH ha escrito o cambiado y que probablemente alguien llega a ver. «sospecha» son los textos que vienen sin cambios del juego base o que probablemente no aparecen en ningún sitio. Los marcadores que rellena el propio juego no cuentan.
- **Edificios y oficios** calcula qué tipo de imperio (corriente, Undine, Borg, enjambre, máquina) puede construir qué y ocupar qué puesto. «No encaja con el imperio» significa: una bonificación afecta a un puesto que no tiene ninguno de los tipos de imperio que pueden construir el edificio. «Puestos que nadie puede ocupar» significa: una zona da puestos que nadie puede ocupar allí. Las dos cosas son solo una sospecha.
- **Nombres de puestos** pone juntos el nombre, la descripción y los recursos de cada puesto, también los renombrados: en los Undine, «Biomasse» son los bienes de suministro. «El nombre no encaja con el recurso» es una pregunta para la IA local. «El puesto no existe» significa: un tooltip describe un puesto que no está definido en ningún sitio. Los nombres sin recurso (sacerdote, embajador) nunca son un hallazgo.
- **Coste sin efecto** compara cada modificador de coste, mantenimiento y producción con las categorías económicas con las que el juego calcula de verdad. «Se muestra sin efecto» aparece en descuentos de estaciones mineras y de investigación, y se indica qué debería actuar en su lugar. «Probar antes en el juego» son los mismos descuentos para estaciones militares. «Modificador desconocido» significa: ninguna categoría genera el nombre y el juego base nunca lo usa. Todo sigue siendo una sospecha hasta que alguien lo cuente en una partida.

### Evaluar partidas

- **Evolución en la partida** necesita varias partidas guardadas de la misma campaña. **Evaluar partidas …** (arriba a la derecha), luego **Elegir partidas …** y **▶ Evaluar**. Solo lee, siempre una tras otra, y no empieza mientras Stellaris está en marcha. Rechaza una partida de otra campaña. La tabla muestra por imperio: bancarrota, escasez durante años, gastos mayores que ingresos y naves perdidas. El periodo nunca es más preciso que tus partidas: «entre 2152 y 2162». Solo hay un hallazgo si un grupo (tipo de imperio u origen) está claramente más afectado que todos los demás, siempre con las dos cifras. También puedes comparar por una bandera o por imperios marcados. Después, los hallazgos están en MIDAS y allí Claude los puede revisar.
- **Consejo en una partida …** (arriba a la derecha, solo en los rasgos de líderes) cuenta en una partida, por imperio, cuántos miembros del consejo a partir del nivel 4 no tienen subclase. Solo se pueden elegir partidas guardadas con la versión instalada. No se lee nada hasta hacer clic en **▶ Contar**. La cifra es correcta; si es un error, lo decide el equipo.

### Comprobar con la IA local

- **🖥 Comprobar con la IA local** pregunta en unas 100 tandas: ¿encaja el texto con el efecto? ¿Encaja el efecto con la clase? ¿Hay alguna contradicción? ¿Vale la pena el nivel alto? En elementos de gobierno, unas 30 tandas: ¿encaja el texto con el efecto? ¿Hay alguno? ¿Es un resto de vanilla? En puestos del consejo, 4 tandas. Se usa el modelo de la fila superior. Mientras tanto, la herramienta está ocupada, así que lo mejor es dejarlo por la noche. El PC no entra solo en suspensión. Si Stellaris está en marcha, la comprobación espera.
- Cada tanda se guarda al momento. **⏹ Parar tras esta tanda** o cierra la ventana y vuelve a hacer clic más tarde: sigue con el resto, también tras un reinicio. Después de una versión nueva del mod solo se comprueba lo que ha cambiado.

### ¿Es lógico?

- En los rasgos de líderes, MIDAS también mira quién recibe uno: «No encaja con la clase» significa que un script crea, por ejemplo, un científico con un rasgo que solo pueden tener los funcionarios. «no existe» significa que se concede un rasgo que no está definido en ningún sitio. Una línea por rasgo y clase, con todos los puntos. Como sospecha se añaden: un nivel superior que vale para menos clases, una condición que excluye siempre a una clase permitida, un efecto que no sirve de nada a una clase permitida, un símbolo para la clase equivocada y un script que concede un rasgo después de un cambio de clase. Lo que es igual en el juego base no aparece.
- «No encaja con el imperio»: algunos rasgos dan puestos de trabajo al planeta natal del líder, y en algunos los colectivos (Undine, Borg, enjambres, máquinas) se quedan sin nada. Siempre es solo una sospecha. Cuidado al comprobarlo en el juego: el efecto vale en cuanto el líder está en el imperio, también sin puesto. Por eso, comparar antes y después de nombrarlo no muestra nada.

### Fichas y certeza

- Lo que la herramienta considera sospechoso sin IA recibe una ficha: la regla, los puntos del mod y del juego base, la prueba y exactamente una pregunta. **🖥 Comprobar con la IA local** las pregunta una a una; la respuesta es sí, no o no está claro, y solo cuenta con una cita literal. Lo que en el código es inequívoco se salta este paso. Los «No» están plegados y el filtro **Estado** los muestra. Si haces que Claude lo revise, por cada regla van hasta dos «no» como muestra, y la confirmación indica el número. En **Tasa de aciertos …** pone, por regla, cuántas veces han acertado el «sí» y el «no». La prueba dice lo que se sabe de verdad: «está en el código», «contado en una partida» (siempre con la fecha del juego) o «solo visto en pantalla». Que algo aparezca en un tooltip no demuestra que funcione.
- «seguro» está así en los archivos, pero puede ser a propósito. «sospecha» viene casi siempre de la IA local y a menudo es errónea; cuanto más pequeño el modelo, más a menudo. Las afirmaciones sin cita literal se descartan solas.

### Veredictos y verificación cruzada

- **☁ Que Claude lo revise**: selecciona las líneas con «sospecha» y haz clic. Antes pone cuántas consultas serán (hasta cinco líneas por consulta). Claude consulta los archivos por sí mismo; el veredicto está en la columna «Veredicto» y el motivo abajo. Lo refutado se pone en gris. Si la cuota se agota, el resto queda seleccionado y se puede continuar más tarde. La revisión completa nunca pregunta a Claude por sí sola. Junto a los dos botones, **Otra IA** deja esta pasada a otra, tu ajuste se conserva.
- **Veredicto:** esta columna nunca está vacía: «seguro», «confirmado», «refutado» o «no está claro», seguido de la fuente (desarrollador, prueba en el juego, Claude). Si aún no hay veredicto, pone dónde está la ficha: «hallado por la herramienta» o «IA local: sí». Un veredicto solo viene de la IA local si la eliges tú en **Otra IA**. A la derecha de la tasa de aciertos pone cuántas sospechas quedan esperando. Un clic muestra justo esas.
- Tasa de aciertos: debajo del estado ves cuántos hallazgos revisados fueron correctos, por ejemplo «13 de 21». **Tasa de aciertos …** lo muestra por fuente y tipo de pregunta. El porcentaje solo aparece a partir de 20 hallazgos revisados. Los hallazgos anteriores de una IA local ya no cuentan, tus veredictos sobre ellos siguen guardados. Cuántos errores se le escapan a la IA solo lo dicen los benchmarks.
- **Pruebas de control …** (a la derecha de la tasa de aciertos) comprueba, sin IA, si las reglas vuelven a encontrar los errores conocidos. Por regla pone: reencontrados, no detectados, corregidos aquí (el error ya no existe en esta versión), falsos positivos, nuevos y confirmados, y aún sin veredicto. Los errores conocidos fueron también los modelos de las reglas. Por eso, más importante que encontrarlo todo es tener pocos falsos positivos y hallazgos que nadie conocía todavía.
- **✎ Anotar veredicto …** es para hallazgos revisados fuera de MIDAS o para cambiar un veredicto. Así también se puede archivar un hallazgo seguro como «no es un error», por ejemplo un rasgo auxiliar. Después falta en las sugerencias y solo vuelve si la entrada cambia. Los veredictos se conservan, aunque la entrada se vuelva a comprobar más tarde.
- Lo no confirmado no sale: un caso creado a partir de una sospecha lleva la marca «Sin confirmar». Copiar para Discord, informar al repo de informes y el estado «listo» están bloqueados hasta que Claude confirme el hallazgo o tú lo hayas visto en el juego. **Informar igualmente …** funciona tras una confirmación, y entonces se indica al principio del informe. Los casos que creas tú nunca están bloqueados.

### Crear casos a partir de hallazgos

- Una línea es una causa. Selecciona líneas y **Crear borradores**: un borrador por línea. Aquello para lo que ya hay un caso aparece en gris.
- **💡 Sugerir casos conjuntos …** (a la derecha de la búsqueda) agrupa los hallazgos nuevos según reglas fijas, sin IA: mismo tipo de error y misma responsabilidad. Solo vienen preseleccionados los seguros y confirmados; lo refutado no está. «Sigue en inglés en alemán» solo se preselecciona después de un veredicto, porque a menudo el mismo texto es correcto: palabras iguales o nombres propios. Los textos que faltan se preseleccionan enseguida. Si otro caso ya nombra la misma entrada, aparece en la columna **Quizá ya en** y el hallazgo no viene preseleccionado. Míralo allí antes de añadirlo: el mismo nombre puede tener también otro error. «7 causas, 65 entradas» significa que 7 errores afectan en total a 65 entradas. Puedes quitar o añadir hallazgos, unir sugerencias y cambiar el título. Si ya hay un caso conjunto adecuado, la herramienta propone añadirlo allí. Solo se crea lo que selecciones.
- **Como un solo caso conjunto …** mete todos los hallazgos seleccionados en un único caso, una línea por hallazgo con archivo y línea, en alemán en la descripción y en inglés en el informe. El título lo puedes cambiar. También puedes añadirlos a un caso existente: lo que ya está allí no se repite. Si el caso ya está informado, después queda listo un seguimiento en inglés (➕, ver [seguimiento](fortgeschritten.md#seguimiento)). Cada hallazgo del caso conjunto cuenta después como conocido en la revisión completa.

Editar e informar casos sigue funcionando mientras MIDAS está en marcha, ver la [sección 2](#2-la-ventana-en-este-nivel).

### Prueba de medición: ¿es más lenta una edición?

**⏱ Prueba de medición …** en «Partidas» compara dos ediciones del mod con la misma partida guardada. Elige A y B y luego **▶ Empezar de nuevo**. La ventana indica a qué edición le toca: cargar, velocidad más rápida, dejar correr un año entero, cerrar. Tras dos o tres pasadas por edición, indica si B tarda más o si la diferencia es solo la variación. El propio juego mide con más precisión todavía: en su consola, `script_profiler` activa la medición, y el mismo comando otra vez escribe el resultado. La herramienta lo guarda con la partida. Si en la carpeta del juego hay un archivo ajeno que acelera el juego, la ventana y el informe lo dicen.

## 12. Comparar versiones de Stellaris

**🪐 Comparar versiones de Stellaris …**, en el área **🔄 Versiones**, muestra lo que supone para el mod una actualización del juego base:

- Pulsa **📦 Guardar esta versión** antes de la actualización; después, el estado antiguo ya no está. La herramienta te lo recuerda con una línea. Solo se guardan archivos de texto, unos 15 MB comprimidos. La carpeta del juego solo se lee y el archivo se queda en tu PC. Dónde están las versiones guardadas aparece en la misma ventana; **Cambiar carpeta …** las traslada si quieres.
- Después, elige dos versiones y **▶ Comparar**. Arriba del todo hay una lista breve, **¿Qué está probablemente roto?**, con lo más grave primero: nombres que ya no existen en el juego base y que el mod todavía usa; luego versiones propias del mod a las que les falta algo nuevo del juego base; y luego textos que faltan. Debajo, plegados, los tres grupos completos.
- **Quizá ya en** nombra un caso en el que aparece el mismo nombre. **Ocultar conocidos** quita esas líneas. Pero el mismo nombre también puede tener otro error.
- Después de una actualización del mod, compara otra vez: abajo pone lo que está resuelto, lo que queda y lo que es nuevo. Lo resuelto tiene su propio grupo.
- **🔬 Revisar más en MIDAS** abre la lista como área «Actualización del juego base». Allí decides tú, o preguntas a la IA local o a Claude. Hasta entonces, todo es solo una sospecha.
- Cada resultado es una pista, no un error. **＋ Caso de resultados seleccionados** crea un borrador con nombres y rutas, sin el código del juego.

## 13. Benchmarks: ¿qué tal es cada IA local?

**📊 Benchmarks**, junto al modelo local (en el área «Caso», en «Buscar»; si no, en **⚙ Ajustes** → **IA**), prueba tus modelos locales con casos cuya solución se conoce.

- Elige el **Tamaño**, marca los modelos y **▶ Iniciar**. Los modelos se ejecutan uno tras otro.
  - «pequeña»: 20 entradas inventadas, sin mod. Igual en todos los equipos, por eso es lo mejor para comparar.
  - «mediana»: además, 20 elementos de gobierno reales y tres análisis.
  - «grande»: además, otros dos análisis, todo tres veces. Muestra lo fiable que es un modelo.
- Se puntúa sin IA y nunca se pregunta a Claude. No hay nota global: los errores encontrados, las falsas alarmas y el tiempo aparecen uno al lado del otro. «Cita errónea» cuenta las afirmaciones que no se pudieron demostrar; «Otro motivo», los avisos sobre una entrada errónea que no nombran el error real. Tres entradas reales no se pueden decidir con lo que ve la IA. Están en una columna propia y no son falsas alarmas.
- Al hacer clic en una tarea se ven abajo la respuesta y la solución. En un análisis puedes cambiar el veredicto, porque los patrones de búsqueda pueden equivocarse. Entonces pone al lado «a mano».
- **↻ Volver a puntuar** aparece encima de la tabla cuando hay ejecuciones de una versión anterior, con su número («6 ejecuciones tienen una valoración antigua»). Puntúa las respuestas guardadas con las reglas de hoy, sin IA y en segundos. Los veredictos a mano se conservan. Hasta entonces, las ejecuciones antiguas y nuevas no entran en la misma comparación. Para mediana y grande tiene que estar instalada la misma versión de las entradas.
- Parar y continuar se puede en cualquier momento, también tras un reinicio. Se guarda después de cada tarea, en `benchmarks/ergebnisse`.
- Nunca junto a Stellaris: si el juego está en marcha, no empieza nada. Si lo inicias mientras tanto, la tarea se interrumpe al momento. Después solo sigue si haces clic.
- Si un error está corregido en una versión nueva del mod, pone «desfasado desde …» y el caso no cuenta.
- Comparar: selecciona varias ejecuciones (Ctrl o Shift + clic); entonces la pestaña **Comparación** muestra barras de aciertos y duración y, por caso, quién lo ha resuelto. Solo cuentan los casos que todas las ejecuciones tienen en común.
- **Guardar informe …** muestra antes todo lo que entra: resultados, modelo, componentes del equipo, velocidad y versiones. Las respuestas de la IA, los nombres y las rutas nunca están dentro. El nombre del modelo lo puedes cambiar. Se guarda un archivo JSON y, al lado, un texto legible. No se envía nada: quien quiera compartir un informe lo pone en `benchmarks/berichte`.
- **Importar informes …** añade informes de otras personas. Lo que está en `benchmarks/berichte` aparece solo.

### Medir reglas

**📐 Medir reglas …** (arriba en la ventana «Benchmarks») muestra si una regla nueva de `regeln.md` ayuda de verdad a la IA local:

1. **En qué falla la IA local:** todos los casos en los que hay una respuesta de la IA local y una causa aclarada, las dos una al lado de la otra. La causa la ha aclarado Claude, el desarrollador (historial) o el estado a partir de «confirmado». Tú eliges «correcto», «en parte» o «erróneo»; la herramienta solo propone algo. Si hay poca coincidencia, pone «no está claro, léelo»: la misma causa se puede describir con otros nombres.
2. **☁ Borrador de reglas de fallos seleccionados** pide a Claude como máximo tres reglas generales. Si un borrador nombra algo de un caso, aparece una advertencia. Puedes cambiarlo o escribir reglas tú.
3. **▶ Comparar** hace que el mismo modelo resuelva dos veces los mismos casos, con las reglas de hoy y con el borrador. Los casos de los que sale la regla se cuentan aparte: en ellos cualquier regla queda bien.

`regeln.md` nunca cambia con esto. Si un borrador ayuda, entra como hasta ahora mediante un Pull Request. Tus casos se quedan en tu PC, y tampoco aparecen en ningún informe de los benchmarks.

## 14. Para consultar

### La revisión previa en detalle

Se ejecuta en cada búsqueda de la caza de errores, sin IA, y está en **Coincidencias**. La IA la recibe. No gasta ninguna de sus llamadas.

- Nombres del juego: si en el título, en la primera línea o entre comillas hay un nombre como «Verstand über Materie», la herramienta busca su clave. Si no encuentra ninguna, la revisión previa no muestra textos.
- Comandos de texto vacíos: `[Get…]` en los textos del caso, también a través de `$SCHLÜSSEL$`, cuya definición falta o solo está en un archivo del juego base que el mod sustituye. Se muestra la definición perdida y si sus textos siguen existiendo en el mod.
- Tradiciones y ventajas de ascensión: variantes (`tradition_swap`) junto con su objeto, además de efectos que el jugador no ve porque un `custom_tooltip` vacío sustituye su lista.
- Comentario de los desarrolladores (`#` justo encima del objeto): a menudo muestra lo que se pretendía, pero puede estar anticuado. **💬 Traducir comentario**, encima de las coincidencias, lo traduce con la IA local y el original queda encima.
- Triggers propios: lo que hay detrás de condiciones como `has_synthetic_drone_authority = yes`, hasta el último nivel.
- Dónde actúa: en investigaciones, tradiciones, elementos de gobierno y ventajas de ascensión, todas las consultas en `common`, también a través de flags como `sth_has_tech_…`, con los modificadores del mismo bloque.
- Solo en errores de texto: los textos del caso en todos los idiomas, dónde sigue estando el inglés y cómo está ya traducida una entrada parecida; además, otros textos con la misma frase y quién los usa.
- Resumen de idiomas (en errores de texto, a partir de cinco textos): todos los textos de los eventos y claves nombrados, contados por idioma: presentes, todavía en inglés, faltan. **🌐 Huecos de idioma …**, encima de las coincidencias, abre una ventana: crea un archivo con los huecos y lo adjunta al informe de error. Si quieres, la IA local los traduce antes en porciones pequeñas. Si después no cuadran los colores, los símbolos, `$…$`, `[…]` o los saltos de línea, la entrada se queda vacía. El archivo indica que las traducciones no están revisadas. La herramienta no cambia el mod.

### Lo que la IA recibe de los hallazgos

Si una clave buscada aparece varias veces en un archivo mostrado, las demás líneas también están en el contexto, cada una con las líneas de al lado («976 from = … | 977 to = …»). Como máximo 2.000 caracteres por archivo y 4.000 en total. Un prompt largo (la consulta a la IA) no se hace más largo por esto.

Claude puede leer las imágenes y las partidas de la carpeta del caso. Mientras dura una consulta, la partida está allí descomprimida (unos 150 MB) y después se borra. Nada de eso va al informe de error.

### La carpeta de depuración

Cada paso se anota con marca de tiempo en la carpeta `debug`: captura, texto leído, contexto de búsqueda, cada llamada a la IA con prompt y respuesta (duración, tokens, tokens/s, parte en memoria gráfica), cambios del mod de prueba, resultados de prueba, informe de error y errores del programa (`debug\fehler.log`).

- La carpeta se llama como el caso: `<Fall-ID>_<Titel>`. Cada análisis y cada pregunta adicional es una ronda; los archivos llevan su número (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` en la carpeta del caso: tabla de todas las rondas con pregunta, veredicto y resultados de prueba.
- `debug\_laeufe\<Startzeit>.log`: lo que has manejado en la herramienta, por cada ejecución del programa y separado de los casos: botones, casillas, filtros, líneas seleccionadas, teclas, ventanas y confirmaciones con tu respuesta, además de cuántas líneas muestra una lista después de cada acción. El texto escrito no está, solo el campo y la longitud. Pueden aparecer títulos de casos en los mensajes. Se conservan las 20 últimas ejecuciones, de 2 MB como máximo cada una. Si algo no va bien: apunta la hora y enseña el archivo más reciente.
- `debug\letzte.txt`: el último caso editado. Para Claude en el chat basta con: «Mira en debug\letzte.txt».
- El registro de depuración muestra la misma anotación en directo. En «Mostrar» hay allí también el tipo «IA».

### Informar de un problema cuando ha intervenido la IA

El informe de **🛠 Informar de un problema** incluye también qué IA se usó. La última consulta a una IA solo va si tú quieres. Si el resultado de la IA es erróneo, incluye la consulta.

### Bloqueos y cierres inesperados

Si la ventana se queda colgada más de 15 segundos, la herramienta anota dónde estaba, lo último que has manejado y lo que Windows sabe de la ventana; otra vez a los 60 segundos y luego cada 5 minutos. Si solo había un menú abierto o se estaba sujetando la ventana, se anota en el registro y no cuenta como error. Nunca anota los títulos de otras ventanas.

**🗑 Borrar entradas antiguas** mueve a la papelera de reciclaje los registros de cierres, bloqueos y errores del programa.

Si ha fallado el propio Windows (pantalla azul) o el PC se ha apagado sin cerrar el sistema, se anota con código y hora. Para eso, la herramienta lee el registro de eventos de Windows en el siguiente inicio, sin permisos de administrador.

### Las reglas para la IA

Los nuevos conocimientos sobre Stellaris (p. ej. qué funciona y qué no) están en `regeln.md` y entran en cada prompt de la IA. Anota solo lo observado, nada de suposiciones. Los conocimientos sobre nombres y textos van en «## Nur bei Textfehlern»; si no, la IA local los busca también en errores de mecánica.

### Las tablas en detalle

- Ordenar: un clic en un encabezado ordena de forma ascendente (▲), el segundo descendente (▼) y el tercero recupera el orden anterior. Shift + clic añade otra columna, p. ej. primero por «Estado de la comprobación» (▲1) y dentro por «Estado» (▲2), tres como máximo. Al teclear letras se salta a la primera entrada que coincide, primero en la columna ordenada. En las dependencias se mantiene el orden, porque muestra la anidación.
- Filtrar: un clic en el pequeño **▾** de un encabezado (o clic derecho en él → **▾ Filtrar …**) muestra todos los valores de la columna con casilla y cantidad. Varias casillas significan «uno de ellos», y los filtros en varias columnas valen todos a la vez. Encima de la lista pone lo que está filtrado; un clic ahí lo quita y **Borrar todos los filtros** lo quita todo. Ctrl + Shift + L lo abre sin ratón.
- Guardar filtros: **💾 Guardar …** los guarda con un nombre, por ejemplo «Casos Undine abiertos». Los encuentras con clic derecho en un encabezado, en **Filtros guardados**; allí también se pueden renombrar y borrar. En el siguiente inicio no hay nada filtrado. Hay filtros en «Informes», «Versiones del mod», los resultados de la caza de errores y «Errores similares»; para expertos, también en MIDAS, «Localización», «Textos» y los benchmarks.
- Anchura: si algo no cabe, abajo aparece una barra de desplazamiento (o inclina la rueda del ratón hacia un lado, o Shift + rueda). Entre los encabezados hay líneas finas: arrastrar cambia la anchura y con doble clic se ajusta al contenido, como en Excel. Con clic derecho en un encabezado se ajusta una o todas las anchuras, o se restablecen.
- Columnas: con clic derecho en un encabezado → **Columnas** las muestras u ocultas. Arrastrar el encabezado con el ratón mueve una columna; sin ratón se hace con **A la izquierda** y **A la derecha**. **Restaurar estándar** restablece las dos cosas. La herramienta recuerda las anchuras, la selección y el orden de cada tabla.
- Copiar: Ctrl + A selecciona todas las líneas visibles donde se pueden seleccionar varias. Ctrl + C copia las seleccionadas con los encabezados; en Excel cada dato cae en su columna, nunca como fórmula. El clic derecho en una línea tiene también **Copiar solo esta celda**. **Guardar como CSV …** escribe lo que se ve en ese momento, para Excel.

### La apariencia en detalle

Todo está en **⚙ Ajustes**, en la sección **Apariencia**, y vale en todos los niveles.

- **Color** (claro, gris claro, gris, negro, azul oscuro, día estelar, noche estelar, alto contraste) y **Forma** se pueden combinar libremente. **Clásico** es como antes; **Cuadrado** y **Redondo** tienen una fila de cabecera, un botón naranja para lo más importante y el estado en «Informes» como etiqueta de color.
- **Para daltonismo: azul y naranja en lugar de verde y rojo** vale en todos los diseños. Siempre hay además un signo o una palabra. **Alto contraste** es otra cosa: blanco sobre negro, para vista débil o luz muy fuerte.
- **Tamaño** va del 80 al 150 %. **Restablecer valores** devuelve toda la apariencia a su estado original.
- **Icono**: **Retícula** o **Anillo**. **🔗 Crear acceso directo** crea uno en el escritorio con ese icono, que inicia lo mismo que `Starten.bat`. Si más tarde cambias de icono, el acceso directo también cambia.
- **📌 Preparar para anclar …** pone el mismo acceso directo en el menú Inicio y muestra una ventana con cuatro pasos: desanclar el icono antiguo, **📂 Mostrar carpeta**, clic derecho en «ARGUS (STNH)» y «Anclar a la barra de tareas», y después reiniciar. La ventana se queda por encima del Explorador. El clic para anclar lo tienes que hacer tú, porque Windows no permite que lo haga ningún programa.

### Formato de la lista de texto

Para **De archivo …** en la ventana **✅ Plan de pruebas**:

- Una línea por punto, `[ ] 1.2 Handel` (`[x]` = ya está bien), y debajo la descripción con sangría.
- Las líneas con `Richtig: …`, `Fehler: …`, `Reich: …` y `Notiz: …` (en inglés `Expected: …`, `Wrong: …`, `Empire: …`) van a su sitio.
- Las líneas sin sangría que van antes son el encabezado. Lo que no se puede asignar se ve al hacer clic en el encabezado.
