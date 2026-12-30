# anime-episode

**Haz tu propio episodio de anime con Claude.** Tú pones la idea; el skill guía a Claude por la historia, los personajes, las escenas, las voces, los subtítulos y la edición final.

![Fotogramas de "La llave del cielo"](docs/preview.jpg)

*Fotogramas de "La llave del cielo", un episodio original de 2:34 en el Santo Domingo colonial, hecho con este método.*

## El truco

Si animas una imagen por toma, la IA cambia la cara, la ropa y los objetos cada vez. Aquí se hace al revés: juntas personajes, objeto y lugar en **una sola lámina**, y de ella sale **la escena completa con todas sus tomas**.

![Lámina de diseño](docs/board.jpg)

## Qué necesitas

- [Claude Code](https://claude.com/claude-code).
- **ffmpeg** y [**uv**](https://docs.astral.sh/uv/getting-started/installation/), los dos gratis.
- Una cuenta de [Replicate](https://replicate.com) con crédito, para generar las imágenes y los videos. Si ya usas Kling en otra plataforma que Claude pueda manejar, también sirve.
- Tu propia música, con derecho a usarla.

## Instalarlo

```bash
git clone https://github.com/agent-nexo/anime-episode-skill ~/.claude/skills/anime-episode
export REPLICATE_API_TOKEN="tu_token"
```

El token se crea en [replicate.com/account/api-tokens](https://replicate.com/account/api-tokens). Ponlo en tu terminal, nunca en el chat.

## Usarlo

Abre Claude Code en una carpeta vacía y pídele:

> Haz una escena de anime de 15 segundos: una pescadora de Samaná encuentra una espada dentro de un pez. Voces en japonés, subtítulos en español.

Empieza con **una sola escena**. Cuando te guste cómo se ve, pide el episodio completo.

## Cuánto cuesta

El skill es gratis. Generar video no. Precios de Kling 4.5 en Replicate, vistos el 30 de diciembre de 2026:

| | Borrador (480p) | Final (1080p) |
|---|---|---|
| Por segundo | US$0.049 | US$0.197 |
| Escena de 15 s | US$0.74 | US$2.96 |
| 1 minuto | US$2.94 | US$11.82 |

Eso es por intento. Calcula dos intentos por escena, más las imágenes. Claude te da el precio y espera tu sí antes de gastar. [Mira el precio actual](https://replicate.com/kwaivgi/kling-v4.5-preview).

## Lo que debes saber

- Probado con un episodio de 2:34 en 480p. Todavía no en 1080p.
- No sale perfecto a la primera: hay que revisar y repetir algunas escenas.
- Claude puede comprobar las palabras que se dicen, pero no el acento ni la actuación. Eso escúchalo tú.
- Crea personajes originales. No copies personajes, series ni estudios.

## Qué trae

| Archivo | Para qué |
|---|---|
| `SKILL.md`, `references/` | el método paso a paso |
| `examples/scene-prompt.txt` | un prompt completo de 15 s, ya probado |
| `scripts/generate.py` | genera imágenes y video; muestra el pedido antes de gastar |
| `scripts/gate.py` | saca las tomas para revisar errores |
| `scripts/lines.py` | transcribe lo que dicen los personajes |
| `scripts/cut.py` | une las escenas con subtítulos y música |

Hecho por Carlos Adames ([@cj.adames](https://www.instagram.com/cj.adames/)). Código con licencia MIT.

---

**English:** a Claude skill to make original anime episodes with AI video. It builds one design board per setting, generates whole scenes as multi-shot takes so characters stay consistent, checks every take, and cuts the episode with subtitles and music. Clone it into `~/.claude/skills/anime-episode`, set `REPLICATE_API_TOKEN`, and ask Claude for a 15 second scene. The skill is free; video generation is not.
