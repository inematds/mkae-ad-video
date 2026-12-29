# Ads in Blocks

[![Ads in Blocks: the AI ad on the generator you already have](guia/assets/banner-en.jpg)](https://inematds.github.io/mkae-ad-video/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

You want a comedy ad for your business without subscribing to yet another service for it. **Ads in Blocks** is a free kit: you split the joke into blocks of two short scenes, and the kit writes the prompts for the video generator you already have. A generator is the service that turns text and images into video. Profiles for Seedance, Kling, Veo, MiniMax, Wan and Agnes come ready to use. If you have none of them, the kit animates the still images on your computer. At the end, it puts everything together, adjusts the volume and adds your brand.

## 📖 User guide

Full guide, with a finished example: **https://inematds.github.io/mkae-ad-video/guia/en/** · Build it from scratch: **[PLAYBOOK.en.md](PLAYBOOK.en.md)**

## Ask your AI to do it with you

```
Read the repository https://github.com/inematds/mkae-ad-video (the README, motores.json and exemplo/plano.json). Explain to me in plain language what it does and what it doesn't do. Don't install or change anything before I say yes.
Once I say yes, download the kit, run the tests and show me the result.
Then ask me, one thing at a time: what my business is, what goes wrong in its day-to-day, which video generator I have (or none) and the ad format.
Give me 3 joke ideas in blocks of two scenes. I pick one, and you fill in plano.json and run the check.
Make the images and show them to me one by one before moving on.
If I have a generator, tell me how many clips and seconds it takes, wait for me to check the price, then write the prompts. Start with just one clip.
Never generate video, spend credits, use a paid key or send email unless I ask.
Talk to me in English; the program writes in Portuguese.
```

## What changes with each generator

| Name in the kit | Generator | Clip | Scenes per clip | Voice and sound | The 8-scene example needs |
|---|---|---|---|---|---|
| `seedance` | Seedance 2.6 | 4 to 30 s | two | in the clip | 4 clips, 24 s |
| `kling` | Kling 3.0 Omni | 3 to 15 s | two | lip movement in the clip, voice separate | 4 clips, 24 s |
| `veo` | Veo 3.1 | 8 s | one | in the clip | 8 clips, 64 s |
| `minimax` | MiniMax H3 (Hailuo) | 5 to 15 s | one | in the clip | 8 clips, 40 s |
| `wan` | Wan 2.6 | 5, 10 or 15 s | one | in the clip | 8 clips, 40 s |
| `agnes` | Agnes | 3 to 20 s | one | separate | 8 clips, 26 s |
| `camera` | none: camera by code | any | one | separate | nothing to generate |

**Tested by us end to end, on December 29, 2026:** `kling` (114 credits, 4 clips without sound, plus the website scene by code), `minimax` through Magnific (4,400 credits, 8 clips with voice) and `camera` (nothing). The others follow the published limits, with source and date in [motores.json](motores.json). With any of them, make one clip, look at it and only then make the rest.

## How much it costs

The guide and the kit are free. What may cost money is the video generator you choose.

- **⚙️ Program, no charge:** checking the plan, writing the prompts, doing the math, animating by code and editing.
- **🧠 AI by subscription:** the images are made through Codex and use up your ChatGPT plan's quota. You can use another image generator.
- **🔌 Video generator:** you use it on the service's website, with your own account. Check the price on the official site. The kit doesn't call any generator on its own.
- **What we spent on the same ad:** 114 credits on Kling and 4,400 on Magnific, on December 29, 2026. Each service has its own currency: one credit isn't worth the same as another.
- **Reference:** the author of the recipe spent 315 credits (35 per 5 s block at 720p) on a 34 s ad, on Seedance 2.6 through Higgsfield, on December 22, 2026.

## What's in the kit

This kit lets you make an AI ad without depending on a single generator. For that, you get:

**A program (`anuncio.py`):**

| Part | What it's for | Command |
|---|---|---|
| Plan check | Finds lines that don't fit the time, scenes without sound and wrong blocks | `confere` |
| Ready-made prompts | Writes the text for each image and clip in your generator's format, plus the list of what to attach | `pedidos` |
| Ad math | Tells you how many clips and seconds to generate and how much it costs at the price you type in | `custo` |
| Images through Codex | Makes the character, location and scenes, without redoing what's already done | `quadros` |
| Camera by code | Animates the still images, without a generator | `camera` |
| Editing | Finds the cut, evens out the volume, adds voice, sound, music and end card | `monta` |
| Brand swap | Copies the ad and lists only what needs redoing | `troca` |

**And what comes with it:**

- **[Generator profiles](motores.json)**: duration, cut, sound, things to watch out for, source and date for each one.
- **[The bread ad](exemplo/)**: the complete example, with plan, images, sounds and the finished video.
- **[Blank plan](modelos/plano.json)** and **[brand sheet](modelos/marca.json)**: for you to fill in.
- **[Two emails](modelos/emails.en.md)**: to offer a sample, with no sales promise.
- **[Playbook](PLAYBOOK.en.md)**: how to build the system from an empty folder.
- **[18 tests](tests/)**: check that the program works on your computer.

---

## Technical installation

Python 3.9+ (standard library only) and ffmpeg. The Codex CLI is optional, for the `quadros` command. Tested on Linux, with Python 3.12, on December 29, 2026.

```bash
git clone https://github.com/inematds/mkae-ad-video && cd mkae-ad-video
python3 -m unittest discover -s tests     # 18 tests, no internet and no key
python3 anuncio.py motores
python3 anuncio.py confere exemplo
```

Redo the example without spending video credits:

```bash
python3 anuncio.py camera exemplo
python3 anuncio.py monta exemplo --motor camera   # outputs exemplo/anuncio-camera.mp4
```

| Variable | What it's for |
|---|---|
| `INEMA_VIDEO_MOTOR` | The default generator when you don't pass `--motor` |
| `ANUNCIO_CODEX_ARGS` | `codex exec` options for the `quadros` command (model, permissions). Default: `-s workspace-write` |

**Another generator?** Copy a profile in `motores.json`, change the fields and use the new name in `--motor`. What each field means is at the top of the file.

## The process, from start to finish

Legend: 🧠 you + AI · ⚙️ program · 🎬 video generator

1. ⚙️ `python3 anuncio.py novo meu-anuncio`: creates the folder with the blank plan.
2. 🧠 Fill in `meu-anuncio/plano.json`: character, location, blocks of two scenes, lines and sounds.
3. ⚙️ `python3 anuncio.py confere meu-anuncio`: points out everything that's missing at once.
4. 🧠 Put the screenshot of your website and the product photo in `meu-anuncio/marca/`.
5. ⚙️ `python3 anuncio.py pedidos meu-anuncio --motor kling`: writes the prompts for the images and clips and the `pedidos/LISTA-kling.md`. Without a generator, replace `kling` with `camera` here and in step 11.
6. ⚙️ `python3 anuncio.py quadros meu-anuncio`: makes the images through Codex. Without Codex, paste the texts from `pedidos/1-imagens/` into your image generator and save the results in `quadros/`, with the names on the list.
7. 🧠 Look at the images one by one. To redo one, delete the file and run it again.
8. Make the clips, in one of these ways:
   - 🎬 **With a generator:** `python3 anuncio.py custo meu-anuncio --motor kling --preco 1.5` shows the math, using the price per second you see on the service's screen. Generate **one** clip, look at it and then generate the rest. Save them in `clipes/kling/`, with the names on the list.
   - ⚙️ **Without a generator:** record the voices first (step 9) and run `python3 anuncio.py camera meu-anuncio`. The scene waits for the line to finish.
9. 🧠 If the clip comes out silent, record the lines into `voz/` and put the sounds in `som/`.
10. ⚙️ `python3 anuncio.py motores`, if in doubt: shows whether your generator delivers voice and sound.
11. ⚙️ `python3 anuncio.py monta meu-anuncio --motor kling`: outputs `meu-anuncio/anuncio-kling.mp4`.
12. 🧠 Watch it without sound, then with sound.
13. ⚙️ Another brand: `cp modelos/marca.json marca.json`, fill it in, and `python3 anuncio.py troca meu-anuncio outro-anuncio --marca marca.json --motor kling`.

## Origin

The recipe of two-scene blocks (locking the character and location, fixing the image before the video, marking the cut and the sound in the prompt, swapping the brand in three places) was shown by Andy Lo, from the AI Video Lab channel, in December 2026, with Seedance 2.6 and Higgsfield, in a sponsored video. This repository doesn't include Andy Lo's texts, images or character: the program, the prompts in Portuguese, the generator profiles and the example ad are by INEMA.

A research and education project by [INEMA.CLUB](https://inema.club). MIT License.
