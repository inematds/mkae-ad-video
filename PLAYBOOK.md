# Playbook — Anúncio em Blocos, da pasta vazia ao vídeo pronto

[README](README.md) · [Guia](https://inematds.github.io/mkae-ad-video/guia/)

## 1. O que você vai construir

Um programa que guarda o seu anúncio num arquivo só e escreve os pedidos para o gerador de vídeo que você tiver. Trocou de gerador, o arquivo do anúncio não muda. No fim, sai um MP4 montado, com o volume certo e a sua marca.

```
plano.json (a piada)  ─┐
                       ├─► pedidos ─► imagens paradas ─► clipes ─► montagem ─► anuncio-<motor>.mp4
motores.json (gerador) ┘                    │                          ▲
                                            └─► câmera por código ─────┘   (sem gerador)
```

## 2. Antes de começar

- **Precisa:** Python 3.9 ou mais novo, ffmpeg e o Claude Code ou o Codex. Testado em Linux, com Python 3.12, em 29/12/2026.
- **Custo:** o caminho sem gerador de vídeo não cobra nada; as imagens gastam a cota do seu plano do ChatGPT. Com gerador, veja o preço no site oficial.

## 3. A árvore final

```
mkae-ad-video/
├── anuncio.py            o programa: 9 comandos, só biblioteca padrão
├── motores.json          uma ficha por gerador de vídeo
├── modelos/              plano em branco, ficha de marca e e-mails
├── exemplo/              o anúncio do pão
│   ├── plano.json        personagem, lugar, marca, blocos e cenas
│   ├── quadros/          as imagens paradas
│   ├── voz/  som/        as falas e os sons
│   ├── marca/            print do site e foto do produto
│   └── anuncio-camera.mp4
└── tests/test_anuncio.py 17 testes
```

## 4. Passos

### Passo 1 — Pegar o kit e provar que roda · ⚙️

```bash
git clone https://github.com/inematds/mkae-ad-video && cd mkae-ad-video
python3 -m unittest discover -s tests
```

**Conferência:** a última linha diz `OK` e a anterior, `Ran 17 tests`. Sem ffmpeg, 5 testes são pulados: instale e rode de novo.

### Passo 2 — Entender a separação · 🧠

A ideia do sistema é uma só: **o plano nunca cita gerador**. Tudo o que muda de um para outro cabe na ficha:

```json
"kling": {
  "nome": "Kling 3.0 Omni",
  "corte_interno": true,
  "som": "boca",
  "duracoes": {"min": 3, "max": 15},
  "entrada": "referencias",
  "refs_max": 3,
  "idioma": "pt"
}
```

- `corte_interno`: o gerador faz duas cenas num clipe só? Se não faz, cada cena vira um clipe.
- `som`: a voz vem no clipe (`nativo`), só a boca (`boca`) ou nada (`nao`).
- `entrada`: a imagem é referência (`referencias`) ou é o primeiro quadro (`quadro`).
- `refs_max`: quantas imagens ele aceita. Duas cenas num clipe pedem três; com menos, o programa faz uma cena por clipe.

**Conferência:** `python3 anuncio.py motores` → lista de 7 opções, cada uma com a linha `testado`.

### Passo 3 — Escrever o plano · 🧠 + 🤖

```bash
python3 anuncio.py novo meu-anuncio
```

Pedido para o Claude Code ou o Codex:

```
Preencha meu-anuncio/plano.json. Use exemplo/plano.json como molde de formato, não de história.
Meu negócio: [o que você faz]. O que dá errado: [o problema]. O que resolve: [a sua oferta].
Regras: 3 ou 4 blocos de duas cenas; cada cena com 2 a 3,5 segundos e uma ação só; uma fala curta por cena, ou nenhuma;
um som ligado à ação; um objeto que mostra a profissão; um lugar comum, sem luxo. A marca entra em uma cena com o site e em outra com o produto.
Personagem inventado. Antes de gravar, me mostre as cenas em uma tabela e espere o meu sim.
Depois rode: python3 anuncio.py confere meu-anuncio
```

**Conferência:** `python3 anuncio.py confere meu-anuncio` → `Plano certo: …`. Se faltar algo, ele lista tudo de uma vez.

### Passo 4 — Fazer as imagens · 🤖

Ponha o print do site e a foto do produto em `meu-anuncio/marca/`, com os nomes que estão no plano. Depois:

```bash
python3 anuncio.py quadros meu-anuncio
```

Sem o Codex, rode `python3 anuncio.py pedidos meu-anuncio` e cole os textos de `pedidos/1-imagens/` no seu gerador de imagem. A lista diz o que anexar e com que nome salvar.

**Conferência:** `ls meu-anuncio/quadros` → `personagem`, `lugar` e uma imagem por cena. Olhe uma por uma: rosto, roupa e texto escrito. Para refazer, apague o arquivo e rode de novo.

### Passo 5 — Os clipes · 🧠 + 🎬

**Com gerador:**

```bash
python3 anuncio.py custo meu-anuncio --motor veo --preco 0.40
python3 anuncio.py pedidos meu-anuncio --motor veo
```

O `0.40` é só exemplo: digite o preço de um segundo que aparece no seu serviço. Abra `pedidos/LISTA-veo.md`, gere **um** clipe, assista e só então gere os outros.

**Conferência:** os arquivos de `meu-anuncio/clipes/veo/` têm os nomes da lista.

**Sem gerador:** faça antes o passo 6, porque a cena espera a fala terminar.

```bash
python3 anuncio.py camera meu-anuncio
```

**Conferência:** uma linha por cena, com a duração e o movimento.

### Passo 6 — Voz e som · 🧠

Uma fala por arquivo: `voz/cena-01.wav`. Um som por cena: `som/cena-01.wav`. A música é `som/musica.wav`. Também aceita mp3, m4a, ogg e flac. Se o seu gerador já entrega voz e som, pule este passo. No exemplo, `exemplo/sons.py` cria os sons por cálculo.

### Passo 7 — Montar · ⚙️

```bash
python3 anuncio.py monta meu-anuncio --motor camera
```

O que ele faz, na ordem: procura o corte de verdade perto do ponto pedido, corta cada cena, iguala o volume de cada trecho, junta com a cartela, põe a música por baixo e acerta o volume final em −14 LUFS (a medida de volume usada em vídeo).

**Conferência:** `Anúncio pronto: … volume -14.0 LUFS`, com diferença de até 1,5. Leia as linhas que começam com `olhe:`.

### Passo 8 — Trocar a marca · 🧠 + ⚙️

```bash
cp modelos/marca.json marca-nova.json      # preencha
python3 anuncio.py troca meu-anuncio anuncio-cliente --marca marca-nova.json --motor veo
```

**Conferência:** a linha `Refazer só:` cita apenas as cenas com a marca e a cartela.

## 5. Agendamento e monitoramento

Não há nada agendado, de propósito: cada clipe pode custar dinheiro e cada imagem pede o olho de uma pessoa. O programa termina com código 0 quando deu certo e 1 quando parou, com o motivo na tela.

## 6. Quando der errado

| O que aparece | O que fazer |
|---|---|
| `palavras em … s não cabem na boca` | Corte a fala ou aumente os segundos da cena |
| `não achei o corte; usei o ponto pedido` | O gerador fez uma passagem suave. Assista ao trecho; se ficou ruim, gere com uma cena por clipe |
| `a fala vai ser cortada` | A fala é maior que o clipe. Grave mais rápido ou gere um clipe mais longo |
| `FALTA a imagem de referência marca/site.jpg` | Ponha o print do site com esse nome na pasta `marca/` |
| O rosto muda entre as cenas | Confira se a imagem do personagem foi anexada em primeiro lugar |
| O gerador recusa o pedido | Leia os avisos da ficha em `motores.json`; alguns só aceitam inglês |

## 7. Próximos passos

- **Outro gerador:** copie uma ficha em `motores.json` e preencha. Pedido para a IA: `Leia o começo de motores.json e a página oficial do gerador [NOME]. Acrescente a ficha dele, com a fonte e a data. O que você não achar na página, me pergunte. Rode os testes.`
- **Vídeo em pé:** mude `"formato"` para `"9:16"` antes de fazer as imagens.
- **Gesto sem gerador:** acrescente `"quadro_b"` a uma cena, com a mesma imagem um instante depois.
