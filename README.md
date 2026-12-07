# Abilio Caetano · Country Partner en España

Web estática publicada en `https://abiliocaetano.online/spain-business-partner/`, dentro del hosting de Hostinger
(`public_html/spain-business-partner/`). El WordPress de la raíz del dominio no se toca.

## Idiomas

Una sola plantilla en español (`tools/i18n/plantilla.html`) genera cinco versiones:
`/` inglés (idioma por defecto), `/es/`, `/de/`, `/pt/` y `/zh/` (chino simplificado).

1. Cambia textos o estructura en `tools/i18n/plantilla.html`.
2. `python tools/i18n/traducir.py extraer` actualiza `textos.es.json` con los ids.
3. Traduce los ids nuevos o cambiados en `en.json`, `de.json`, `pt.json` y `zh.json`.
4. `python tools/i18n/traducir.py generar` escribe las cinco páginas y sus `index.md`
   (la española, `es/index.md`, se edita a mano). Si falta una traducción, se detiene y lo dice.

## Estructura

- `index.html`, `es/`, `de/`, `pt/`, `zh/`: la página en cada idioma (generadas, no editar a mano).
- `css/site.css`, `js/site.js`, `img/`: compartidos por todos los idiomas.
- `api/contacto.php`: recibe el formulario y lo envía a hola@abiliocaetano.online. Guarda además una copia
  en `domains/abiliocaetano.online/spain-business-partner-privado/` (fuera de `public_html`).
- `aviso-legal/`, `privacidad/`, `cookies/`, `404.html`, `sitemap.xml`: generados con `python tools/generar.py`.
- `index.md`, `llms.txt`: versión para buscadores con IA y asistentes (GEO/AEO). Editar a mano si cambia el contenido.
- `.htaccess`: HTTPS, cabeceras, caché, Markdown para agentes y bloqueo de archivos internos.

## Cambiar la subcarpeta

Las rutas cuelgan de `/spain-business-partner/`. Para moverla, sustituir esa cadena en todos los archivos
(incluidos `.htaccess` y `BASE` en `tools/generar.py`) y volver a generar.
