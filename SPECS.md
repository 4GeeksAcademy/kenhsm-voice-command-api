El tech lead del equipo te dejó esta nota antes de irse de vacaciones:

# Especificaciones del backend — Voice Command API

## Punto de entrada
* **`POST /instruction`**: recibe una transcripción en texto plano y llama a la API de Groq para extraer la intención y los parámetros. Debe devolver un JSON que identifique qué endpoint llamar y con qué argumentos. El frontend usará esta respuesta para hacer la petición de seguimiento.

## Endpoints de tareas (almacenamiento en memoria — sin base de datos)
* **`GET /tasks`**: devuelve la lista completa de tareas
* **`POST /tasks`**: crea una nueva tarea (requiere `title`, campo opcional `done`, por defecto `false`)
* **`PUT /tasks/<int:task_id>`**: reemplaza una tarea completa
* **`PATCH /tasks/<int:task_id>`**: marca una tarea como completada o actualiza el título
* **`DELETE /tasks/<int:task_id>`**: elimina una tarea por ID

## Almacenamiento
Usa una lista a nivel de módulo como almacén de datos. Cada tarea es un diccionario con `id`, `title` y `done`. Sin base de datos, sin sistema de archivos.

## Integración con Groq
Usa la API de Groq (modelo: `llama3-8b-8192` o similar) desde tu endpoint `/instruction`. El system prompt debe instruir al LLM para que responda únicamente con un objeto JSON en este formato exacto:

```json
{
  "endpoint": "/tasks",
  "method": "POST",
  "params": { "title": "Comprar leche" }
}
El LLM nunca debe devolver texto libre — solo ese JSON. Tu ingeniería de prompt es lo que hace que esto funcione.  

La PM de la startup quiere ver el flujo completo de voz a acción funcionando de extremo a extremo: el usuario dice "añade comprar leche a mi lista" y la tarea aparece. Ese es tu objetivo.  

**Configuración**  
* Crea un entorno virtual e instala FastAPI, Uvicorn y el SDK de Python de Groq.  
* Guarda tu API key de Groq en un archivo `.env` — nunca la subas al repositorio.  
* Configura CORS para que el frontend pueda comunicarse con tu API.  

**Almacenamiento en memoria**  
* Declara una lista a nivel de módulo llamada `tasks` para usarla como almacén de datos.  
* Cada tarea debe tener `id` (entero), `title` (cadena de texto) y `done` (booleano, por defecto `false`).  

**Endpoints de tareas**  
* **`GET /tasks`**: devuelve todas las tareas como un array JSON.  
* **`POST /tasks`**: crea una tarea a partir del cuerpo de la petición y la añade a la lista; devuelve la tarea creada con su ID asignado.  
* **`PUT /tasks/<task_id>`**: reemplaza el objeto tarea completo para el ID indicado.  
* **`PATCH /tasks/<task_id>`**: actualiza parcialmente una tarea (título y/o estado `done`).
* **`DELETE /tasks/<task_id>`**: elimina la tarea con el ID indicado; devuelve un mensaje de confirmación.  

**Endpoint de instrucción**  
* **`POST /instruction`**: recibe un cuerpo JSON con un campo `transcription` (texto plano).  
* Llama a la API de Groq con un *system prompt* adecuado que fuerce al LLM a responder únicamente con un objeto JSON estructurado que indique `endpoint`, `method` y `params`.  
* Devuelve ese JSON directamente al frontend.  

**Conexión extremo a extremo**  
* Usando la respuesta de `/instruction`, el frontend llama automáticamente al endpoint de tareas correcto — verifica que esto funcione al menos para: crear, listar, actualizar y eliminar tareas hablando en voz alta.  

> ⚠️ **IMPORTANTE:** No uses base de datos. Todos los datos deben vivir en una lista de Python en memoria. La lista se reinicia cada vez que el servidor se reinicia — ese es el comportamiento esperado para este proyecto.  
>
> ⚠️ **IMPORTANTE:** El endpoint `/instruction` no debe contener lógica de detección de intención codificada manualmente (sin `if "añade" in text`). Todas las decisiones de enrutamiento deben provenir de la respuesta del LLM.