"""Web multidioma a partir de una sola plantilla en español.

  python tools/i18n/traducir.py extraer   -> tools/i18n/textos.es.json (id -> texto en español)
  python tools/i18n/traducir.py generar   -> index.html (en), es/, de/, fr/, pt/, nl/, ru/, ar/, zh/, ja/, ko/ y sitemap.xml

Cada idioma tiene su archivo tools/i18n/<idioma>.json con los mismos ids que textos.es.json.
Si falta una traducción, la generación se detiene y dice cuál.
"""
import json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(AQUI))
SITE = "https://abiliocaetano.online"
BASE = "/spain-business-partner/"

# Orden del selector. El inglés va en la raíz porque es el idioma de quien busca socio desde fuera.
IDIOMAS = {
    "en": {"ruta": "", "hreflang": "en", "og": "en_US", "nombre": "EN", "titulo": "English"},
    "es": {"ruta": "es/", "hreflang": "es", "og": "es_ES", "nombre": "ES", "titulo": "Español"},
    "de": {"ruta": "de/", "hreflang": "de", "og": "de_DE", "nombre": "DE", "titulo": "Deutsch"},
    "pt": {"ruta": "pt/", "hreflang": "pt", "og": "pt_PT", "nombre": "PT", "titulo": "Português"},
    "fr": {"ruta": "fr/", "hreflang": "fr", "og": "fr_FR", "nombre": "FR", "titulo": "Français"},
    "nl": {"ruta": "nl/", "hreflang": "nl", "og": "nl_NL", "nombre": "NL", "titulo": "Nederlands"},
    "ru": {"ruta": "ru/", "hreflang": "ru", "og": "ru_RU", "nombre": "RU", "titulo": "Русский"},
    "ar": {"ruta": "ar/", "hreflang": "ar", "og": "ar_AR", "nombre": "AR", "titulo": "العربية", "dir": "rtl"},
    "zh": {"ruta": "zh/", "hreflang": "zh-Hans", "og": "zh_CN", "nombre": "中文", "titulo": "简体中文"},
    "ja": {"ruta": "ja/", "hreflang": "ja", "og": "ja_JP", "nombre": "日本語", "titulo": "日本語"},
    "ko": {"ruta": "ko/", "hreflang": "ko", "og": "ko_KR", "nombre": "한국어", "titulo": "한국어"},
}
X_DEFAULT = "en"

ATRIBUTOS = ("alt", "aria-label", "placeholder", "title", "data-title", "data-output", "data-error", "data-labels")
META_TRADUCIBLES = re.compile(r'(name|property)="(description|og:title|og:description|og:image:alt|twitter:title|twitter:description)"')
LD_NO = {"@id", "@type", "@context", "url", "image", "logo", "sameAs", "email", "telephone", "priceCurrency", "price",
         "addressCountry", "postalCode", "dateModified", "inLanguage", "knowsLanguage", "availableLanguage",
         "primaryImageOfPage", "contactType", "streetAddress", "addressLocality", "addressRegion", "givenName",
         "familyName", "alternateName", "valueAddedTaxIncluded"}
TOKEN = re.compile(r'(?s)(<script type="application/ld\+json">.*?</script>|<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<[^>]+>|[^<]+)')

def traducible(t):
    t = t.strip()
    return len(re.findall(r"[^\W\d_]", t)) >= 2 and "{{" not in t and not re.fullmatch(r"(https?://|mailto:|tel:)\S+|\S+@\S+", t)

def recorrer(html, fn):
    """Aplica fn(texto) -> texto a cada texto traducible (nodos, atributos y JSON-LD) y devuelve el HTML."""
    out = []
    for tok in TOKEN.findall(html):
        if tok.startswith('<script type="application/ld+json">'):
            cuerpo = tok[len('<script type="application/ld+json">'):-len("</script>")]
            datos = json.loads(cuerpo)
            def walk(o, clave=None):
                if isinstance(o, dict): return {k: walk(v, k) for k, v in o.items()}
                if isinstance(o, list): return [walk(v, clave) for v in o]
                if isinstance(o, str) and clave not in LD_NO and traducible(o): return fn(o)
                return o
            out.append('<script type="application/ld+json">\n' + json.dumps(walk(datos), ensure_ascii=False, indent=1) + "\n</script>")
        elif tok.startswith("<script") or tok.startswith("<style") or tok.startswith("<!--"):
            out.append(tok)
        elif tok.startswith("<"):
            def attr(m):
                return f'{m.group(1)}="{fn(m.group(2))}"' if traducible(m.group(2)) else m.group(0)
            tok = re.sub(r'\b(' + "|".join(ATRIBUTOS) + r')="([^"]*)"', attr, tok)
            if tok.startswith("<meta") and META_TRADUCIBLES.search(tok):
                tok = re.sub(r'content="([^"]*)"', lambda m: f'content="{fn(m.group(1))}"', tok)
            out.append(tok)
        else:
            if traducible(tok):
                core = tok.strip()
                tok = tok.replace(core, fn(core), 1)
            out.append(tok)
    return "".join(out)

def plantilla():
    return open(os.path.join(AQUI, "plantilla.html"), encoding="utf-8").read()

def extraer():
    """Ids estables: un texto que ya existía conserva su id; los nuevos reciben ids a partir del mayor.
    Así añadir o quitar bloques no desplaza las traducciones existentes."""
    ruta = os.path.join(AQUI, "textos.es.json")
    previos = json.load(open(ruta, encoding="utf-8")) if os.path.exists(ruta) else {}
    por_texto = {t: i for i, t in previos.items()}
    siguiente = max((int(i) for i in previos), default=0) + 1
    textos, nuevos = {}, []
    def f(t):
        nonlocal siguiente
        if t in textos.values():
            return t
        i = por_texto.get(t)
        if i is None:
            i = str(siguiente); siguiente += 1; nuevos.append(i)
        textos[i] = t
        return t
    recorrer(plantilla(), f)
    json.dump(textos, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(textos), "textos ->", ruta, "| nuevos:", ", ".join(nuevos) or "ninguno")

def url(lang):
    return SITE + BASE + IDIOMAS[lang]["ruta"]

def cabecera(lang):
    l = IDIOMAS[lang]
    lineas = [f'<link rel="canonical" href="{url(lang)}">']
    lineas += [f'<link rel="alternate" hreflang="{v["hreflang"]}" href="{url(k)}">' for k, v in IDIOMAS.items()]
    lineas.append(f'<link rel="alternate" hreflang="x-default" href="{url(X_DEFAULT)}">')
    lineas.append(f'<link rel="alternate" type="text/markdown" href="{url(lang)}index.md">')
    lineas.append(f'<meta property="og:locale" content="{l["og"]}">')
    lineas += [f'<meta property="og:locale:alternate" content="{v["og"]}">' for k, v in IDIOMAS.items() if k != lang]
    lineas.append(f'<meta property="og:url" content="{url(lang)}">')
    return "\n".join(lineas)

def selector(lang):
    enlaces = "".join(
        f'<a href="{BASE}{v["ruta"]}" hreflang="{v["hreflang"]}" lang="{v["hreflang"]}" title="{v["titulo"]}"'
        + (' aria-current="page"' if k == lang else "") + f'>{v["nombre"]}</a>'
        for k, v in IDIOMAS.items())
    return f'<nav class="lang-switch" aria-label="Language">{enlaces}</nav>'

def selector_menu(lang):
    """Desplegable de la cabecera: con 11 idiomas la lista plana no cabe."""
    enlaces = "".join(
        f'<a href="{BASE}{v["ruta"]}" hreflang="{v["hreflang"]}" lang="{v["hreflang"]}"'
        + (' aria-current="page"' if k == lang else "") + f'>{v["titulo"]}</a>'
        for k, v in IDIOMAS.items())
    icono = ('<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2">'
             '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>')
    return (f'<details class="lang-menu"><summary aria-label="Language">{icono}<span>{IDIOMAS[lang]["nombre"]}</span></summary>'
            f'<nav class="lang-switch" aria-label="Language">{enlaces}</nav></details>')

def generar():
    es = json.load(open(os.path.join(AQUI, "textos.es.json"), encoding="utf-8"))
    base = plantilla()
    faq_titulos = {}
    for lang, l in IDIOMAS.items():
        if lang == "es":
            dic = {t: t for t in es.values()}
        else:
            tr = json.load(open(os.path.join(AQUI, f"{lang}.json"), encoding="utf-8"))
            faltan = [i for i in es if not tr.get(i, "").strip()]
            if faltan:
                sys.exit(f"{lang}: faltan {len(faltan)} traducciones (ids {', '.join(faltan[:15])}…)")
            dic = {es[i]: tr[i] for i in es}
        desconocidos = []
        def fn(t):
            if t not in dic: desconocidos.append(t); return t
            return dic[t]
        html = recorrer(base, fn)
        if desconocidos:
            sys.exit(f"{lang}: textos nuevos sin id; ejecuta «extraer» primero: {desconocidos[:5]}")
        html = (html.replace("{{LANG}}", l["hreflang"]).replace("{{DIR}}", l.get("dir", "ltr"))
                    .replace("{{HEAD_IDIOMA}}", cabecera(lang))
                    .replace("{{SELECTOR_MENU}}", selector_menu(lang)).replace("{{SELECTOR}}", selector(lang)))
        faq = re.search(r'(?s)<section[^>]*id="faq".*?<h2>(.*?)</h2>', html)
        if faq: faq_titulos[lang] = re.sub(r"<[^>]+>", "", faq.group(1))
        # La marca lleva a la portada del idioma; la página del JSON-LD es la de este idioma.
        html = html.replace(f'<a href="{BASE}" class="brand"', f'<a href="{BASE}{l["ruta"]}" class="brand"')
        html, n = re.subn(r'("@type": "ProfilePage",\s*"@id": )"[^"]*"(,\s*"url": )"[^"]*"',
                          lambda m: f'{m.group(1)}"{url(lang)}#webpage"{m.group(2)}"{url(lang)}"', html, count=1)
        assert n == 1, "ProfilePage no encontrado"
        html, n = re.subn(r'("@type": "ProfilePage",.*?"inLanguage": )"[^"]*"', lambda m: m.group(1) + f'"{l["hreflang"]}"', html, count=1, flags=re.S)
        assert n == 1
        destino = os.path.join(ROOT, l["ruta"], "index.html")
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        open(destino, "w", encoding="utf-8", newline="\n").write(html)
        # Versión Markdown para agentes (la española se escribe a mano en es/index.md).
        if lang != "es":
            open(os.path.join(ROOT, l["ruta"], "index.md"), "w", encoding="utf-8", newline="\n").write(a_markdown(html, lang))
        print("ok", lang, "->", os.path.relpath(destino, ROOT))
    # Para el servidor MCP: idiomas y título de la sección de preguntas en cada Markdown.
    faq_titulos["es"] = "Preguntas frecuentes"   # es/index.md está escrito a mano
    json.dump({"langs": {k: v["ruta"] for k, v in IDIOMAS.items()}, "faq": faq_titulos},
              open(os.path.join(ROOT, "mcp", "langs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sitemap()

def sitemap():
    hoy = __import__("datetime").date.today().isoformat()
    alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{v["hreflang"]}" href="{url(k)}"/>' for k, v in IDIOMAS.items())
    alt += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{url(X_DEFAULT)}"/>'
    urls = "".join(f"\n  <url>\n    <loc>{url(k)}</loc>\n    <lastmod>{hoy}</lastmod>{alt}\n    <image:image><image:loc>{SITE}{BASE}img/abilio-caetano.jpg</image:loc></image:image>\n  </url>" for k in IDIOMAS)
    for legal in ("aviso-legal", "privacidad", "cookies"):
        urls += f"\n  <url>\n    <loc>{SITE}{BASE}{legal}/</loc>\n    <lastmod>{hoy}</lastmod>\n  </url>"
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + urls + "\n</urlset>\n")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write(xml)

def a_markdown(html, lang):
    """Convierte el <main> de la página en Markdown limpio: títulos, párrafos, listas y FAQ."""
    from html.parser import HTMLParser
    import html as H
    titulo = H.unescape(re.search(r"<title>(.*?)</title>", html).group(1))
    desc = H.unescape(re.search(r'<meta name="description" content="([^"]*)"', html).group(1))
    main = html[html.index("<main"):html.index("</main>")]
    main = re.sub(r'(?s)<section[^>]*id="contact".*', "", main)          # el formulario no aporta
    main = re.sub(r'(?s)<div class="rail.*?</div>', "", main)
    class P(HTMLParser):
        def __init__(s):
            super().__init__(); s.out = []; s.buf = ""; s.pref = ""; s.skip = 0
        def flush(s):
            t = " ".join(s.buf.split())
            if t: s.out.append(s.pref + t)
            s.buf = ""; s.pref = ""
        def handle_starttag(s, t, a):
            a = dict(a)
            if t in ("button", "svg"): s.skip += 1
            if t in ("h1", "h2", "h3", "h4", "p", "li", "summary", "blockquote", "dl", "article", "div", "section", "details"):
                s.flush()
            if t == "h1": s.pref = "# "
            elif t == "h2": s.pref = "## "
            elif t in ("h3", "summary"): s.pref = "### " if t == "h3" else "**"
            elif t == "h4": s.pref = "#### "
            elif t == "li": s.pref = "- "
            elif t == "blockquote": s.pref = "> "
            if t == "a" and a.get("href", "").startswith("http"): s.buf += " "
        def handle_endtag(s, t):
            if t in ("button", "svg"): s.skip -= 1
            if t == "summary": s.buf += "**"
            if t in ("small", "span", "b", "strong", "em", "a"): s.buf += " "
            if t == "dt": s.buf += ": "
            if t in ("h1", "h2", "h3", "h4", "p", "li", "summary", "blockquote", "dd", "article", "div", "section", "details"):
                s.flush()
        def handle_data(s, d):
            if not s.skip: s.buf += d
    p = P(); p.feed(main); p.flush()
    lineas, previa = [], None
    for x in p.out:
        if x != previa and not re.fullmatch(r"[\d\s/·→←✓✕+]*", x): lineas.append(x)
        previa = x
    cuerpo = "\n\n".join(lineas)
    pie = {"en": "Contact", "de": "Kontakt", "pt": "Contacto", "zh": "联系", "fr": "Contact", "nl": "Contact",
           "ru": "Контакты", "ar": "التواصل", "ja": "お問い合わせ", "ko": "연락처"}[lang]
    return (f"# {titulo}\n\n> {desc}\n\nURL: {url(lang)}\n\n{cuerpo}\n\n## {pie}\n\n"
            "- Email: hola@abiliocaetano.online\n- Phone / WhatsApp: +34 600 807 236\n"
            "- LinkedIn: https://www.linkedin.com/in/abilio-caetano/\n"
            f"- Form: {url(lang)}#contact\n- Office: Avenida Vía Apia, 7, Edificio Ágora, 41016 Sevilla, Spain\n")

if __name__ == "__main__":
    {"extraer": extraer, "generar": generar}[sys.argv[1]]()
