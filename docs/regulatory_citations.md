# Regulatory citations (France)

| Reference | Why it applies | Schema field | Confidence | Open question |
|-----------|----------------|--------------|------------|---------------|
| [DTU 60.11 (2019) — Plomberie sanitaire pour bâtiments](https://www.cstb.fr/ebook/DTU/60.11/) | Shower wastewater evacuation, pipe slopes, connection rules | `drainage.*`, tasks `plumbing_drain` | 0.75 | Confirm existing Ø100 stack material and slope to main |
| [DTU 60.1 / NF DTU 60.1 — Ouvrages d'étanchéité des zones humides](https://www.cstb.fr/) | Wet room / shower waterproofing assemblies | `assumptions`, tasks `waterproofing` (implicit) | 0.70 | Which system (SPEC/CM) for wine bar utility floor? |
| [NF C 15-100 — Installations électriques basse tension](https://www.ute-fr.com/) | Electrical zones near showers, water heater circuit | tasks `electrical`, `water_heater` | 0.65 | Dedicated circuit vs existing board capacity? |
| [BOFiP / TVA rénovation 10%](https://bofip.impots.gouv.fr/) | Reduced VAT for eligible housing renovation — **may not apply** to commercial bar | `regulatory_context.tva_*` | 0.45 | Confirm établissement vs logement classification |

**Note:** TVA 10% is flagged `tva_uncertain=True` because customer brief is commercial premises, not residential rénovation énergétique.
