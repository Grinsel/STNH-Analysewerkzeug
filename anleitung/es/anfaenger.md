# A.R.G.U.S. para principiantes

A.R.G.U.S. (Automated Report Generator & Unified Scanner) te ayuda a informar de errores del mod de Stellaris Star Trek: New Horizons (STNH). Tú describes lo que ha pasado y la herramienta lo convierte en un informe terminado. No cambia nada en el mod, el juego ni las partidas. Necesitas Windows, Stellaris, el mod y Discord.

## 1. Descargar e iniciar

Lo más fácil es usar el paquete ya preparado, así no tienes que instalar nada:

1. Abre [la página con los paquetes preparados](https://github.com/Spock55000/STNH-ARGUS/releases/latest) y descarga `ARGUS_….zip`.
2. Haz clic derecho en el archivo y elige «Extraer todo…». Elige una carpeta dentro de tus documentos, no «Archivos de programa»: allí la herramienta no puede guardar nada.
3. En la carpeta ARGUS, haz doble clic en `_ARGUS_START.bat`, el primer archivo debajo de las carpetas. Puede que Windows pregunte, porque no está firmado.

Las versiones nuevas las consigues más tarde en **⚙ Ajustes**, en «Mantenimiento», con **⬆ Buscar una versión nueva …**. Tus informes se conservan.

Si allí todavía no hay ningún paquete, o si quieres usar tu propio Python:

1. Abre [la página de la herramienta](https://github.com/Spock55000/STNH-ARGUS), haz clic en «Code» y luego en «Download ZIP».
2. Haz clic derecho en el archivo y elige «Extraer todo…». Elige una carpeta en la que puedas guardar, por ejemplo en tus documentos.
3. En la carpeta nueva, haz doble clic en `Starten.bat`.
4. Si falta Python, un programa gratuito, la ventana lo dice y, al pulsar una tecla, abre la página para conseguirlo. Instala Python 3.12 o posterior. Si te pregunta por «Add python.exe to PATH», marca esa casilla. Después, vuelve a hacer doble clic en `Starten.bat`.

## 2. ¿Qué nivel me conviene?

En el primer inicio ves tres tarjetas:

- **Principiante**: informar de errores, paso a paso. Haz clic en **Empieza aquí**.
- **Avanzado**: buscar por tu cuenta y gestionar muchos informes ([guía](fortgeschritten.md)).
- **Experto**: para cazar errores en el código, necesita más programas ([guía](experte.md)).

![Primer inicio: «Welcome to A.R.G.U.S.» con las tres tarjetas Beginner, Advanced y Expert; el botón «Start here» está resaltado](../en/bilder/anfaenger_1.png)

Puedes cambiar cuando quieras con el botón de arriba a la derecha, en el que pone tu nivel. Tu informe se conserva. El idioma es el de Windows; arriba a la derecha lo cambias.

Después ves **🏠 Inicio** con tres tarjetas: **🐞 Informar de un error**, **📋 Mis informes** y **❓ Explicado en breve**. Debajo está lo que te espera.

![Página de inicio para principiantes: tres tarjetas y, debajo, «Continuar» y «Te espera» con una pregunta](../en/bilder/anfaenger_7.png)

La herramienta busca sola el mod y Stellaris, nunca te pide una carpeta. Toma la versión que está activada en el launcher de Stellaris; si no, la beta; si no, la del Steam Workshop. Si no está claro qué es tu carpeta, pregunta una vez, con dos botones: **Del Steam Workshop** o **Beta del equipo**. Si falta STNH por completo, suscríbete al mod en el Steam Workshop y después haz clic en **↻ Buscar de nuevo**.

## 3. Tu primer informe

Haz clic en **🐞 Informar de un error**. **Siguiente ▶** pasa al siguiente de los cuatro pasos y **◀ Atrás** vuelve al anterior.

### Paso 1: ¿Qué ha pasado?

1. **Título corto**: por ejemplo «Event window shows no empire name».
2. Debajo, escribe qué ha pasado y qué esperabas que pasara. Hazlo en inglés, porque el foro es en inglés. Los textos del juego puestos entre comillas pueden quedarse en tu idioma.
3. **ID de evento o texto del juego**: basta con el encabezado de la ventana del evento. El ID de evento es su número. Debajo se explica cómo mostrarlo.
4. «Última acción»: lo que hiciste justo antes.
5. Imagen: en el juego pulsa Win + Shift + S, elige la zona y luego, aquí, **📋 Imagen del portapapeles**.

![Paso 1 rellenado: título «Event window shows no empire name», dos frases de descripción en inglés y una imagen adjunta](../en/bilder/anfaenger_2.png)

### Paso 2: Esto es lo que se ha encontrado

La herramienta busca el evento, la partida guardada más reciente, las versiones y `error.log`, la lista de errores de Stellaris. Si encajan varios eventos, haz clic en uno. Si no encuentra ninguno, no pasa nada. ¿La partida no es la correcta? Usa **Elegir otra partida …**.

![Paso 2 después de la búsqueda: líneas con marcas de verificación para evento, partida, versiones, error.log y captura de pantalla; debajo, la lista con dos eventos que encajan](../en/bilder/anfaenger_3.png)

### Paso 3: Revisar el informe

Completa el imperio, el año y el mapa si faltan. Abajo está la publicación y, encima, un semáforo. Naranja: falta algo necesario o todavía hay texto en alemán. Gris: falta algo útil. Verde: listo. Si falta la versión del mod, aparece un campo para ella. Está en el menú principal del juego. La herramienta no comprueba lo que se ve en tu imagen.

![Paso 3 con el semáforo en verde: imperio, año y mapa están rellenados; debajo, la publicación terminada en inglés](../en/bilder/anfaenger_4.png)

### Paso 4: A Discord

1. Abre el foro de errores con el botón de la parte superior de la ventana. ¿Es la primera vez que entras en el servidor de Discord del mod? Primero usa **↗ Invitación al servidor de Discord** ([discord.gg/pdg](https://discord.gg/pdg)).
2. Pulsa el botón grande y pega las palabras de búsqueda en Discord con Ctrl + V. Si el error ya existe, responde allí en lugar de informarlo otra vez.
3. Pulsa de nuevo el botón y pega: primero el título, luego el texto y después los archivos adjuntos. El botón siempre te dice qué toca.
4. En Discord, elige las etiquetas que el botón menciona al final y envía la publicación.
5. Haz clic derecho en tu publicación y elige «Copiar enlace». Pega el enlace en la herramienta y haz clic en **✓ Terminar informe**.

![Paso 4: arriba, los botones del foro y de la invitación; luego el botón grande para el siguiente paso y debajo el campo con el enlace introducido; la casilla «Also report to the public report repo» está marcada](../en/bilder/anfaenger_5.png)

También funciona sin Discord: desactiva **Usar Discord** en **⚙ Ajustes** → **Mensajes**. El paso se llama entonces «Enviar el informe» y solo informas en el repo de informes.

### Para terminar: el repo de informes

Es la colección pública de informes en GitHub. La casilla **Informar también al repo público de informes** ya viene marcada, por eso después de **✓ Terminar informe** se abre una vista previa.

- Solo necesitas una cuenta gratuita de GitHub; nadie tiene que darte permiso. **Iniciar sesión en GitHub** muestra un código que introduces en el navegador. La herramienta nunca ve tu contraseña.
- El informe no se envía hasta que pulsas **🌐 Informar en público**.
- Sin cuenta: usa **Terminar sin el repo de informes** y la herramienta no volverá a preguntar.
- Las imágenes y las partidas las adjuntas después tú en el navegador: **📂 Abrir carpeta** muestra los archivos y **↗ Abrir informe**, la página. Arrástralos allí a un comentario.
- Si el envío falla, **↗ Formulario en el navegador** lleva al mismo destino.

![Ventana «Report to the reports repo», con sesión iniciada: vista previa del informe y, abajo, el botón «🌐 Report publicly»](../en/bilder/anfaenger_6.png)

**＋ Nuevo informe** empieza el siguiente y **💡 Nueva sugerencia** es para ideas. Si el equipo pregunta algo, en «Inicio» pone «1 pregunta». Un clic muestra la pregunta: escribe la respuesta, cópiala y pégala en la publicación.

## 4. ¿Dónde están mis datos?

Todo está en la carpeta de la herramienta, en tu PC; tus informes están en `faelle`. Por eso, no borres la carpeta. Se guarda automáticamente.

De tu PC solo sale lo que pegas en Discord y lo que envías con **🌐 Informar en público**. Eso lo puede leer cualquiera en internet y aparece con tu nombre de GitHub. Antes se quitan tu nombre de usuario de Windows de las rutas y los nombres de jugador de las partidas. En los registros permanecen los nombres de otros jugadores.
