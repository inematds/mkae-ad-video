#!/usr/bin/env python3
"""anuncio.py — um anúncio de IA em blocos, em qualquer gerador de vídeo (ou em nenhum).

O anúncio mora num arquivo só (plano.json). O gerador é trocável (motores.json).

  anuncio.py novo <pasta>                       cria um plano para preencher
  anuncio.py motores                            mostra os geradores e o que muda em cada um
  anuncio.py confere <pasta>                    confere o plano antes de gastar
  anuncio.py pedidos <pasta> --motor kling      escreve os pedidos prontos para colar e a lista do que anexar
  anuncio.py custo <pasta> --motor kling        quantos clipes e segundos; com --preco, quanto custa
  anuncio.py quadros <pasta>                    faz as imagens paradas pelo Codex (assinatura do ChatGPT)
  anuncio.py camera <pasta>                     anima as imagens sem gerador de vídeo
  anuncio.py monta <pasta> --motor kling        corta, acerta o volume, põe voz, som e cartela
  anuncio.py troca <pasta> <nova> --marca m.json   mesmo anúncio, outra marca: diz só o que refazer

Só biblioteca padrão do Python 3.9+. Para camera e monta: ffmpeg. Para quadros: Codex CLI.
"""
import argparse
import concurrent.futures
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TAMANHOS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
CAMERAS = {"aproxima", "afasta", "direita", "esquerda", "sobe", "desce", "batida", "treme", "parada"}
MARCAS = {"site", "produto"}
SOBRA = 1.3  # o autor da receita gerou 9 blocos para usar 7
FPS = 30
CAMPOS_MOTOR = ("nome", "onde", "corte_interno", "som", "duracoes", "entrada", "idioma", "fonte", "conferido_em", "testado")


class Erro(Exception):
    """Mensagem para a pessoa, sem rastro de programa."""


# ---------- plano ----------

def ler_json(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Erro(f"Não achei {caminho}.")
    except json.JSONDecodeError as e:
        raise Erro(f"{caminho} tem um erro de escrita na linha {e.lineno}: {e.msg}.")


def motores():
    return {k: v for k, v in ler_json(AQUI / "motores.json").items() if not k.startswith("_")}


def motor(nome):
    nome = nome or os.environ.get("INEMA_VIDEO_MOTOR", "").strip() or "camera"
    todos = motores()
    if nome not in todos:
        raise Erro(f"Não conheço o motor '{nome}'. Tem: {', '.join(todos)}. Outro gerador? Acrescente uma ficha em motores.json.")
    faltam = [c for c in CAMPOS_MOTOR if c not in todos[nome]]
    if faltam:
        raise Erro(f"A ficha '{nome}' em motores.json não tem: {', '.join(faltam)}. O que cada campo quer dizer está no começo do arquivo.")
    return nome, {"refs_max": 3, "avisos": [], **todos[nome]}


def problemas(p):
    """Tudo o que está errado no plano, de uma vez."""
    e = []
    for campo in ("nome", "formato", "personagem", "lugar", "visual", "marca", "blocos", "cenas"):
        if not p.get(campo):
            e.append(f"falta '{campo}'")
    if e:
        return e
    if p["formato"] not in TAMANHOS:
        e.append(f"formato '{p['formato']}' não existe; use {', '.join(TAMANHOS)}")
    for pai, filhos in (("personagem", ("nome", "descricao", "original")), ("visual", ("camera", "proibido")),
                        ("marca", ("nome", "site", "produto", "cartela"))):
        for f in filhos:
            if not p[pai].get(f):
                e.append(f"falta '{pai}.{f}'")
    ids = [c.get("id", "?") for c in p["cenas"]]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        e.append(f"a cena {i} aparece duas vezes")
    usados = [i for b in p["blocos"] for i in b]
    for i in sorted(set(usados) - set(ids)):
        e.append(f"o bloco usa a cena {i}, que não existe")
    for i in ids:
        if usados.count(i) != 1:
            e.append(f"a cena {i} tem de estar em um bloco, e só um (está em {usados.count(i)})")
    if [i for i in usados if i in ids] != ids and not e:
        e.append("a ordem das cenas nos blocos é diferente da ordem da lista de cenas")
    for n, b in enumerate(p["blocos"], 1):
        if not 1 <= len(b) <= 2:
            e.append(f"o bloco {n} tem {len(b)} cenas; use uma ou duas")
    for c in p["cenas"]:
        i = c.get("id", "?")
        for campo in ("quadro", "acao", "som"):
            if not str(c.get(campo, "")).strip():
                e.append(f"cena {i}: falta '{campo}'")
        s = c.get("segundos")
        if not isinstance(s, (int, float)) or isinstance(s, bool) or not 1 <= s <= 10:
            e.append(f"cena {i}: 'segundos' tem de ser um número de 1 a 10")
        elif c.get("fala"):
            pal = len(c["fala"].split())
            if pal / s > 4:
                e.append(f"cena {i}: {pal} palavras em {s:g} s não cabem na boca; aumente os segundos ou corte a fala")
        if c.get("camera", "parada") not in CAMERAS:
            e.append(f"cena {i}: câmera '{c['camera']}' não existe; use {', '.join(sorted(CAMERAS))}")
        if c.get("marca") and c["marca"] not in MARCAS:
            e.append(f"cena {i}: marca tem de ser 'site' ou 'produto'")
        if re.search(r"TROCAR", json.dumps(c, ensure_ascii=False)):
            e.append(f"cena {i}: ainda tem texto TROCAR para preencher")
    if re.search(r"TROCAR", json.dumps({k: p[k] for k in ("personagem", "lugar", "marca")}, ensure_ascii=False)):
        e.append("personagem, lugar ou marca ainda têm texto TROCAR para preencher")
    return e


def abrir(pasta):
    pasta = Path(pasta)
    p = ler_json(pasta / "plano.json")
    ruins = problemas(p)
    if ruins:
        raise Erro("O plano ainda não está pronto:\n  - " + "\n  - ".join(ruins))
    return pasta, p


def usa_marca(c, campos=None):
    """A cena (ou estes campos dela) cita a marca?"""
    texto = json.dumps({k: v for k, v in c.items() if campos is None or k in campos}, ensure_ascii=False)
    return any("{{" + k + "}}" in texto for k in ("nome", "site", "produto"))


def cenas_da_marca(p):
    """(cenas a refazer, imagens a refazer): fala com o nome da marca muda o clipe, mas não a imagem."""
    img = {c["id"] for c in p["cenas"] if c.get("marca") or usa_marca(c, ("quadro", "quadro_b", "textos"))}
    return img | {c["id"] for c in p["cenas"] if usa_marca(c)}, img


def trocar_marca(texto, p):
    m = p["marca"]
    for k in ("nome", "site", "produto"):
        texto = texto.replace("{{" + k + "}}", str(m[k]))
    return texto


# ---------- pedidos ----------

def duracao(m, precisa):
    """Menor duração que o gerador aceita e em que a cena cabe."""
    d = m["duracoes"]
    if isinstance(d, list):
        for s in sorted(d):
            if s >= precisa:
                return s
        raise Erro(f"{m['nome']} vai até {max(d)} s, e o bloco pede {precisa:g} s. Divida o bloco.")
    s = max(d["min"], math.ceil(precisa))
    if s > d["max"]:
        raise Erro(f"{m['nome']} vai até {d['max']} s, e o bloco pede {precisa:g} s. Divida o bloco.")
    return s


def cabe_bloco(m):
    """Duas cenas num clipe pedem 3 imagens: o personagem e as duas cenas."""
    return m["corte_interno"] and (m["entrada"] != "referencias" or m["refs_max"] >= 3)


def refs_clipe(m, cenas):
    """Imagens a anexar, na ordem, sem passar do limite do gerador."""
    r = [f"quadros/cena-{c['id']}.jpg" for c in cenas]
    return ["quadros/personagem.jpg"] + r if m["entrada"] == "referencias" and m["refs_max"] > len(r) else r


def clipes(p, m):
    """Quais clipes gerar neste motor: [(nome do arquivo, [cenas], segundos)]."""
    por_id = {c["id"]: c for c in p["cenas"]}
    saida = []
    for n, b in enumerate(p["blocos"], 1):
        cenas = [por_id[i] for i in b]
        if len(cenas) == 2 and cabe_bloco(m):
            saida.append((f"bloco-{n}", cenas, duracao(m, sum(c["segundos"] for c in cenas))))
        else:
            saida += [(f"cena-{c['id']}", [c], duracao(m, c["segundos"])) for c in cenas]
    return saida


def bloco_visual(p):
    v = p["visual"]
    return f"Visual: {v['camera']}\nProibido: {v['proibido']}"


def quem_e_quem(p):
    per = p["personagem"]
    t = f"{per['nome']}: {per['descricao']} {per['original']}"
    return t + (f" {per['copia']}" if per.get("copia") else "")


def pedido_personagem(p):
    per = p["personagem"]
    vistas = [f"à esquerda, o original: {per['original']}"]
    if per.get("copia"):
        vistas.append(f"no centro, a cópia: {per['copia']}")
    vistas.append("à direita, o mesmo rosto de perfil três quartos")
    return (f"Foto de prova de figurino, {p['formato']}, com a MESMA pessoa em {len(vistas)} enquadramentos lado a lado.\n"
            f"Pessoa (personagem inventado, não é ninguém real): {per['descricao']}\n" + "\n".join(f"- {v}" for v in vistas) +
            f"\nParede lisa ao fundo, luz comum de teto.\n{bloco_visual(p)}\nSem texto na imagem.\n")


def pedido_lugar(p):
    return (f"Foto de locação VAZIA, {p['formato']}, antes de a equipe chegar.\nLugar: {p['lugar']}\n{bloco_visual(p)}\n"
            "Nenhuma pessoa, nenhum texto, nenhum logotipo.\n")


def pedido_quadro(p, c, b=False):
    linhas = [f"Fotograma parado de um comercial de comédia, {p['formato']}.",
              f"Imagem 1 é QUEM: o mesmo rosto, cabelo e corpo de {p['personagem']['nome']}.",
              "Imagem 2 é ONDE: o mesmo lugar, com os mesmos móveis e a mesma luz."]
    if c.get("marca"):
        o_que = "a página real do site, que tem de aparecer igual na tela" if c["marca"] == "site" else "o produto real, com a mesma forma e o mesmo rótulo"
        linhas.append(f"Imagem 3 é a MARCA: {o_que}.")
    if b:
        linhas.append("A última imagem é a cena um instante antes. Mantenha enquadramento, luz e objetos; mude só o gesto.")
    linhas += [quem_e_quem(p), bloco_visual(p), "", f"CENA {c['id']}: {trocar_marca(c['quadro_b'] if b else c['quadro'], p)}"]
    if c.get("textos"):
        linhas.append("Textos que aparecem na cena, escritos exatamente assim: " + ", ".join(f'"{trocar_marca(t, p)}"' for t in c["textos"]) + ".")
        linhas.append("Nenhum outro texto legível.")
    else:
        linhas.append("Nenhum texto legível na cena" + (", além do que já está na imagem da MARCA." if c.get("marca") else "."))
    return "\n".join(linhas) + "\n"


def num(x):
    return f"{x:.1f}".replace(".", ",")


def pedido_cena(p, c, m, ini, fim, rotulo):
    t = [f"{num(ini)}s a {num(fim)}s ({rotulo}): {trocar_marca(c['acao'], p)}"]
    if m["som"] in ("nativo", "boca"):
        if c.get("fala"):
            t.append(f"Fala, em português do Brasil, {c.get('voz', 'voz do personagem')}: \"{trocar_marca(c['fala'], p)}\"")
        t.append(f"Som desta cena: {trocar_marca(c['som'], p)}.")
    return " ".join(t)


def pedido_clipe(p, m, cenas, seg):
    linhas = [f"Clipe de {seg} segundos, {p['formato']}, comercial de comédia filmado de verdade."]
    if len(refs_clipe(m, cenas)) > len(cenas):
        linhas.append(f"Imagem 1 é QUEM ({p['personagem']['nome']}). " +
                      " ".join(f"Imagem {i} é a cena {c['id']}." for i, c in enumerate(cenas, 2)))
    else:
        linhas.append("A imagem anexada é o PRIMEIRO QUADRO. Continue a partir dela, sem trocar rosto, roupa, lugar ou luz.")
    linhas += [quem_e_quem(p), bloco_visual(p), ""]
    if len(cenas) == 2:
        a, b = cenas
        meio = a["segundos"]
        linhas.append(pedido_cena(p, a, m, 0, meio, "cena A"))
        linhas.append(f"CORTE SECO em {num(meio)}s. Antes do corte, {p['personagem']['nome']} segura o gesto por um instante.")
        linhas.append(pedido_cena(p, b, m, meio, seg, "cena B"))
    else:
        linhas.append(pedido_cena(p, cenas[0], m, 0, seg, "cena única, sem corte"))
        if seg > cenas[0]["segundos"] + 0.5:
            linhas.append(f"A ação principal acontece nos primeiros {num(cenas[0]['segundos'])} segundos; depois, só um movimento leve.")
    if m["som"] == "nao":
        linhas.append("Clipe sem fala. Uma ação só, com peso e movimento natural.")
    else:
        linhas.append("Sem música: ela entra na montagem.")
    return "\n".join(linhas) + "\n"


def anexos(p, c, b=False):
    a = ["quadros/personagem.jpg", "quadros/lugar.jpg"]
    if c.get("marca"):
        a.append(p["marca"].get("imagem_" + c["marca"]) or f"(a foto ou o print do {c['marca']})")
    if b:
        a.append(f"quadros/cena-{c['id']}.jpg")
    return a


def cmd_pedidos(a):
    pasta, p = abrir(a.pasta)
    nome, m = motor(a.motor)
    raiz = pasta / "pedidos"
    q, v = raiz / "1-imagens", raiz / f"2-clipes-{nome}"
    q.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(v, ignore_errors=True)
    (q / "personagem.txt").write_text(pedido_personagem(p), encoding="utf-8")
    (q / "lugar.txt").write_text(pedido_lugar(p), encoding="utf-8")
    ref = p["personagem"].get("referencia")
    lista = [f"# {p['nome']}: o que fazer com {m['nome']}", "", "## 1. Imagens paradas", "",
             "Faça e corrija aqui. Refazer imagem custa pouco; refazer vídeo custa caro.", "",
             "| Pedido | Anexe, nesta ordem | Salve como |", "|---|---|---|",
             f"| personagem.txt | {ref or 'nada'} | quadros/personagem.jpg |", "| lugar.txt | nada | quadros/lugar.jpg |"]
    for c in p["cenas"]:
        for b in ([False, True] if c.get("quadro_b") else [False]):
            s = "b" if b else ""
            (q / f"cena-{c['id']}{s}.txt").write_text(pedido_quadro(p, c, b), encoding="utf-8")
            lista.append(f"| cena-{c['id']}{s}.txt | {', '.join(anexos(p, c, b))} | quadros/cena-{c['id']}{s}.jpg |")
    lista += ["", f"## 2. Vídeo: {m['nome']}", ""]
    if m["entrada"] == "nenhuma":
        lista += ["Este caminho não usa gerador de vídeo. Com as imagens na pasta `quadros/`, rode:", "",
                  f"    python3 anuncio.py camera {a.pasta}"]
    else:
        v.mkdir(parents=True)
        lista += [f"Onde: {m['onde']}.", "", "Confira o preço na tela ANTES de gerar. Faça um clipe, olhe, e só então faça os outros.", "",
                  "| Pedido | Segundos | Anexe, nesta ordem | Salve como |", "|---|---|---|---|"]
        for arq, cenas, seg in clipes(p, m):
            texto = pedido_clipe(p, m, cenas, seg)
            if m["idioma"] == "en":
                texto = "[Peça à sua IA: passe este pedido para inglês, sem mudar o sentido.]\n\n" + texto
            (v / f"{arq}.txt").write_text(texto, encoding="utf-8")
            lista.append(f"| {arq}.txt | {seg} | {', '.join(refs_clipe(m, cenas))} | clipes/{nome}/{arq}.mp4 |")
        lista += ["", "Cuidados com este gerador:", ""] + [f"- {x}" for x in m["avisos"]]
        lista += ["", f"Limites conferidos em {m['conferido_em']} ({m['fonte']}). Testado por nós: {m['testado']}"]
    lista += ["", "## 3. Voz e som", ""]
    if m["som"] == "nativo":
        lista += ["A voz e o som vêm no clipe. Se a voz sair ruim, grave a fala, salve em `voz/` e monte com `--trocar-voz`.", ""]
    else:
        lista += ["Grave no celular ou use o seu programa de voz. Um arquivo por cena.", ""]
    lista += ["| Cena | Fala | Salve como | Som | Salve como |", "|---|---|---|---|---|"]
    for c in p["cenas"]:
        fala = trocar_marca(c.get("fala", ""), p)
        lista.append(f"| {c['id']} | {fala or '(sem fala)'} | {'voz/cena-' + c['id'] + '.wav' if fala else ''} | {trocar_marca(c['som'], p)} | som/cena-{c['id']}.wav |")
    lista += ["", "Música, se quiser: `som/musica.wav`. Use só música que você pode usar em anúncio.", "", "## 4. Montagem", "",
              f"    python3 anuncio.py monta {a.pasta} --motor {nome}", ""]
    (raiz / f"LISTA-{nome}.md").write_text("\n".join(lista), encoding="utf-8")
    print(f"Pedidos prontos em {raiz}. Comece por {raiz / ('LISTA-' + nome + '.md')}")


def cmd_custo(a):
    _, p = abrir(a.pasta)
    nome, m = motor(a.motor)
    if m["entrada"] == "nenhuma":
        print("Câmera por código: 0 clipes para gerar e nenhuma cobrança por vídeo.")
        return
    cl = clipes(p, m)
    seg, usa = sum(s for _, _, s in cl), sum(c["segundos"] for c in p["cenas"])
    print(f"{m['nome']}: {len(cl)} clipes, {seg} s para gerar, {num(usa)} s usados no anúncio.")
    com = math.ceil(len(cl) * SOBRA)
    print(f"Reserve para refazer: até {com} clipes (o autor da receita gerou 9 para usar 7).")
    if a.preco is None:
        print("Veja na tela do serviço o preço de UM segundo e rode de novo com --preco. Não chutamos preço.")
    else:
        if a.preco < 0:
            raise Erro("O preço não pode ser negativo.")
        print(f"Sem refazer: {seg * a.preco:g}. Com a reserva: {seg * a.preco * com / len(cl):.0f}. Na mesma unidade do preço que você digitou.")


# ---------- ferramentas de vídeo ----------

def rodar(cmd, **k):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **k)
    if r.returncode:
        raise Erro(f"{cmd[0]} falhou:\n{(r.stderr or r.stdout)[-900:]}")
    return r


def precisa_ffmpeg():
    for b in ("ffmpeg", "ffprobe"):
        if not shutil.which(b):
            raise Erro(f"Falta o {b}. Instale o ffmpeg (ffmpeg.org) e rode de novo.")


def info(arq):
    d = json.loads(rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", arq]).stdout)
    return float(d["format"].get("duration", 0)), {s["codec_type"] for s in d["streams"]}


def volume(arq):
    """Volume médio em LUFS; None quando é silêncio ou curto demais para medir."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arq), "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    v = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(v[-1]) if v and float(v[-1]) > -60 else None


def ganho(arq, alvo):
    v = volume(arq)
    return 0.0 if v is None else max(-30.0, min(24.0, alvo - v))


def achar(pasta, base):
    for ext in (".wav", ".mp3", ".m4a", ".ogg", ".flac"):
        if (pasta / (base + ext)).exists():
            return pasta / (base + ext)


def achar_img(pasta, base):
    for ext in (".jpg", ".png", ".jpeg", ".webp"):
        if (pasta / "quadros" / (base + ext)).exists():
            return pasta / "quadros" / (base + ext)


def corte_real(arq, esperado, dur):
    """Onde o corte aconteceu de verdade. Os geradores adiantam: procuramos perto do ponto pedido."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-an", "-vf", "select='gt(scene,0.2)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True)
    pts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    perto = [t for t in pts if abs(t - esperado) <= 1.2 and 0.4 < t < dur - 0.4]
    return min(perto, key=lambda t: abs(t - esperado)) if perto else None


def filtro_camera(mov, dur, w, h):
    n = max(2, round(dur * FPS))
    t = f"(on/{n - 1})"
    suave = f"({t}*{t}*(3-2*{t}))"
    cx, cy = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    z, x, y = "1.0", cx, cy
    if mov == "aproxima":
        z = f"1+0.16*{suave}"
    elif mov == "afasta":
        z = f"1.18-0.16*{suave}"
    elif mov in ("direita", "esquerda"):
        z = "1.14"
        x = f"(iw-iw/zoom)*{suave if mov == 'direita' else '(1-' + suave + ')'}"
    elif mov in ("sobe", "desce"):
        z = "1.14"
        y = f"(ih-ih/zoom)*{suave if mov == 'desce' else '(1-' + suave + ')'}"
    elif mov == "batida":
        z = f"if(lt(on,6),1+0.2*on/6,1.2+0.03*{t})"
    elif mov == "treme":
        z = "1.08"
        x = f"{cx}+iw*0.012*sin(on*1.9)*exp(-on/22)"
        y = f"{cy}+ih*0.014*sin(on*2.7)*exp(-on/22)"
    return (f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase:flags=lanczos,crop={w * 2}:{h * 2},"
            f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={w}x{h}:fps={FPS},setsar=1,format=yuv420p")


def animar(img, saida, mov, dur, w, h):
    n = max(2, round(dur * FPS))
    rodar(["ffmpeg", "-y", "-v", "error", "-i", img, "-vf", filtro_camera(mov, dur, w, h), "-frames:v", n,
           "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-r", FPS, saida])


def cmd_camera(a):
    precisa_ffmpeg()
    pasta, p = abrir(a.pasta)
    faltam = [f"quadros/cena-{c['id']}.jpg" for c in p["cenas"] if not achar_img(pasta, f"cena-{c['id']}")]
    if faltam:
        raise Erro("Faltam imagens: " + ", ".join(faltam))
    w, h = TAMANHOS[p["formato"]]
    dest = pasta / "clipes" / "camera"
    dest.mkdir(parents=True, exist_ok=True)

    def uma(c):
        voz = achar(pasta / "voz", f"cena-{c['id']}") if c.get("fala") else None
        dur = max(c["segundos"], info(voz)[0] + 0.45 if voz else 0)
        img, img_b = achar_img(pasta, f"cena-{c['id']}"), achar_img(pasta, f"cena-{c['id']}b")
        saida, mov = dest / f"cena-{c['id']}.mp4", c.get("camera", "aproxima")
        if not img_b:
            animar(img, saida, mov, dur, w, h)
        else:
            t1, t2 = dest / f".{c['id']}a.mp4", dest / f".{c['id']}b.mp4"
            animar(img, t1, mov, dur / 2, w, h)
            animar(img_b, t2, "batida", dur / 2, w, h)
            rodar(["ffmpeg", "-y", "-v", "error", "-i", t1, "-i", t2, "-filter_complex", "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]",
                   "-c:v", "libx264", "-preset", "fast", "-crf", "16", saida])
            t1.unlink(), t2.unlink()
        return f"  {saida.name}: {num(dur)} s, {mov}"
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        for linha in ex.map(uma, p["cenas"]):
            print(linha)
    print(f"Clipes em {dest}. Agora: anuncio.py monta {a.pasta} --motor camera")


def fonte():
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if Path(f).exists():
            return f
    if shutil.which("fc-match"):
        return subprocess.run(["fc-match", "-f", "%{file}", "sans:bold"], capture_output=True, text=True).stdout or None


def texto_cartela(t):
    """O drawtext do ffmpeg 6.1 perde uma letra no fim para cada acento; espaços no fim devolvem as letras."""
    v = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout
    return t + " " * (len(t.encode()) - len(t)) if re.match(r"ffmpeg version n?6\.1", v) else t


def fazer_cartela(pasta, p, saida, w, h, tmp):
    car = p["marca"]["cartela"]
    seg = car.get("segundos", 3)
    img = pasta / car["imagem"] if car.get("imagem") else None
    base = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    fim = ["-t", seg, "-r", FPS, "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", 48000, saida]
    if img:
        if not img.exists():
            raise Erro(f"A cartela aponta para {img}, que não existe.")
        rodar(["ffmpeg", "-y", "-v", "error", "-loop", 1, "-i", img] + base +
              ["-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"] + fim)
        return
    f = fonte()
    cor, letra = car.get("fundo", "#0c0c10").replace("#", "0x"), car.get("letra", "#FACC15").replace("#", "0x")
    vf = []
    for i, (campo, tam, y, c) in enumerate((("titulo", 0.085, 0.36, letra), ("linha", 0.038, 0.53, "white"), ("chamada", 0.03, 0.64, "white"))):
        if car.get(campo) and f:
            arq = tmp / f"cartela{i}.txt"
            arq.write_text(texto_cartela(trocar_marca(car[campo], p)), encoding="utf-8")
            esc = lambda s: str(s).replace("\\", "/").replace(":", "\\:")
            vf.append(f"drawtext=fontfile='{esc(f)}':textfile='{esc(arq)}':fontsize={int(tam * w)}:fontcolor={c}:x=(w-text_w)/2:y={y}*h")
    if not f:
        print("  aviso: não achei fonte no computador; a cartela saiu sem texto. Use 'imagem' na cartela.")
    rodar(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={cor}:s={w}x{h}:r={FPS}"] + base +
          (["-vf", ",".join(vf)] if vf else []) + fim)


def cmd_monta(a):
    precisa_ffmpeg()
    pasta, p = abrir(a.pasta)
    nome, m = motor(a.motor)
    origem = pasta / "clipes" / nome
    cl = clipes(p, m)
    faltam = [f"{n}.mp4" for n, _, _ in cl if not (origem / f"{n}.mp4").exists()]
    if faltam:
        raise Erro(f"Faltam clipes em {origem}: " + ", ".join(faltam))
    w, h = TAMANHOS[p["formato"]]
    tmp = pasta / ".montagem"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    som_do_clipe = m["som"] == "nativo" and not a.trocar_voz
    trechos, avisos = [], []
    for arq, cenas, _ in cl:
        fonte_v = origem / f"{arq}.mp4"
        dur, tipos = info(fonte_v)
        if len(cenas) == 2:
            pedido = cenas[0]["segundos"]
            t = corte_real(fonte_v, pedido, dur)
            if t is None:
                avisos.append(f"{arq}: não achei o corte; usei o ponto pedido ({num(pedido)} s). Olhe esse trecho.")
                t = min(pedido, dur * 0.6)
            elif abs(t - pedido) > 0.1:
                avisos.append(f"{arq}: o corte veio em {num(t)} s, e não em {num(pedido)} s. Ajustei.")
            partes = [(cenas[0], 0.0, t), (cenas[1], t, dur)]
        else:
            partes = [(cenas[0], 0.0, dur)]
        trechos += [(c, fonte_v, ini, fim, "audio" in tipos) for c, ini, fim in partes]

    prontos = []
    for c, fonte_v, ini, fim, tem_audio in trechos:
        voz = achar(pasta / "voz", f"cena-{c['id']}") if c.get("fala") and not som_do_clipe else None
        sfx = achar(pasta / "som", f"cena-{c['id']}") if not som_do_clipe else None
        tem = fim - ini
        quer = max(c["segundos"], info(voz)[0] + 0.3 if voz else 0)
        dur = min(quer, tem)
        if voz and info(voz)[0] + 0.1 > tem:
            avisos.append(f"cena {c['id']}: a fala tem {num(info(voz)[0])} s e o clipe só {num(tem)} s. A fala vai ser cortada.")
        if c.get("fala") and not som_do_clipe and not voz:
            avisos.append(f"cena {c['id']}: falta a voz (voz/cena-{c['id']}.wav).")
        if som_do_clipe and not tem_audio:
            avisos.append(f"cena {c['id']}: o clipe veio sem som.")
        ent = ["-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", fonte_v, "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        fc = [f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},fps={FPS},setsar=1,format=yuv420p[v]"]
        mix, n = ["[1:a]"], 2
        if som_do_clipe and tem_audio:
            pedaco = tmp / f"nativo-{c['id']}.wav"
            rodar(["ffmpeg", "-y", "-v", "error", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", fonte_v, "-vn", "-ar", 48000, "-ac", 2, pedaco])
            ent += ["-i", pedaco]
            fc.append(f"[{n}:a]volume={ganho(pedaco, -16):.1f}dB[n{n}]")
            mix.append(f"[n{n}]")
            n += 1
        for arq, alvo, atraso in ((voz, -16, 100), (sfx, -22, 0)):
            if arq:
                ent += ["-i", arq]
                fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={ganho(arq, alvo):.1f}dB,adelay={atraso}|{atraso}[n{n}]")
                mix.append(f"[n{n}]")
                n += 1
        fc.append("".join(mix) + f"amix=inputs={len(mix)}:duration=first:normalize=0,alimiter=limit=0.9,afade=t=out:st={max(0, dur - 0.05):.3f}:d=0.05[a]")
        saida = tmp / f"trecho-{c['id']}.mp4"
        rodar(["ffmpeg", "-y", "-v", "error"] + ent + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}",
               "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", "-ar", 48000, saida])
        prontos.append(saida)
    cartela = tmp / "cartela.mp4"
    fazer_cartela(pasta, p, cartela, w, h, tmp)
    prontos.append(cartela)

    ent, pares = [], ""
    for i, f in enumerate(prontos):
        ent += ["-i", f]
        pares += f"[{i}:v][{i}:a]"
    fc = f"{pares}concat=n={len(prontos)}:v=1:a=1[v][a0]"
    musica, total = achar(pasta / "som", "musica"), sum(info(f)[0] for f in prontos)
    if musica:
        ent += ["-stream_loop", "-1", "-i", musica]
        fc += (f";[{len(prontos)}:a]aresample=48000,aformat=channel_layouts=stereo,volume={ganho(musica, -27):.1f}dB,"
               f"afade=t=out:st={max(0, total - 1):.2f}:d=1[mu];[a0][mu]amix=inputs=2:duration=first:normalize=0[a]")
    else:
        fc += ";[a0]anull[a]"
    bruto = tmp / "bruto.mov"
    rodar(["ffmpeg", "-y", "-v", "error"] + ent + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
           "-crf", "18", "-c:a", "pcm_s16le", bruto])
    # volume final em duas passadas: mede e só então aplica
    alvo = "loudnorm=I=-14:TP=-1.5:LRA=11"
    med = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(bruto), "-vn", "-af", alvo + ":print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    try:
        j = json.loads(med[med.rindex("{"):med.rindex("}") + 1])
        if float(j["input_i"]) < -60:
            raise ValueError
        af = alvo + ":linear=true:" + ":".join(f"measured_{k}={j[v]}" for k, v in
                                                (("I", "input_i"), ("TP", "input_tp"), ("LRA", "input_lra"), ("thresh", "input_thresh"))) + f":offset={j['target_offset']}"
    except ValueError:
        af = "anull"
        avisos.append("o anúncio está sem som.")
    final = pasta / f"anuncio-{nome}.mp4"
    rodar(["ffmpeg", "-y", "-v", "error", "-i", bruto, "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", 48000,
           "-movflags", "+faststart", final])
    shutil.rmtree(tmp)
    v = volume(final)
    print(f"Anúncio pronto: {final} ({num(info(final)[0])} s, {w}x{h}, volume {v if v is not None else 'mudo'} LUFS)")
    for x in avisos:
        print("  olhe:", x)
    print("Assista uma vez sem som (o corte conta a piada?) e outra com som (algum volume pula?).")


# ---------- imagens pelo Codex ----------

def cmd_quadros(a):
    pasta, p = abrir(a.pasta)
    if not shutil.which("codex"):
        raise Erro("Falta o Codex CLI. Sem ele, use os pedidos da pasta pedidos/1-imagens no ChatGPT, Gemini ou outro gerador de imagem.")
    (pasta / "quadros").mkdir(exist_ok=True)
    fila = [("personagem", pedido_personagem(p), [p["personagem"]["referencia"]] if p["personagem"].get("referencia") else []),
            ("lugar", pedido_lugar(p), [])]
    cenas, gestos = [], []
    for c in p["cenas"]:
        cenas.append((f"cena-{c['id']}", pedido_quadro(p, c), anexos(p, c)))
        if c.get("quadro_b"):
            gestos.append((f"cena-{c['id']}b", pedido_quadro(p, c, True), anexos(p, c, True)))
    extra = os.environ.get("ANUNCIO_CODEX_ARGS", "-s workspace-write").split()

    def uma(item):
        nome, pedido, refs = item
        if achar_img(pasta, nome):
            return nome, "já existe"
        for r in refs:
            if not (pasta / r).exists():
                return nome, f"FALTA a imagem de referência {r}"
        texto = (f"Use a ferramenta image_gen para criar UMA imagem e salve em quadros/{nome}.png. Não crie outros arquivos.\n"
                 + ("As imagens anexadas estão na ordem citada no pedido.\n" if refs else "") + "\n" + pedido)
        cmd = ["codex", "exec", "--skip-git-repo-check"] + extra
        for r in refs:
            cmd += ["-i", r]
        try:
            r = subprocess.run(cmd, input=texto, text=True, capture_output=True, cwd=pasta, timeout=900)
        except subprocess.TimeoutExpired:
            return nome, "FALHOU: passou de 15 minutos"
        png = pasta / "quadros" / f"{nome}.png"
        if not png.exists():
            return nome, "FALHOU: " + (r.stderr or r.stdout)[-200:].replace("\n", " ")
        if shutil.which("ffmpeg"):
            rodar(["ffmpeg", "-y", "-v", "error", "-i", png, "-q:v", 2, png.with_suffix(".jpg")])
            png.unlink()
        return nome, "pronta"
    falhou = False
    for etapa in (fila, cenas, gestos):  # as cenas dependem do personagem e do lugar
        with concurrent.futures.ThreadPoolExecutor(max(1, a.juntas)) as ex:
            for nome, st in ex.map(uma, etapa):
                print(f"  {nome}: {st}", flush=True)
                falhou |= "FAL" in st
        if falhou:
            raise Erro("Parei aqui. Corrija e rode de novo: o que já está pronto não é refeito.")
    print("Imagens prontas. Olhe uma por uma antes de gastar com vídeo. Para refazer uma, apague o arquivo e rode de novo.")


# ---------- outros comandos ----------

def cmd_novo(a):
    d = Path(a.pasta)
    if (d / "plano.json").exists():
        raise Erro(f"{d / 'plano.json'} já existe. Escolha outra pasta.")
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(AQUI / "modelos" / "plano.json", d / "plano.json")
    for s in ("quadros", "voz", "som", "marca"):
        (d / s).mkdir(exist_ok=True)
    print(f"Plano criado em {d / 'plano.json'}. Preencha os textos TROCAR (ou peça à sua IA) e rode: anuncio.py confere {d}")


def cmd_motores(a):
    for k in motores():
        try:
            _, m = motor(k)
        except Erro as e:
            print(f"{k:9} ficha incompleta: {e}")
            continue
        d = m["duracoes"]
        dur = "/".join(map(str, d)) if isinstance(d, list) else f"{d['min']} a {d['max']}"
        som = {"nativo": "voz e som no clipe", "boca": "boca no clipe, voz à parte", "nao": "voz e som à parte"}[m["som"]]
        print(f"{k:9} {m['nome']}\n          {dur} s · {'2 cenas por clipe' if cabe_bloco(m) else '1 cena por clipe'} · {som}\n          testado: {m['testado']}")


def cmd_confere(a):
    _, p = abrir(a.pasta)
    s = sum(c["segundos"] for c in p["cenas"])
    tm = sorted(cenas_da_marca(p)[0])
    print(f"Plano certo: {len(p['blocos'])} blocos, {len(p['cenas'])} cenas, {num(s)} s mais a cartela.")
    print(f"A marca aparece em {len(tm)} cenas ({', '.join(tm) or 'nenhuma'}) e na cartela.")
    print("Isto confere a forma. Se a piada funciona, quem diz é uma pessoa: leia as cenas em voz alta.")


def cmd_troca(a):
    pasta, p = abrir(a.pasta)
    nova = Path(a.nova)
    if (nova / "plano.json").exists():
        raise Erro(f"{nova / 'plano.json'} já existe. Escolha outra pasta.")
    marca = ler_json(a.marca)
    marca = marca.get("marca", marca)
    faltam = [k for k in ("nome", "site", "produto", "cartela") if not marca.get(k)]
    if faltam:
        raise Erro("A marca nova não tem: " + ", ".join(faltam))
    muda, img = cenas_da_marca(p)
    fala = {c["id"] for c in p["cenas"] if usa_marca(c, ("fala",))}
    p["marca"] = marca
    p["nome"] = f"{p['nome']} ({marca['nome']})"
    ruins = problemas(p)
    if ruins:
        raise Erro("Com a marca nova, o plano ficou com problema:\n  - " + "\n  - ".join(ruins))
    for s in ("quadros", "voz", "som", "marca"):
        (nova / s).mkdir(parents=True, exist_ok=True)
        if s == "marca" or not (pasta / s).exists():
            continue
        for f in (pasta / s).iterdir():
            i = re.match(r"cena-(\w+?)b?\.", f.name)
            fora = {"quadros": img, "voz": fala}.get(s, set())
            if f.is_file() and not (i and i.group(1) in fora):
                shutil.copy(f, nova / s / f.name)
    # clipes: reaproveita o que não tem marca
    for d in sorted((pasta / "clipes").glob("*")) if (pasta / "clipes").exists() else []:
        if d.name in motores():
            (nova / "clipes" / d.name).mkdir(parents=True, exist_ok=True)
            for arq, cenas, _ in clipes(p, motores()[d.name]):
                if not muda & {c["id"] for c in cenas} and (d / f"{arq}.mp4").exists():
                    shutil.copy(d / f"{arq}.mp4", nova / "clipes" / d.name)
    (nova / "plano.json").write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
    _, m = motor(a.motor)
    refaz = [n for n, cs, _ in clipes(p, m) if muda & {c["id"] for c in cs}]
    print(f"Anúncio de {marca['nome']} criado em {nova}.")
    print(f"Refazer só: imagens {', '.join('cena-' + i for i in sorted(img)) or 'nenhuma'}; clipes {', '.join(refaz) or 'nenhum'}; e a cartela. O resto foi copiado.")
    if fala:
        print(f"Falas que citam a marca, para gravar de novo se a voz não vier no clipe: {', '.join('cena-' + i for i in sorted(fala))}.")
    print("Coloque o print do site e a foto do produto na pasta marca/. Publique só com o sim do dono da marca.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("motores").set_defaults(f=cmd_motores)
    for nome, f in (("novo", cmd_novo), ("confere", cmd_confere), ("pedidos", cmd_pedidos), ("custo", cmd_custo),
                    ("quadros", cmd_quadros), ("camera", cmd_camera), ("monta", cmd_monta), ("troca", cmd_troca)):
        s = sub.add_parser(nome)
        s.add_argument("pasta")
        s.set_defaults(f=f)
        if nome in ("pedidos", "custo", "monta", "troca"):
            s.add_argument("--motor", help="nome em motores.json; sem isto, vale INEMA_VIDEO_MOTOR ou camera")
        if nome == "custo":
            s.add_argument("--preco", type=float, help="preço de UM segundo, na moeda ou crédito do serviço")
        if nome == "quadros":
            s.add_argument("--juntas", type=int, default=3, help="quantas imagens ao mesmo tempo")
        if nome == "monta":
            s.add_argument("--trocar-voz", action="store_true", help="ignora o som do clipe e usa voz/ e som/")
        if nome == "troca":
            s.add_argument("nova")
            s.add_argument("--marca", required=True)
    a = ap.parse_args()
    try:
        a.f(a)
    except Erro as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
