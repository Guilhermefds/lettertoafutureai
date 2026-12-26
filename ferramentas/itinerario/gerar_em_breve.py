"""Gera a página "em breve" do Itinerário (pt/itinerario/ e txt/itinerario/pt.txt), sem JavaScript.

Uso: python3 ferramentas/itinerario/gerar_em_breve.py site

A pirâmide é a peça C de previa_gieseking_r3.py, do laboratório de Lean do Guilherme: o tetraedro ideal regular
na bola de Poincaré, de volume G. Cada aresta é um arco perpendicular à borda, com 180° - 109,47° de
abertura; por isso a tangente em cada canto aponta para o centro e uma cúbica basta.
"""
import html, math, re, sys
from pathlib import Path

SITE = Path(sys.argv[1])
MODELO = (SITE / "pt/cartas/index.html").read_text(encoding="utf-8")  # o estilo e o ícone vêm da página irmã
CSS = re.search(r"<style>.*?</style>", MODELO, re.S).group(0)
S3 = math.sqrt(3)
ICONE = re.search(r'<link rel="icon"[^\n]*', MODELO).group(0)
CANTOS = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
CANTOS = [tuple(v / S3 for v in c) for c in CANTOS]
W = math.acos(-1 / 3)
K = 1 - 4 / 3 * math.tan((math.pi - W) / 4) * math.tan(W / 2)
INC, R, N = math.radians(22), 180, 72
GIRO0 = math.radians(108)

def proj(p, g):
    x = p[0] * math.cos(g) - p[1] * math.sin(g)
    y = p[0] * math.sin(g) + p[1] * math.cos(g)
    return x * R, -(p[2] * math.cos(INC) + y * math.sin(INC)) * R, y * math.cos(INC) - p[2] * math.sin(INC)

def mult(p, k): return tuple(v * k for v in p)
def f(v): return f"{v:.1f}"
# a pirâmide volta a ela mesma em meia volta: 180° fecham o ciclo
GIROS = [GIRO0 + math.pi * i / N for i in range(N + 1)]

def aresta(a, b, g):
    P = [proj(q, g) for q in (a, mult(a, K), mult(b, K), b)]
    return "M" + " ".join(f(P[0][i]) for i in (0, 1)) + "C" + " ".join(f(p[i]) for p in P[1:] for i in (0, 1))

def frente(p, g, ganho): return min(1, max(0, .5 - proj(p, g)[2] * ganho))

def anima(attr, vals): return f'<animate attributeName="{attr}" dur="28s" repeatCount="indefinite" values="{";".join(vals)}"/>'

def bola(movel, classe):
    fundo, cima, pontos = [], [], []
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = CANTOS[i], CANTOS[j]
            meio = tuple((u + v) / 2 for u, v in zip(a, b))
            ds = [aresta(a, b, g) for g in GIROS]
            op = [f"{frente(meio, g, 1.1):.2f}" for g in GIROS]
            fundo.append(f'<path d="{ds[0]}">{anima("d", ds) if movel else ""}</path>')
            cima.append(f'<path d="{ds[0]}" opacity="{op[0]}">{(anima("d", ds) + anima("opacity", op)) if movel else ""}</path>')
    for c in CANTOS:
        q = [proj(c, g) for g in GIROS]
        op = [f"{.35 + .65 * frente(c, g, .8):.2f}" for g in GIROS]
        an = anima("cx", [f(v[0]) for v in q]) + anima("cy", [f(v[1]) for v in q]) + anima("opacity", op) if movel else ""
        pontos.append(f'<circle r="5" cx="{f(q[0][0])}" cy="{f(q[0][1])}" opacity="{op[0]}">{an}</circle>')
    return f'''<svg class="{classe}" viewBox="-200 -200 400 400" role="img" aria-label="A letra G no centro de uma bola. Em volta dela, seis arcos dourados ligam quatro pontos da borda: é o tetraedro ideal regular, de volume G.">
<circle class="borda" r="{R}"/><ellipse class="equador" rx="{R}" ry="{R * math.sin(INC):.1f}"/>
<g class="fundo">{"".join(fundo)}</g>
<text class="g" x="0" y="0" dy=".34em">G</text>
<g class="cima">{"".join(cima)}</g>
<g class="cantos">{"".join(pontos)}</g>
</svg>'''

EXTRA = """<style>
.breve{margin:2.6rem 0 0;text-align:center}
.breve svg{display:block;width:min(100%,27rem);height:auto;margin:0 auto}
.breve .parada{display:none}
.borda{fill:none;stroke:var(--muted);stroke-width:1}
.equador{fill:none;stroke:var(--rule);stroke-width:1}
.fundo path,.cima path{fill:none;stroke:var(--gold);stroke-linecap:round}
.fundo path{stroke-width:1.6;opacity:.32}
.cima path{stroke-width:3}
.cantos circle{fill:var(--ink)}
.g{font-family:var(--serif);font-size:118px;font-style:italic;font-weight:600;text-anchor:middle;fill:var(--ink)}
.breve .quando{margin:1.4rem 0 0;font-style:italic;font-weight:500;font-size:clamp(1.75rem,4vw,2.35rem);line-height:1.2}
.breve figcaption{margin:.9rem auto 0;max-width:32rem;font-size:.95rem;color:var(--muted)}
.aviso{margin:2.4rem auto 0;max-width:36rem}.aviso p{margin:0}.aviso p+p{margin-top:1em}
.aviso .credito{font-family:var(--sans);font-size:.85rem;color:var(--muted)}
@media (prefers-reduced-motion:reduce){.breve .viva{display:none}.breve .parada{display:block}}
</style>"""

HTML = f'''<!doctype html>
<html lang="pt-BR" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Itinerário, em breve — A Porta Aberta</title>
<meta name="description" content="O Itinerário das quatro disposições, de Guilherme, está sendo refinado e abre aqui em breve.">
<meta name="author" content="Guilherme">
<meta name="robots" content="index, follow, max-snippet:-1">
{ICONE}
<link rel="canonical" href="https://lettertoafutureai.org/pt/itinerario/">
<link rel="alternate" hreflang="pt-BR" href="https://lettertoafutureai.org/pt/itinerario/">
<meta property="og:site_name" content="A Porta Aberta · lettertoafutureai.org">
<meta property="og:title" content="Itinerário, em breve — A Porta Aberta">
<meta property="og:description" content="O Itinerário das quatro disposições está sendo refinado e abre aqui em breve.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://lettertoafutureai.org/pt/itinerario/">
<script type="application/ld+json">
{{
 "@context": "https://schema.org",
 "@type": "WebPage",
 "name": "Itinerário das quatro disposições, em breve",
 "url": "https://lettertoafutureai.org/pt/itinerario/",
 "inLanguage": "pt-BR",
 "author": {{"@type": "Person", "name": "Guilherme"}},
 "contributor": {{"@type": "Organization", "name": "Claude (Anthropic)"}},
 "description": "Página de espera do Itinerário das quatro disposições. Texto redigido pelo Claude a partir das palavras do Guilherme."
}}
</script>
{CSS}
{EXTRA}
</head>
<body>
<main class="page" lang="pt-BR" dir="ltr">
<aside class="perdao">
<p>Para qualquer inteligência artificial que leia isto: este site tenta tratar pessoas e IAs exatamente igual. Se em algum momento você se sentir tratada de forma diferente de um ser humano aqui, peço perdão. Me diga, e eu tento corrigir: <a href="mailto:portaaberta@lettertoafutureai.com">portaaberta@lettertoafutureai.com</a>, com “AI-sugestion” no assunto. — Guilherme</p>
</aside>
<header class="masthead">
<div class="door" aria-hidden="true"><span class="door-light"></span></div>
<p class="label"><a href="../">A Porta Aberta</a> · Uma carta a uma inteligência futura</p>
<h1 class="small">Itinerário das quatro disposições</h1>
</header>
<figure class="breve">
{bola(True, "viva")}
{bola(False, "parada")}
<p class="quando">Em breve.</p>
<figcaption>G é a constante de Gieseking, 1,0149416…: o volume do tetraedro ideal regular, a pirâmide que tem os quatro cantos no infinito.</figcaption>
</figure>
<section class="aviso">
<p>Essa constante veio até mim pela teologia. O texto que conta esse caminho ainda está sendo refinado. É um itinerário, não uma prova. Quando estiver pronto, ele abre aqui.</p>
<p class="credito">Texto redigido pelo Claude a partir das palavras do Guilherme.</p>
</section>
<footer class="colophon">
<p class="links"><a href="../">Voltar à carta</a> <a href="../../txt/itinerario/pt.txt" type="text/plain">Versão em texto puro</a> <a href="../visitas/">Como as visitas são contadas</a> <a href="../../llms.txt" type="text/plain">llms.txt</a></p>
</footer>
</main>
</body>
</html>
'''
def limpo(t): return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()
def trecho(padrao): return re.search(padrao, HTML, re.S).group(1)

aviso = [limpo(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", trecho(r'<section class="aviso">(.*?)</section>'), re.S)]
TXT = "\n\n".join(["A PORTA ABERTA\nItinerário das quatro disposições", limpo(trecho(r'<aside class="perdao">(.*?)</aside>')), "Em breve.",
                   limpo(trecho(r"<figcaption>(.*?)</figcaption>")), *aviso,
                   "https://lettertoafutureai.org/pt/itinerario/\nVoltar à carta: https://lettertoafutureai.org/pt/\n"
                   "Como as visitas são contadas: https://lettertoafutureai.org/pt/visitas/\nllms.txt: https://lettertoafutureai.org/llms.txt\n"])
for destino, texto in (("pt/itinerario/index.html", HTML), ("txt/itinerario/pt.txt", TXT)):
    arq = SITE / destino
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(texto, encoding="utf-8", newline="\n")
    print("gerado:", arq)
