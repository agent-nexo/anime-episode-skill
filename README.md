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
- Una cuenta con crédito en **uno** de estos proveedores, para generar las imágenes y los videos: [treg](https://treg.to/?ref=adamescarlos-q8wrk)*, [Replicate](https://replicate.com) o [Kie](https://kie.ai).
- Tu propia música, con derecho a usarla.

<sub>* Enlace de referido: recibes US$5 al recargar US$10, y yo también recibo US$5. Sin referido: [treg.to](https://treg.to).</sub>

## Instalarlo

```bash
git clone https://github.com/agent-nexo/anime-episode-skill ~/.claude/skills/anime-episode
```

Luego pon la clave de tu proveedor en la terminal, nunca en el chat:

| Proveedor | Dónde se crea la clave | Qué escribir en la terminal |
|---|---|---|
| treg | [treg.to/app](https://treg.to/app) | `export ANIME_PROVIDER=treg TREG_TOKEN="tu_clave"` |
| Replicate | [replicate.com/account/api-tokens](https://replicate.com/account/api-tokens) | `export ANIME_PROVIDER=replicate REPLICATE_API_TOKEN="tu_clave"` |
| Kie | [kie.ai/api-key](https://kie.ai/api-key) | `export ANIME_PROVIDER=kie KIE_API_KEY="tu_clave"` |

Abre Claude Code desde esa misma terminal.

## Usarlo

Abre Claude Code en una carpeta vacía y pídele:

> Haz una escena de anime de 15 segundos: una pescadora de Samaná encuentra una espada dentro de un pez. Voces en japonés, subtítulos en español.

Empieza con **una sola escena**. Cuando te guste cómo se ve, pide el episodio completo.

## Cuánto cuesta

El skill es gratis. Generar video no. Precios en US$, vistos el 30 de diciembre de 2026.

**Video (Kling 4.5), por intento**

| Proveedor | Segundo 480p | Segundo 1080p | 15 s borrador | 15 s final | 1 min final |
|---|---|---|---|---|---|
| treg | $0.049 | $0.197 | $0.74 | $2.96 | $11.82 |
| Replicate | $0.049 | $0.197 | $0.74 | $2.96 | $11.82 |
| Kie | $0.059 | $0.221 | $0.89 | $3.32 | $13.26 |

**Imágenes (Nano Banana Pro), cada una**

| Proveedor | 2K | 4K |
|---|---|---|
| treg | $0.03 | $0.034 |
| Kie | $0.09 | $0.12 |
| Replicate | $0.15 | $0.30 |

**Una escena de 15 s completa** (1 lámina, 2 borradores y 1 final en 1080p)

| treg | Replicate | Kie |
|---|---|---|
| **$4.46** | $4.58 | $5.18 |

**¿Cuál elijo?**

- **treg:** el total más bajo.
- **Replicate:** si ya tienes cuenta. El video cuesta lo mismo que en treg.
- **Kie:** si quieres aprobar un borrador y convertir *esa misma toma* a 1080p. Cuesta un poco más.

Claude te da el precio y espera tu sí antes de gastar. Instrucciones y diferencias completas en [`references/providers.md`](references/providers.md).

## Lo que debes saber

- Probado con un episodio de 2:34 en 480p. Todavía no en 1080p.
- El episodio se hizo con Kling 4.5 por treg. El script para los tres proveedores está probado con un servidor simulado, todavía no con crédito real: empieza con un clip corto en 480p.
- No sale perfecto a la primera: hay que revisar y repetir algunas escenas.
- Claude puede comprobar las palabras que se dicen, pero no el acento ni la actuación. Eso escúchalo tú.
- Crea personajes originales. No copies personajes, series ni estudios.

## Qué trae

| Archivo | Para qué |
|---|---|
| `SKILL.md`, `references/` | el método paso a paso |
| `references/providers.md` | proveedores, precios e instrucciones |
| `examples/scene-prompt.txt` | un prompt completo de 15 s, ya probado |
| `scripts/generate.py` | genera imágenes y video en treg, Replicate o Kie; muestra el pedido antes de gastar |
| `scripts/gate.py` | saca las tomas para revisar errores |
| `scripts/lines.py` | transcribe lo que dicen los personajes |
| `scripts/cut.py` | une las escenas con subtítulos y música |

Hecho por Carlos Adames ([@cj.adames](https://www.instagram.com/cj.adames/)). Código con licencia MIT.

---

**English:** a Claude skill to make original anime episodes with AI video. It builds one design board per setting, generates whole scenes as multi-shot takes so characters stay consistent, checks every take, and cuts the episode with subtitles and music. Clone it into `~/.claude/skills/anime-episode`, set up one provider (treg, Replicate or Kie; prices and steps in [`references/providers.md`](references/providers.md)), and ask Claude for a 15 second scene. The skill is free; video generation is not. The treg sign-up link is a referral link.
