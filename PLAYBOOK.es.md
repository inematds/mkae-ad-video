# Playbook — Anuncio en Bloques, de la carpeta vacía al video listo

[README](README.es.md) · [Guia](https://inematds.github.io/mkae-ad-video/guia/es/)

## 1. Qué vas a construir

Un programa que guarda tu anuncio en un solo archivo y escribe los pedidos para el generador de video que tengas. Si cambias de generador, el archivo del anuncio no cambia. Al final sale un MP4 armado, con el volumen correcto y tu marca.

```
plano.json (el chiste)  ─┐
                         ├─► pedidos ─► imágenes fijas ─► clips ─► montaje ─► anuncio-<motor>.mp4
motores.json (generador) ┘                     │                      ▲
                                               └─► cámara por código ─┘   (sin generador)
```

## 2. Antes de empezar

- **Necesitas:** Python 3.9 o más nuevo, ffmpeg y Claude Code o Codex. Probado en Linux, con Python 3.12, el 29/12/2026.
- **Costo:** el camino sin generador de video no cobra nada; las imágenes gastan la cuota de tu plan de ChatGPT. Con generador, mira el precio en el sitio oficial.

## 3. El árbol final

```
mkae-ad-video/
├── anuncio.py            el programa: 9 comandos, solo biblioteca estándar
├── motores.json          una ficha por generador de video
├── modelos/              plan en blanco, ficha de marca y correos
├── exemplo/              el anuncio del pan
│   ├── plano.json        personaje, lugar, marca, bloques y escenas
│   ├── quadros/          las imágenes fijas
│   ├── voz/  som/        los diálogos y los sonidos
│   ├── marca/            captura del sitio y foto del producto
│   └── anuncio-camera.mp4
└── tests/test_anuncio.py 18 pruebas
```

## 4. Pasos

### Paso 1 — Conseguir el kit y comprobar que funciona · ⚙️

```bash
git clone https://github.com/inematds/mkae-ad-video && cd mkae-ad-video
python3 -m unittest discover -s tests
```

**Verificación:** la última línea dice `OK` y la anterior, `Ran 18 tests`. Sin ffmpeg, se saltan 5 pruebas: instálalo y vuelve a ejecutar.

### Paso 2 — Entender la separación · 🧠

La idea del sistema es una sola: **el plan nunca menciona un generador**. Todo lo que cambia de uno a otro cabe en la ficha:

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

- `corte_interno`: ¿el generador hace dos escenas en un solo clip? Si no, cada escena se convierte en un clip.
- `som`: la voz viene en el clip (`nativo`), solo la boca (`boca`) o nada (`nao`).
- `entrada`: la imagen es una referencia (`referencias`) o es el primer cuadro (`quadro`).
- `refs_max`: cuántas imágenes acepta. Dos escenas en un clip piden tres; con menos, el programa hace una escena por clip.

**Verificación:** `python3 anuncio.py motores` → lista de 7 opciones, cada una con la línea `testado`.

### Paso 3 — Escribir el plan · 🧠 + 🤖

```bash
python3 anuncio.py novo meu-anuncio
```

Pedido para Claude Code o Codex:

```
Completa meu-anuncio/plano.json. Usa exemplo/plano.json como molde de formato, no de historia.
Mi negocio: [lo que haces]. Lo que sale mal: [el problema]. Lo que lo resuelve: [tu oferta].
Reglas: 3 o 4 bloques de dos escenas; cada escena de 2 a 3,5 segundos y con una sola acción; un diálogo corto por escena, o ninguno;
un sonido ligado a la acción; un objeto que muestre la profesión; un lugar común, sin lujo. La marca aparece en una escena con el sitio y en otra con el producto.
Personaje inventado. Antes de guardar, muéstrame las escenas en una tabla y espera mi sí.
Después ejecuta: python3 anuncio.py confere meu-anuncio
Háblame en español latinoamericano; el programa escribe en portugués.
```

**Verificación:** `python3 anuncio.py confere meu-anuncio` → `Plano certo: …` (Plan correcto). Si falta algo, lo enumera todo de una vez.

### Paso 4 — Crear las imágenes · 🤖

Pon la captura del sitio y la foto del producto en `meu-anuncio/marca/`, con los nombres que están en el plan. Después:

```bash
python3 anuncio.py quadros meu-anuncio
```

Sin Codex, ejecuta `python3 anuncio.py pedidos meu-anuncio` y pega los textos de `pedidos/1-imagens/` en tu generador de imágenes. La lista dice qué adjuntar y con qué nombre guardar.

**Verificación:** `ls meu-anuncio/quadros` → `personagem`, `lugar` y una imagen por escena. Míralas una por una: rostro, ropa y texto escrito. Para rehacer una, borra el archivo y vuelve a ejecutar.

### Paso 5 — Los clips · 🧠 + 🎬

**Con generador:**

```bash
python3 anuncio.py custo meu-anuncio --motor veo --preco 0.40
python3 anuncio.py pedidos meu-anuncio --motor veo
```

El `0.40` es solo un ejemplo: escribe el precio por segundo que aparece en tu servicio. Abre `pedidos/LISTA-veo.md`, genera **un** clip, míralo y solo entonces genera los demás.

**Verificación:** los archivos de `meu-anuncio/clipes/veo/` tienen los nombres de la lista.

**Sin generador:** haz antes el paso 6, porque la escena espera a que termine el diálogo.

```bash
python3 anuncio.py camera meu-anuncio
```

**Verificación:** una línea por escena, con la duración y el movimiento.

### Paso 6 — Voz y sonido · 🧠

Un diálogo por archivo: `voz/cena-01.wav`. Un sonido por escena: `som/cena-01.wav`. La música es `som/musica.wav`. También acepta mp3, m4a, ogg y flac. Si tu generador ya entrega voz y sonido, sáltate este paso. En el ejemplo, `exemplo/sons.py` crea los sonidos por cálculo.

### Paso 7 — Montar · ⚙️

```bash
python3 anuncio.py monta meu-anuncio --motor camera
```

Lo que hace, en orden: busca el corte real cerca del punto pedido, corta cada escena, iguala el volumen de cada tramo, los une con la placa final, pone la música por debajo y ajusta el volumen final a −14 LUFS (la medida de volumen que se usa en video).

**Verificación:** `Anúncio pronto: … volume -14.0 LUFS` (Anuncio listo), con una diferencia de hasta 1,5. Lee las líneas que empiezan con `olhe:` (mira).

### Paso 8 — Cambiar la marca · 🧠 + ⚙️

```bash
cp modelos/marca.json marca-nova.json      # preencha
python3 anuncio.py troca meu-anuncio anuncio-cliente --marca marca-nova.json --motor veo
```

**Verificación:** la línea `Refazer só:` (Rehacer solo) menciona únicamente las escenas con la marca y la placa final.

## 5. Programación y monitoreo

No hay nada programado, a propósito: cada clip puede costar dinero y cada imagen necesita el ojo de una persona. El programa termina con código 0 cuando salió bien y 1 cuando se detuvo, con el motivo en pantalla.

## 6. Cuando algo falle

| Lo que aparece | Qué hacer |
|---|---|
| `palavras em … s não cabem na boca` (palabras en … s no caben en la boca) | Acorta el diálogo o aumenta los segundos de la escena |
| `não achei o corte; usei o ponto pedido` (no encontré el corte; usé el punto pedido) | El generador hizo una transición suave. Mira el tramo; si quedó mal, genera con una escena por clip |
| `a fala vai ser cortada` (el diálogo se va a cortar) | El diálogo es más largo que el clip. Graba más rápido o genera un clip más largo |
| `FALTA a imagem de referência marca/site.jpg` (FALTA la imagen de referencia marca/site.jpg) | Pon la captura del sitio con ese nombre en la carpeta `marca/` |
| El rostro cambia entre las escenas | Comprueba que la imagen del personaje se haya adjuntado en primer lugar |
| El generador rechaza el pedido | Lee los avisos de la ficha en `motores.json`; algunos solo aceptan inglés |

## 7. Próximos pasos

- **Otro generador:** copia una ficha en `motores.json` y complétala. Pedido para la IA: `Lee el comienzo de motores.json y la página oficial del generador [NOMBRE]. Agrega su ficha, con la fuente y la fecha. Lo que no encuentres en la página, pregúntamelo. Ejecuta las pruebas. Háblame en español latinoamericano; el programa escribe en portugués.`
- **Video vertical:** cambia `"formato"` a `"9:16"` antes de crear las imágenes.
- **Gesto sin generador:** agrega `"quadro_b"` a una escena, con la misma imagen un instante después.
