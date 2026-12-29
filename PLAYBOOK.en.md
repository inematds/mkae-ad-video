# Playbook — Ads in Blocks, from an empty folder to a finished video

[README](README.en.md) · [Guia](https://inematds.github.io/mkae-ad-video/guia/en/)

## 1. What you'll build

A program that keeps your ad in a single file and writes the requests for whatever video generator you have. If you switch generators, the ad file doesn't change. At the end, you get an edited MP4 with the right volume and your brand.

```
plano.json (the joke)      ─┐
                            ├─► requests ─► still images ─► clips ─► editing ─► anuncio-<motor>.mp4
motores.json (generator)   ─┘                    │                      ▲
                                                 └─► camera by code ────┘   (no generator)
```

## 2. Before you start

- **You need:** Python 3.9 or newer, ffmpeg, and Claude Code or Codex. Tested on Linux, with Python 3.12, on December 29, 2026.
- **Cost:** the path without a video generator charges nothing; images use your ChatGPT plan's quota. With a generator, check the price on the official site.

## 3. The final tree

```
mkae-ad-video/
├── anuncio.py            the program: 9 commands, standard library only
├── motores.json          one profile per video generator
├── modelos/              blank plan, brand profile and emails
├── exemplo/              the bread ad
│   ├── plano.json        character, place, brand, blocks and scenes
│   ├── quadros/          the still images
│   ├── voz/  som/        the lines and the sounds
│   ├── marca/            website screenshot and product photo
│   └── anuncio-camera.mp4
└── tests/test_anuncio.py 18 tests
```

## 4. Steps

### Step 1 — Get the kit and prove it runs · ⚙️

```bash
git clone https://github.com/inematds/mkae-ad-video && cd mkae-ad-video
python3 -m unittest discover -s tests
```

**Check:** the last line says `OK` and the one before it, `Ran 18 tests`. Without ffmpeg, 5 tests are skipped: install it and run again.

### Step 2 — Understand the separation · 🧠

The system has just one idea: **the plan never names a generator**. Everything that changes from one to another fits in the profile:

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

- `corte_interno`: can the generator make two scenes in a single clip? If it can't, each scene becomes its own clip.
- `som`: the voice comes in the clip (`nativo`), only the mouth moves (`boca`), or nothing (`nao`).
- `entrada`: the image is a reference (`referencias`) or it's the first frame (`quadro`).
- `refs_max`: how many images it accepts. Two scenes in one clip need three; with fewer, the program makes one scene per clip.

**Check:** `python3 anuncio.py motores` → a list of 7 options, each with a `testado` (tested) line.

### Step 3 — Write the plan · 🧠 + 🤖

```bash
python3 anuncio.py novo meu-anuncio
```

Request for Claude Code or Codex:

```
Fill in meu-anuncio/plano.json. Use exemplo/plano.json as a template for the format, not for the story.
My business: [what you do]. What goes wrong: [the problem]. What fixes it: [your offer].
Rules: 3 or 4 blocks of two scenes; each scene 2 to 3.5 seconds long with a single action; one short line per scene, or none;
one sound tied to the action; one object that shows the profession; an ordinary place, no luxury. The brand appears in one scene with the website and in another with the product.
Made-up character. Before saving, show me the scenes in a table and wait for my yes.
Then run: python3 anuncio.py confere meu-anuncio
Talk to me in English; the program writes in Portuguese.
```

**Check:** `python3 anuncio.py confere meu-anuncio` → `Plano certo: …` (Plan OK). If anything is missing, it lists everything at once.

### Step 4 — Make the images · 🤖

Put the website screenshot and the product photo in `meu-anuncio/marca/`, with the names that are in the plan. Then:

```bash
python3 anuncio.py quadros meu-anuncio
```

Without Codex, run `python3 anuncio.py pedidos meu-anuncio` and paste the texts from `pedidos/1-imagens/` into your image generator. The list tells you what to attach and what name to save it as.

**Check:** `ls meu-anuncio/quadros` → `personagem`, `lugar` and one image per scene. Look at them one by one: face, clothes and written text. To redo one, delete the file and run again.

### Step 5 — The clips · 🧠 + 🎬

**With a generator:**

```bash
python3 anuncio.py custo meu-anuncio --motor veo --preco 0.40
python3 anuncio.py pedidos meu-anuncio --motor veo
```

The `0.40` is just an example: type the price per second shown in your service. Open `pedidos/LISTA-veo.md`, generate **one** clip, watch it, and only then generate the others.

**Check:** the files in `meu-anuncio/clipes/veo/` have the names from the list.

**Without a generator:** do step 6 first, because the scene waits for the line to finish.

```bash
python3 anuncio.py camera meu-anuncio
```

**Check:** one line per scene, with the duration and the movement.

### Step 6 — Voice and sound · 🧠

One line per file: `voz/cena-01.wav`. One sound per scene: `som/cena-01.wav`. The music is `som/musica.wav`. It also accepts mp3, m4a, ogg and flac. If your generator already delivers voice and sound, skip this step. In the example, `exemplo/sons.py` creates the sounds by computation.

### Step 7 — Edit · ⚙️

```bash
python3 anuncio.py monta meu-anuncio --motor camera
```

What it does, in order: looks for the real cut near the requested point, cuts each scene, evens out the volume of each segment, joins them with the end card, puts the music underneath and sets the final volume to −14 LUFS (the loudness measure used in video).

**Check:** `Anúncio pronto: … volume -14.0 LUFS` (Ad ready), with a difference of up to 1.5. Read the lines that start with `olhe:` (look).

### Step 8 — Swap the brand · 🧠 + ⚙️

```bash
cp modelos/marca.json marca-nova.json      # fill it in
python3 anuncio.py troca meu-anuncio anuncio-cliente --marca marca-nova.json --motor veo
```

**Check:** the `Refazer só:` (Redo only) line names only the scenes with the brand and the end card.

## 5. Scheduling and monitoring

Nothing is scheduled, on purpose: each clip can cost money and each image needs a person's eye. The program exits with code 0 when it worked and 1 when it stopped, with the reason on screen.

## 6. When something goes wrong

| What appears | What to do |
|---|---|
| `palavras em … s não cabem na boca` (words in … s don't fit in the mouth) | Shorten the line or add seconds to the scene |
| `não achei o corte; usei o ponto pedido` (I didn't find the cut; I used the requested point) | The generator made a soft transition. Watch that part; if it looks bad, generate with one scene per clip |
| `a fala vai ser cortada` (the line will be cut off) | The line is longer than the clip. Record it faster or generate a longer clip |
| `FALTA a imagem de referência marca/site.jpg` (MISSING the reference image) | Put the website screenshot with that name in the `marca/` folder |
| The face changes between scenes | Check that the character image was attached first |
| The generator refuses the request | Read the warnings in the profile in `motores.json`; some only accept English |

## 7. Next steps

- **Another generator:** copy a profile in `motores.json` and fill it in. Request for the AI: `Read the beginning of motores.json and the official page of the [NAME] generator. Add its profile, with the source and the date. Ask me about whatever you can't find on the page. Run the tests. Talk to me in English; the program writes in Portuguese.`
- **Vertical video:** change `"formato"` to `"9:16"` before making the images.
- **Gesture without a generator:** add `"quadro_b"` to a scene, with the same image a moment later.
