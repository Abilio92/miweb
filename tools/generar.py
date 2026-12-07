"""Genera las páginas legales, la 404, las versiones Markdown, llms.txt y sitemap.xml.

Uso: python tools/generar.py   (desde la raíz del repositorio)
Todo cuelga de BASE: si la web cambia de subcarpeta, se cambia aquí y en index.html.
"""
import os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://abiliocaetano.online"
BASE = "/spain-business-partner/"
URL = SITE + BASE
FECHA = "2026-12-07"
FECHA_TXT = "7 de diciembre de 2026"

TITULAR = {
    "nombre": "Abilio Caetano Barrera",
    "nif": "30267755P",
    "domicilio": "Avenida Vía Apia, 7, Edificio Ágora, portal A, planta 5, oficina 24, 41016 Sevilla (España)",
    "correo": "hola@abiliocaetano.online",
    "telefono": "+34 600 807 236",
    "linkedin": "https://www.linkedin.com/in/abilio-caetano/",
}

PLANTILLA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo} · Abilio Caetano, Country Partner</title>
<meta name="description" content="{descripcion}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="text/markdown" href="{url}index.md">
<link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
<style>
:root{{--blue:#2463eb;--ink:#07182b;--text:#172437;--muted:#667386;--line:#dce3ea}}
*{{box-sizing:border-box}}body{{margin:0;font-family:Inter,"Segoe UI",system-ui,-apple-system,sans-serif;color:var(--text);line-height:1.65;background:#fff}}
header{{display:flex;justify-content:space-between;align-items:center;padding:18px 24px;border-bottom:1px solid var(--line)}}
header a{{color:var(--ink);text-decoration:none;font-weight:800;letter-spacing:.12em;font-size:.8rem}}
header a.cta{{color:var(--blue);letter-spacing:0}}
main{{max-width:760px;margin:0 auto;padding:48px 24px 72px}}
h1{{font-size:2.2rem;line-height:1.15;color:var(--ink);margin:0 0 8px}}h2{{font-size:1.2rem;color:var(--ink);margin:36px 0 8px}}
p,li{{font-size:.98rem}}a{{color:var(--blue)}}small{{color:var(--muted)}}
dl{{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;margin:16px 0}}dt{{font-weight:700}}dd{{margin:0}}
footer{{border-top:1px solid var(--line);padding:24px;text-align:center;font-size:.8rem;color:var(--muted)}}
footer a{{margin:0 8px;color:var(--muted)}}
@media(max-width:600px){{dl{{grid-template-columns:1fr}}h1{{font-size:1.8rem}}}}
</style>
</head>
<body>
<header><a href="{base}">ABILIO CAETANO</a><a class="cta" href="{base}#contact">Háblame de España →</a></header>
<main>
{cuerpo}
</main>
<footer><a href="{base}aviso-legal/">Aviso legal</a><a href="{base}privacidad/">Privacidad</a><a href="{base}cookies/">Cookies</a><br>© 2026 Abilio Caetano Barrera</footer>
</body>
</html>
"""

def md_a_html(md):
    """Markdown mínimo (títulos, listas, párrafos, enlaces, negrita) para las páginas legales."""
    out, lista = [], False
    def inline(t):
        t = html.escape(t, quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    for linea in md.strip().split("\n"):
        if linea.startswith("- "):
            if not lista: out.append("<ul>"); lista = True
            out.append(f"<li>{inline(linea[2:])}</li>"); continue
        if lista: out.append("</ul>"); lista = False
        if linea.startswith("# "): out.append(f"<h1>{inline(linea[2:])}</h1>")
        elif linea.startswith("## "): out.append(f"<h2>{inline(linea[3:])}</h2>")
        elif linea.strip(): out.append(f"<p>{inline(linea)}</p>")
    if lista: out.append("</ul>")
    return "\n".join(out)

def escribir(ruta, texto):
    ruta = os.path.join(ROOT, ruta)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)

T = TITULAR
PAGINAS = {
"aviso-legal": ("Aviso legal", "Datos del titular y condiciones de uso de la web de Abilio Caetano, Country Partner en España.", f"""
# Aviso legal

Última actualización: {FECHA_TXT}

## Titular de la web

En cumplimiento del artículo 10 de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico (LSSI-CE), se informa de los datos del titular de esta web:

- **Titular:** {T['nombre']}
- **NIF:** {T['nif']}
- **Domicilio profesional:** {T['domicilio']}
- **Correo electrónico:** [{T['correo']}](mailto:{T['correo']})
- **Teléfono:** {T['telefono']}
- **Actividad:** asesoramiento estratégico y coordinación de proyectos de inversión y operación en España (Country Partner).

## Objeto y condiciones de uso

Esta página presenta los servicios profesionales de {T['nombre']}. Acceder a ella y usarla implica aceptar este aviso legal. La persona usuaria se compromete a hacer un uso lícito de la web y de sus contenidos y a no emplearlos para fines contrarios a la ley o que perjudiquen a terceros.

## Contenidos e información

La información de esta web es general y orientativa. No constituye asesoramiento jurídico, fiscal, técnico ni de inversión para un caso concreto, ni una oferta vinculante. Las condiciones de cada mandato se fijan por escrito con cada cliente.

Los trabajos reservados a abogados, auditores, ingenieros, técnicos competentes, entidades acreditadas u otros profesionales habilitados los realizan y firman quienes legalmente corresponda. Los casos descritos en la web se presentan de forma genérica y anónima; el ejemplo de la planta industrial es ilustrativo y no corresponde a un cliente real.

## Empresas vinculadas

{T['nombre']} participa en el capital o en la toma de decisiones estratégicas de las compañías citadas en la web. Cuando una empresa vinculada interviene en un mandato, esa relación se comunica al cliente.

## Propiedad intelectual e industrial

Los textos, el diseño, las fotografías y el código de esta web pertenecen a su titular o se usan con autorización. Las marcas y logotipos de las empresas citadas pertenecen a sus respectivos titulares. No se permite su reproducción con fines comerciales sin autorización previa. Las reseñas reproducidas proceden de recomendaciones profesionales publicadas en LinkedIn por sus autores.

Se permite que buscadores y asistentes de inteligencia artificial indexen y citen los contenidos con enlace a la fuente, según lo indicado en el archivo robots.txt del dominio y en [llms.txt]({BASE}llms.txt).

## Enlaces

Los enlaces a sitios de terceros (por ejemplo, el Boletín Oficial del Estado o LinkedIn) se ofrecen como referencia. El titular no controla esos sitios ni responde de sus contenidos.

## Responsabilidad

El titular procura que la información esté actualizada y sea correcta, pero no garantiza la ausencia de errores ni la disponibilidad continua de la web, y no responde de los daños derivados de un uso indebido de la misma.

## Legislación aplicable

Este aviso legal se rige por la legislación española. Para cualquier controversia, y salvo que la normativa de consumidores disponga otra cosa, las partes se someten a los juzgados y tribunales de Sevilla.
"""),
"privacidad": ("Política de privacidad", "Cómo se tratan los datos personales que envías por el formulario de contacto de Abilio Caetano, Country Partner.", f"""
# Política de privacidad

Última actualización: {FECHA_TXT}

## Responsable del tratamiento

- **Responsable:** {T['nombre']}
- **NIF:** {T['nif']}
- **Domicilio:** {T['domicilio']}
- **Contacto:** [{T['correo']}](mailto:{T['correo']}) · {T['telefono']}

## Qué datos tratamos

Los que nos das al escribirnos por el formulario, por correo electrónico o por WhatsApp: nombre, correo, teléfono, empresa u organización, web, país y sector, y la información que decidas contarnos sobre tu proyecto (objetivo, dimensión aproximada, momento, bloqueos y apoyo que necesitas). No pidas ni envíes por estos canales datos especialmente protegidos.

## Para qué los usamos

- Responder a tu consulta y valorar si podemos ayudarte.
- Si hay interés por ambas partes, preparar una propuesta y, en su caso, el contrato del mandato.

No enviamos comunicaciones comerciales ni boletines con estos datos, y no se toman decisiones automatizadas ni se elaboran perfiles.

## Base legal

- Tu consentimiento, que das al marcar la casilla del formulario o al escribirnos (art. 6.1.a del RGPD).
- La aplicación de medidas precontractuales a petición tuya cuando pides una propuesta (art. 6.1.b del RGPD).

Puedes retirar tu consentimiento en cualquier momento escribiendo a [{T['correo']}](mailto:{T['correo']}).

## Cuánto tiempo los conservamos

El tiempo necesario para atender tu consulta. Si no llegamos a trabajar juntos, se suprimen como máximo doce meses después del último contacto. Si se firma un mandato, se conservan mientras dure la relación y, después, durante los plazos que exige la ley (por ejemplo, fiscales y mercantiles).

## Destinatarios

No cedemos tus datos a terceros salvo obligación legal. Para prestar el servicio se apoyan en estos proveedores, que actúan como encargados del tratamiento:

- **Hostinger International Ltd.** (Chipre, Unión Europea): alojamiento de la web.
- **Google Ireland Limited** (Irlanda, Unión Europea): correo electrónico (Google Workspace). Google puede tratar datos fuera del Espacio Económico Europeo con las garantías previstas en el RGPD (Marco de Privacidad de Datos UE-EE. UU. y cláusulas contractuales tipo).
- **WhatsApp Ireland Ltd. / Meta Platforms**, solo si decides escribirnos por WhatsApp. Meta puede tratar datos fuera del Espacio Económico Europeo con las garantías previstas en el RGPD (Marco de Privacidad de Datos UE-EE. UU. y cláusulas contractuales tipo).

Si tu proyecto requiere la intervención de un especialista, solo compartiremos con él la información necesaria y siempre después de comentarlo contigo.

## Tus derechos

Puedes pedir el acceso, la rectificación, la supresión, la oposición, la limitación del tratamiento y la portabilidad de tus datos escribiendo a [{T['correo']}](mailto:{T['correo']}) o por correo postal al domicilio indicado. Si consideras que no se han atendido correctamente tus derechos, puedes reclamar ante la Agencia Española de Protección de Datos ([www.aepd.es](https://www.aepd.es)).

## Seguridad

La web se sirve con conexión cifrada (HTTPS) y el formulario aplica medidas contra el envío automatizado. Las consultas se guardan en un espacio no accesible desde internet.
"""),
"cookies": ("Política de cookies", "Esta página de Abilio Caetano, Country Partner, no usa cookies ni herramientas de analítica.", f"""
# Política de cookies

Última actualización: {FECHA_TXT}

## Esta página no usa cookies

Las páginas bajo [{URL}]({BASE}) no instalan cookies propias ni de terceros, no usan herramientas de analítica o publicidad y no guardan información en tu navegador. Por eso no verás ningún aviso de cookies.

Las fuentes, imágenes y scripts se sirven desde este mismo dominio. Solo si pulsas los enlaces a WhatsApp o LinkedIn sales a esos servicios, que aplican sus propias políticas.

## Resto del dominio

El resto de abiliocaetano.online (blog y otras páginas) tiene su propia [política de cookies](https://abiliocaetano.online/politica-de-cookies/).

## Cambios

Si en el futuro se incorporan cookies o analítica, se actualizará esta política y se pedirá el consentimiento cuando la ley lo exija.
"""),
}

for slug, (titulo, desc, md) in PAGINAS.items():
    url = f"{URL}{slug}/"
    escribir(f"{slug}/index.html", PLANTILLA.format(titulo=titulo, descripcion=desc, robots="index, follow", url=url, base=BASE, cuerpo=md_a_html(md)))
    escribir(f"{slug}/index.md", md.strip() + "\n")

escribir("404.html", PLANTILLA.format(titulo="Página no encontrada", descripcion="La página que buscas no existe.", robots="noindex", url=URL, base=BASE,
    cuerpo=md_a_html(f"# Esta página no existe\n\nPuede que el enlace esté mal o que la página se haya movido.\n\n[Volver a la página principal]({BASE}) o escríbeme a [{T['correo']}](mailto:{T['correo']}).")))

# sitemap.xml: cada versión de idioma enlaza a todas las demás (hreflang), como pide Google.
IDIOMAS = [("en", ""), ("es", "es/"), ("de", "de/"), ("pt", "pt/"), ("zh-Hans", "zh/")]
alternas = "".join(f'    <xhtml:link rel="alternate" hreflang="{h}" href="{URL}{r}"/>\n' for h, r in IDIOMAS)
alternas += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{URL}"/>\n'
bloques = [f"  <url>\n    <loc>{URL}{r}</loc>\n    <lastmod>{FECHA}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>1.0</priority>\n"
           f"{alternas}    <image:image><image:loc>{URL}img/abilio-caetano.jpg</image:loc></image:image>\n  </url>\n" for h, r in IDIOMAS]
bloques += [f"  <url>\n    <loc>{URL}{s}/</loc>\n    <lastmod>{FECHA}</lastmod>\n    <changefreq>yearly</changefreq>\n    <priority>0.2</priority>\n  </url>\n" for s in PAGINAS]
escribir("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
    'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "".join(bloques) + "</urlset>\n")
print("ok:", ", ".join(PAGINAS), "+ 404.html + sitemap.xml")
