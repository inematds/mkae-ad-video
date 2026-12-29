# Anúncio em Blocos

[![Anúncio em Blocos: o anúncio com IA no gerador que você já tem](guia/assets/banner.jpg)](https://inematds.github.io/mkae-ad-video/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Você quer um anúncio de comédia para o seu negócio sem assinar mais um serviço por causa dele. O **Anúncio em Blocos** é um kit gratuito: você divide a piada em blocos de duas cenas curtas, e o kit escreve os pedidos para o gerador de vídeo que você já tem. Gerador é o serviço que transforma texto e imagem em vídeo. Já vêm prontas as fichas de Seedance, Kling, Veo, MiniMax, Wan e Agnes. Sem nenhum deles, o kit anima as imagens paradas no seu computador. No fim, ele junta tudo, acerta o volume e põe a sua marca.

## 📖 Guia de uso

Guia completo, com o exemplo pronto: **https://inematds.github.io/mkae-ad-video/guia/** · Construir do zero: **[PLAYBOOK.md](PLAYBOOK.md)**

## Peça para a sua IA fazer com você

```
Leia o repositório https://github.com/inematds/mkae-ad-video (o README, o motores.json e o exemplo/plano.json). Me explique em linguagem simples o que ele faz e o que ele não faz. Não instale nem mude nada antes do meu sim.
Com o meu sim, baixe o kit, rode os testes e me mostre o resultado.
Depois me pergunte, uma coisa por vez: qual é o meu negócio, o que dá errado no dia a dia dele, qual gerador de vídeo eu tenho (ou nenhum) e o formato do anúncio.
Me dê 3 ideias de piada em blocos de duas cenas. Eu escolho uma, e você preenche o plano.json e roda a conferência.
Faça as imagens e me mostre uma por uma antes de seguir.
Se eu tiver gerador, me diga quantos clipes e segundos são, espere eu ver o preço e escreva os pedidos. Comece por um clipe só.
Nunca gere vídeo, gaste crédito, use chave paga ou envie e-mail sem eu pedir.
```

## O que muda em cada gerador

| Nome no kit | Gerador | Clipe | Cenas por clipe | Voz e som | O exemplo de 8 cenas pede |
|---|---|---|---|---|---|
| `seedance` | Seedance 2.6 | 4 a 30 s | duas | no clipe | 4 clipes, 24 s |
| `kling` | Kling 3.0 Omni | 3 a 15 s | duas | boca no clipe, voz à parte | 4 clipes, 24 s |
| `veo` | Veo 3.1 | 8 s | uma | no clipe | 8 clipes, 64 s |
| `minimax` | MiniMax H3 (Hailuo) | 5 a 15 s | uma | no clipe | 8 clipes, 40 s |
| `wan` | Wan 2.6 | 5, 10 ou 15 s | uma | no clipe | 8 clipes, 40 s |
| `agnes` | Agnes | 3 a 20 s | uma | à parte | 8 clipes, 26 s |
| `camera` | nenhum: câmera por código | livre | uma | à parte | nada para gerar |

**Testados por nós de ponta a ponta, em 29/12/2026:** `kling` (114 créditos, 4 clipes sem som, mais a cena do site por código), `minimax` pelo Magnific (4.400 créditos, 8 clipes com voz) e `camera` (nada). Os outros seguem os limites publicados, com fonte e data em [motores.json](motores.json). Em qualquer um, faça um clipe, olhe e só então faça os outros.

## Quanto custa

O guia e o kit são gratuitos. O que pode custar é o gerador de vídeo que você escolher.

- **⚙️ Programa, sem cobrança:** conferir o plano, escrever os pedidos, fazer a conta, animar por código e montar.
- **🧠 IA por assinatura:** as imagens saem pelo Codex e gastam a cota do seu plano do ChatGPT. Dá para usar outro gerador de imagem.
- **🔌 Gerador de vídeo:** você usa no site do serviço, com a sua conta. Confira o preço no site oficial. O kit não chama gerador sozinho.
- **O que nós gastamos no mesmo anúncio:** 114 créditos no Kling e 4.400 no Magnific, em 29/12/2026. Cada serviço tem a sua moeda: um crédito não vale o mesmo que o outro.
- **Referência:** o autor da receita gastou 315 créditos (35 por bloco de 5 s em 720p) num anúncio de 34 s, no Seedance 2.6 pelo Higgsfield, em 22/12/2026.

## O que vem no kit

Este kit serve para você fazer um anúncio com IA sem depender de um gerador só. Para isso, você recebe:

**Um programa (`anuncio.py`):**

| Peça | Para que serve | Comando |
|---|---|---|
| Conferência do plano | Acha fala que não cabe no tempo, cena sem som e bloco errado | `confere` |
| Pedidos prontos | Escreve o texto de cada imagem e clipe no formato do seu gerador, e a lista do que anexar | `pedidos` |
| Conta do anúncio | Diz quantos clipes e segundos gerar e quanto custa com o preço que você digitar | `custo` |
| Imagens pelo Codex | Faz personagem, lugar e cenas, sem refazer o que já está pronto | `quadros` |
| Câmera por código | Anima as imagens paradas, sem gerador | `camera` |
| Montagem | Acha o corte, iguala o volume, põe voz, som, música e cartela | `monta` |
| Troca de marca | Copia o anúncio e lista só o que refazer | `troca` |

**E o que vem junto:**

- **[Fichas dos geradores](motores.json)**: duração, corte, som, cuidados, fonte e data de cada um.
- **[O anúncio do pão](exemplo/)**: o exemplo completo, com plano, imagens, sons e o vídeo pronto.
- **[Plano em branco](modelos/plano.json)** e **[ficha de marca](modelos/marca.json)**: para preencher.
- **[Dois e-mails](modelos/emails.md)**: para oferecer uma amostra, sem promessa de venda.
- **[Playbook](PLAYBOOK.md)**: como construir o sistema da pasta vazia.
- **[18 testes](tests/)**: conferem se o programa funciona no seu computador.

---

## Instalação técnica

Python 3.9+ (só biblioteca padrão) e ffmpeg. O Codex CLI é opcional, para o comando `quadros`. Testado em Linux, com Python 3.12, em 29/12/2026.

```bash
git clone https://github.com/inematds/mkae-ad-video && cd mkae-ad-video
python3 -m unittest discover -s tests     # 18 testes, sem internet e sem chave
python3 anuncio.py motores
python3 anuncio.py confere exemplo
```

Refazer o exemplo sem gastar crédito de vídeo:

```bash
python3 anuncio.py camera exemplo
python3 anuncio.py monta exemplo --motor camera   # sai exemplo/anuncio-camera.mp4
```

| Variável | Para que serve |
|---|---|
| `INEMA_VIDEO_MOTOR` | O gerador padrão quando você não passa `--motor` |
| `ANUNCIO_CODEX_ARGS` | Opções do `codex exec` no comando `quadros` (modelo, permissões). Padrão: `-s workspace-write` |

**Outro gerador?** Copie uma ficha em `motores.json`, troque os campos e use o nome novo em `--motor`. O que cada campo quer dizer está no começo do arquivo.

## O processo, do início ao fim

Legenda: 🧠 você + IA · ⚙️ programa · 🎬 gerador de vídeo

1. ⚙️ `python3 anuncio.py novo meu-anuncio`: cria a pasta com o plano em branco.
2. 🧠 Preencher `meu-anuncio/plano.json`: personagem, lugar, blocos de duas cenas, falas e sons.
3. ⚙️ `python3 anuncio.py confere meu-anuncio`: aponta tudo o que falta de uma vez.
4. 🧠 Pôr o print do site e a foto do produto em `meu-anuncio/marca/`.
5. ⚙️ `python3 anuncio.py pedidos meu-anuncio --motor kling`: escreve os pedidos das imagens e dos clipes e a `pedidos/LISTA-kling.md`. Sem gerador, troque `kling` por `camera` aqui e no passo 11.
6. ⚙️ `python3 anuncio.py quadros meu-anuncio`: faz as imagens pelo Codex. Sem o Codex, cole os textos de `pedidos/1-imagens/` no seu gerador de imagem e salve em `quadros/`, com os nomes da lista.
7. 🧠 Olhar imagem por imagem. Para refazer uma, apague o arquivo e rode de novo.
8. Fazer os clipes, por um destes caminhos:
   - 🎬 **Com gerador:** `python3 anuncio.py custo meu-anuncio --motor kling --preco 1.5` mostra a conta, com o preço de um segundo visto na tela do serviço. Gere **um** clipe, olhe e gere os outros. Salve em `clipes/kling/`, com os nomes da lista.
   - ⚙️ **Sem gerador:** grave as vozes primeiro (passo 9) e rode `python3 anuncio.py camera meu-anuncio`. A cena espera a fala terminar.
9. 🧠 Se o clipe vier mudo, gravar as falas em `voz/` e pôr os sons em `som/`.
10. ⚙️ `python3 anuncio.py motores`, em caso de dúvida: mostra se o seu gerador entrega voz e som.
11. ⚙️ `python3 anuncio.py monta meu-anuncio --motor kling`: sai `meu-anuncio/anuncio-kling.mp4`.
12. 🧠 Assistir sem som, depois com som.
13. ⚙️ Outra marca: `cp modelos/marca.json marca.json`, preencher, e `python3 anuncio.py troca meu-anuncio outro-anuncio --marca marca.json --motor kling`.

## Origem

A receita dos blocos de duas cenas (travar personagem e lugar, consertar a imagem antes do vídeo, marcar o corte e o som no pedido, trocar a marca em três pontos) foi mostrada por Andy Lo, do canal AI Video Lab, em dezembro de 2026, com Seedance 2.6 e Higgsfield, em vídeo patrocinado. Este repositório não traz os textos, as imagens nem o personagem dele: o programa, os pedidos em português, as fichas dos geradores e o anúncio de exemplo são do INEMA.

Projeto de pesquisa e educação do [INEMA.CLUB](https://inema.club). Licença MIT.
