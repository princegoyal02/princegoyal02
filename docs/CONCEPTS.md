# Design concepts

Five visual directions were explored before implementation. Each preview is a static
concept painting built from the same design system (palette, typography, NOVA), so
they can be compared on equal footing. Previews: `docs/concepts/concept-0N.svg` / `.png`.

| # | Concept | Preview |
|---|---------|---------|
| 01 | **The Midnight Observatory** – mountain research station, living sky, NOVA | ![](concepts/concept-01.png) |
| 02 | **The Quantum Workshop** – underground lab, accelerator ring, qubit cryostat | ![](concepts/concept-02.png) |
| 03 | **The Interstellar Engineer** – cockpit, planetary system, navigation HUD | ![](concepts/concept-03.png) |
| 04 | **The Digital Ecosystem** – floating island, projects as structures, contribution forest | ![](concepts/concept-04.png) |
| 05 | **The Time Traveller** – one desk across 1843 → 1984 → 2100 | ![](concepts/concept-05.png) |

(Phase 12's three concepts map onto these: A = 01, B = 02; C "Neural Universe" was folded
into 01 as the Knowledge-DNA graph card and the rotating neural motifs rather than kept as
a separate world, because the brief's main concept and NOVA already fix the setting.)

## Comparison

Scores 1–5 (5 = best). "GitHub compatibility" measures how much of the idea survives
the README sandbox (no JS, no WebGL, images only).

| Criterion | 01 Observatory | 02 Quantum Workshop | 03 Interstellar | 04 Ecosystem | 05 Time Traveller |
|---|:-:|:-:|:-:|:-:|:-:|
| Originality | 4 | 4 | 3 | 5 | 5 |
| Professional appearance | 5 | 4 | 3 | 3 | 3 |
| Scientific creativity | 5 | 5 | 4 | 3 | 3 |
| Recruiter readability | 5 | 4 | 4 | 3 | 3 |
| Personal branding (name, PG, NOVA) | 5 | 4 | 4 | 4 | 4 |
| Performance (file size, animation cost) | 4 | 4 | 4 | 3 | 4 |
| Maintainability (data-driven regeneration) | 5 | 3 | 3 | 4 | 2 |
| GitHub compatibility | 5 | 5 | 5 | 4 | 5 |
| Real-data integration (sky, Moon, planets, contributions) | 5 | 2 | 3 | 4 | 1 |
| **Total** | **43** | **35** | **33** | **33** | **30** |

### Why 01 wins

* It is the only concept where **real science is native to the scene**: the Sun's altitude
  chooses the lighting, the Moon shows its computed phase, the hologram shows the planets
  where they actually are. In 02–05 that data would be bolted on.
* The sections that follow (galaxy, constellation, telemetry) are naturally "instruments
  in the observatory", so the README reads as one world rather than a theme plus widgets.
* It stays calm. Concepts 04 and 05 are charming but noisy; recruiters scanning for ten
  seconds need the name, the work and the links first.
* 05 cannot be regenerated from data in any meaningful way, and 02's accelerator imagery
  overstates the actual field of work (networking, data science, web platforms).

### What was borrowed from the others

* 02 → the Lorenz attractor and Bloch-sphere-style hologram ring motifs on the monitors.
* 03 → the HUD typography (readout plate, corner marks) and the NOVA-piloted spacecraft
  in the contribution galaxy.
* 04 → "projects as structures" became the Experiment Archive cards; the "forest" idea
  became stars in the galaxy (one per day).
* 05 → the code typed on the centre monitor and the era-free "one desk" composition.
