# Adversarial cases

## 1. Text says 2 showers, drawing shows 1

**Input:** French text "2 douches"; drawing pass-2 layout "single shower zone."

**System returns:** `shower_spec.shower_count=2` (text provenance), `ConflictRecord` on layout, must-have question on count/layout.

**Flags:** `extraction_metadata.conflicts`, blocking clarifying question.

**Contractor asked:** "Confirmer le nombre de cabines et cotes centre à centre sur plan coté."

## 2. Photos show no drainage

**Input:** 5 photos of stone utility room, no floor waste visible.

**System returns:** `drain_visible=false` observations; drawing hypothesis for Ø100 tie-in; must-have drainage path question.

**Flags:** High pricing-impact conflict; `ready_for_pricing=false` until resolved.

**Contractor asked:** "Localiser l'évacuation existante Ø100 et cheminement après ouverture mur."

## 3. Shower requested in public-facing zone

**Input:** Photo suggests front-bar area; text says "vestiaires" but images show customer-facing space.

**System returns:** Lower-confidence `site.area_description`, assumption on ERP/accessibility, nice-to-have compliance question.

**Flags:** `regulatory_context` note on ERP/accessibility; does not auto-approve layout.

**Contractor asked:** "Valider que l'emplacement respecte ERP/accessibilité et séparation public/personnel."
