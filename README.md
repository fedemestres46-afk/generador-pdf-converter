# Conversor PDF para Render

Mini API para convertir `.docx` a `.pdf` usando LibreOffice.

## Deploy en Render Free

1. En Render, crear `New Web Service`.
2. Conectar el repo/carpeta del proyecto.
3. Elegir `Docker`.
4. Usar esta carpeta como root del servicio:

```text
converter
```

5. Render detecta el `Dockerfile` y levanta la API.
6. Cuando termine el deploy, probar:

```text
https://TU-SERVICIO.onrender.com/health
```

Debe devolver:

```json
{"status":"ok"}
```

## Conectar con Vercel

En Vercel, agregar la variable:

```text
CONVERTER_API_URL=https://TU-SERVICIO.onrender.com
```

Después redeployar Vercel.
