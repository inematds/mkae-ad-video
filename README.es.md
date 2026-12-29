# Anuncio en Bloques

[![Anuncio en Bloques: el anuncio con IA en el generador que ya tienes](guia/assets/banner-es.jpg)](https://inematds.github.io/mkae-ad-video/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Quieres un anuncio de comedia para tu negocio sin suscribirte a otro servicio solo por eso. **Anuncio en Bloques** es un kit gratuito: divides el chiste en bloques de dos escenas cortas y el kit escribe los pedidos para el generador de video que ya tienes. Un generador es el servicio que convierte texto e imagen en video. Ya vienen listas las fichas de Seedance, Kling, Veo, MiniMax, Wan y Agnes. Si no tienes ninguno, el kit anima las imágenes fijas en tu computadora. Al final, une todo, ajusta el volumen y pone tu marca.

## 📖 Guía de uso

Guía completa, con el ejemplo listo: **https://inematds.github.io/mkae-ad-video/guia/es/** · Construir desde cero: **[PLAYBOOK.es.md](PLAYBOOK.es.md)**

## Pídele a tu IA que lo haga contigo

```
Lee el repositorio https://github.com/inematds/mkae-ad-video (el README, el motores.json y el exemplo/plano.json). Explícame en lenguaje sencillo qué hace y qué no hace. No instales ni cambies nada antes de que yo diga que sí.
Cuando te diga que sí, descarga el kit, corre las pruebas y muéstrame el resultado.
Después pregúntame, una cosa a la vez: cuál es mi negocio, qué sale mal en su día a día, qué generador de video tengo (o ninguno) y el formato del anuncio.
Dame 3 ideas de chiste en bloques de dos escenas. Yo elijo una, y tú llenas el plano.json y corres la revisión.
Haz las imágenes y muéstramelas una por una antes de seguir.
Si tengo generador, dime cuántos clips y segundos son, espera a que yo vea el precio y escribe los pedidos. Empieza por un solo clip.
Nunca generes video, gastes créditos, uses una clave de pago ni envíes correos sin que yo lo pida.
Háblame en español latinoamericano; el programa escribe en portugués.
```

## Qué cambia en cada generador

| Nombre en el kit | Generador | Clip | Escenas por clip | Voz y sonido | El ejemplo de 8 escenas pide |
|---|---|---|---|---|---|
| `seedance` | Seedance 2.6 | 4 a 30 s | dos | en el clip | 4 clips, 24 s |
| `kling` | Kling 3.0 Omni | 3 a 15 s | dos | boca en el clip, voz aparte | 4 clips, 24 s |
| `veo` | Veo 3.1 | 8 s | una | en el clip | 8 clips, 64 s |
| `minimax` | MiniMax H3 (Hailuo) | 5 a 15 s | una | en el clip | 8 clips, 40 s |
| `wan` | Wan 2.6 | 5, 10 o 15 s | una | en el clip | 8 clips, 40 s |
| `agnes` | Agnes | 3 a 20 s | una | aparte | 8 clips, 26 s |
| `camera` | ninguno: cámara por código | libre | una | aparte | nada que generar |

**Probados por nosotros de principio a fin, el 29/12/2026:** `kling` (114 créditos, 4 clips sin sonido, más la escena del sitio web por código), `minimax` por Magnific (4.400 créditos, 8 clips con voz) y `camera` (nada). Los demás siguen los límites publicados, con fuente y fecha en [motores.json](motores.json). En cualquiera, haz un clip, míralo y solo entonces haz los demás.

## Cuánto cuesta

La guía y el kit son gratuitos. Lo que puede costar es el generador de video que elijas.

- **⚙️ Programa, sin cobro:** revisar el plan, escribir los pedidos, hacer la cuenta, animar por código y montar.
- **🧠 IA por suscripción:** las imágenes salen por Codex y gastan la cuota de tu plan de ChatGPT. Puedes usar otro generador de imágenes.
- **🔌 Generador de video:** lo usas en el sitio del servicio, con tu cuenta. Revisa el precio en el sitio oficial. El kit no llama al generador por su cuenta.
- **Lo que gastamos nosotros en el mismo anuncio:** 114 créditos en Kling y 4.400 en Magnific, el 29/12/2026. Cada servicio tiene su moneda: un crédito no vale lo mismo que otro.
- **Referencia:** el autor de la receta gastó 315 créditos (35 por bloque de 5 s en 720p) en un anuncio de 34 s, en Seedance 2.6 por Higgsfield, el 22/12/2026.

## Qué incluye el kit

Este kit te sirve para hacer un anuncio con IA sin depender de un solo generador. Para eso, recibes:

**Un programa (`anuncio.py`):**

| Pieza | Para qué sirve | Comando |
|---|---|---|
| Revisión del plan | Encuentra diálogos que no caben en el tiempo, escenas sin sonido y bloques mal armados | `confere` |
| Pedidos listos | Escribe el texto de cada imagen y clip en el formato de tu generador, y la lista de lo que hay que adjuntar | `pedidos` |
| Cuenta del anuncio | Dice cuántos clips y segundos generar y cuánto cuesta con el precio que escribas | `custo` |
| Imágenes por Codex | Hace personaje, lugar y escenas, sin rehacer lo que ya está listo | `quadros` |
| Cámara por código | Anima las imágenes fijas, sin generador | `camera` |
| Montaje | Encuentra el corte, iguala el volumen, pone voz, sonido, música y cartela final | `monta` |
| Cambio de marca | Copia el anuncio y muestra solo lo que hay que rehacer | `troca` |

**Y lo que viene incluido:**

- **[Fichas de los generadores](motores.json)**: duración, corte, sonido, cuidados, fuente y fecha de cada uno.
- **[El anuncio del pan](exemplo/)**: el ejemplo completo, con plan, imágenes, sonidos y el video listo.
- **[Plan en blanco](modelos/plano.json)** y **[ficha de marca](modelos/marca.json)**: para llenar.
- **[Dos correos](modelos/emails.es.md)**: para ofrecer una muestra, sin promesa de venta.
- **[Playbook](PLAYBOOK.es.md)**: cómo construir el sistema a partir de una carpeta vacía.
- **[18 pruebas](tests/)**: revisan si el programa funciona en tu computadora.

---

## Instalación técnica

Python 3.9+ (solo biblioteca estándar) y ffmpeg. Codex CLI es opcional, para el comando `quadros`. Probado en Linux, con Python 3.12, el 29/12/2026.

```bash
git clone https://github.com/inematds/mkae-ad-video && cd mkae-ad-video
python3 -m unittest discover -s tests     # 18 pruebas, sin internet y sin clave
python3 anuncio.py motores
python3 anuncio.py confere exemplo
```

Rehacer el ejemplo sin gastar créditos de video:

```bash
python3 anuncio.py camera exemplo
python3 anuncio.py monta exemplo --motor camera   # sale exemplo/anuncio-camera.mp4
```

| Variable | Para qué sirve |
|---|---|
| `INEMA_VIDEO_MOTOR` | El generador predeterminado cuando no pasas `--motor` |
| `ANUNCIO_CODEX_ARGS` | Opciones de `codex exec` en el comando `quadros` (modelo, permisos). Predeterminado: `-s workspace-write` |

**¿Otro generador?** Copia una ficha en `motores.json`, cambia los campos y usa el nombre nuevo en `--motor`. Lo que significa cada campo está al principio del archivo.

## El proceso, de principio a fin

Leyenda: 🧠 tú + IA · ⚙️ programa · 🎬 generador de video

1. ⚙️ `python3 anuncio.py novo meu-anuncio`: crea la carpeta con el plan en blanco.
2. 🧠 Llena `meu-anuncio/plano.json`: personaje, lugar, bloques de dos escenas, diálogos y sonidos.
3. ⚙️ `python3 anuncio.py confere meu-anuncio`: señala de una vez todo lo que falta.
4. 🧠 Pon la captura de pantalla del sitio web y la foto del producto en `meu-anuncio/marca/`.
5. ⚙️ `python3 anuncio.py pedidos meu-anuncio --motor kling`: escribe los pedidos de las imágenes y de los clips, y la `pedidos/LISTA-kling.md`. Sin generador, cambia `kling` por `camera` aquí y en el paso 11.
6. ⚙️ `python3 anuncio.py quadros meu-anuncio`: hace las imágenes por Codex. Sin Codex, pega los textos de `pedidos/1-imagens/` en tu generador de imágenes y guárdalas en `quadros/`, con los nombres de la lista.
7. 🧠 Revisa imagen por imagen. Para rehacer una, borra el archivo y corre el comando de nuevo.
8. Haz los clips, por uno de estos caminos:
   - 🎬 **Con generador:** `python3 anuncio.py custo meu-anuncio --motor kling --preco 1.5` muestra la cuenta, con el precio de un segundo que viste en la pantalla del servicio. Genera **un** clip, míralo y genera los demás. Guárdalos en `clipes/kling/`, con los nombres de la lista.
   - ⚙️ **Sin generador:** graba primero las voces (paso 9) y corre `python3 anuncio.py camera meu-anuncio`. La escena espera a que termine el diálogo.
9. 🧠 Si el clip sale mudo, graba los diálogos en `voz/` y pon los sonidos en `som/`.
10. ⚙️ `python3 anuncio.py motores`, en caso de duda: muestra si tu generador entrega voz y sonido.
11. ⚙️ `python3 anuncio.py monta meu-anuncio --motor kling`: sale `meu-anuncio/anuncio-kling.mp4`.
12. 🧠 Mira el video sin sonido y después con sonido.
13. ⚙️ Otra marca: `cp modelos/marca.json marca.json`, llénalo, y `python3 anuncio.py troca meu-anuncio outro-anuncio --marca marca.json --motor kling`.

## Origen

La receta de los bloques de dos escenas (fijar personaje y lugar, corregir la imagen antes del video, marcar el corte y el sonido en el pedido, cambiar la marca en tres puntos) la mostró Andy Lo, del canal AI Video Lab, en diciembre de 2026, con Seedance 2.6 y Higgsfield, en un video patrocinado. Este repositorio no incluye sus textos, sus imágenes ni su personaje: el programa, los pedidos en portugués, las fichas de los generadores y el anuncio de ejemplo son de INEMA.

Proyecto de investigación y educación de [INEMA.CLUB](https://inema.club). Licencia MIT.
