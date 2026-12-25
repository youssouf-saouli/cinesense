# CineSense brand (flagship showcase)

**EN:** Every review, read for feeling: a film catalogue where the crowd's mood is measured, not guessed.
**FR:** Chaque critique lue avec émotion : un catalogue de films où l'humeur du public se mesure.

## Logo
A clapperboard: the heart is what people felt, the bar under it measures the mood. At 16-32 px the simplified drawing is used (three stripes, bigger heart, no bar).

| file | use |
|---|---|
| `logo-light.svg` / `.png` | full logo on light backgrounds |
| `logo-dark.svg` / `.png` | full logo on dark backgrounds |
| `logo-mono.svg`, `mark-mono.svg` | one colour (`currentColor`) |
| `mark.svg`, `mark-dark.svg` | symbol alone, light and dark backgrounds |
| `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png` | browser tab and home screen |
| `og.png` | social preview, 1200 x 630 |

Wordmarks are outlines, no font needed. Clear space: a quarter of the mark on every side. Minimum: logo 26 px high, icon 16 px. Full board: `brand-board.png`.

## Theme
Dark default + light

## Palette
### Light
| token | hex |
|---|---|
| --bg | `#F4EEE4` |
| --surf | `#FFFFFF` |
| --ink | `#1A1612` |
| --muted | `#5E554B` |
| --pri | `#B8323A` |
| --acc | `#8F6000` |
| --pos | `#2F7D4F` |
| --neg | `#B8323A` |

### Dark
| token | hex |
|---|---|
| --bg | `#0E0D0B` |
| --surf | `#1B1916` |
| --ink | `#F4EEE4` |
| --muted | `#A89F92` |
| --pri | `#F2B33D` |
| --acc | `#E5545C` |
| --pos | `#5CC98A` |
| --neg | `#E5545C` |

## Type (Google Fonts)
- Display: **Fraunces**  - Body/UI: **Instrument Sans**
- `<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Instrument+Sans:wght@400;600&display=swap" rel="stylesheet">`

## UI mood
Art-house cinema marquee at night: velvet black, tungsten amber, editorial serif headlines, poster-wall grid.

## Components
Poster cards 2:3 with grain overlay; sentiment shown as a thin amber-to-red meter under each poster; serif italics for pull-quotes; pill buttons with 1px amber outline.

## Do / Don't
- Do: Let posters dominate; use the sentiment meter as the signature element; stagger card reveals.
- Don't: No neon purple, no star-emoji ratings, no glassmorphism.
- All text pairs must meet WCAG AA (4.5:1 body, 3:1 large). Small sizes: favicon.svg (drawn for 16-32 px, follows the light/dark setting).
