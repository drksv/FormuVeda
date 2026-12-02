# FormuVeda India v2.1 — Ingredient Intelligence Engine

An India-focused, rule-based cosmetic formulation decision-support prototype. The central workflow starts from a desired cosmetic benefit, recommends candidate ingredients, explains the rationale and flags preliminary pH/phase/solubility concerns. A separate Formulation Studio converts selected ingredients into a draft formula and batch sheet.

## What's new in v2.1
- **Live Formulation Studio appearance preview:** adding/removing actives or changing their percentages updates an illustrative product-container visual for cream, lotion, gel or serum.
- Shows a heuristic colour swatch, indicative texture and a caution when oil-phase additions are placed into water-based gel/serum templates.
- The preview is explicitly illustrative; it does not predict actual colour, clarity, viscosity, emulsion stability or finished-batch appearance.

## Retained v2.0 features
- **Ingredient Intelligence Engine is the first/default workspace.**
- Select product format, target pH, desired benefits and recommendation emphasis.
- View an explainable ingredient shortlist with benefit match, rationale, screening level, phase, solubility and cautions.
- Transparent heuristic ranking using encoded benefit mapping, provisional pH windows and broad phase/solubility rules.
- Download the shortlist as CSV.
- Retains the base-first Formulation Studio, formula auditor, ingredient library and India regulatory source desk. The upgraded **Fragrance Creation Lab** adds a guided fragrance-discovery quiz, five editable accord inspirations, a Top/Heart/Base/Modifier/Carrier pyramid visual, batch-mass calculations, a named fragrance concept card and CSV exports.
- Retains the **FormuVeda India** identity and the Ingredient Intelligence Engine as the default workspace.

## Run locally
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Fragrance Creation Lab limitations
The accord inspirations are creative planning examples built from a small starter material list. They are not validated perfume formulas, do not predict the actual smell, and do not establish safe use levels. A 100% arithmetic total is not evidence of safety, stability, IFRA conformity or Indian regulatory compliance. Verify raw-material identity, purity, SDS, allergens, current IFRA requirements for the intended product category, applicable Indian rules, and conduct suitable stability and safety assessments with qualified professionals.

## Important scientific limitations
This is a transparent rule-based educational/research prototype, not a validated formulation prediction system. Its ranking is a heuristic, not an efficacy score, safety score or experimentally established compatibility score. A candidate can appear as a better initial fit only because no caution is triggered by the limited rules currently encoded. Absence of a warning does not establish safety or compatibility.

The starter ingredient catalogue is not exhaustive and does not contain a complete India-specific legal maximum-use table. Suggested levels are preliminary screening values only. Verify the exact INCI identity, commercial grade, assay, carrier, active content, supplier-recommended use level, pH/temperature limits and compatibility data for every raw material.

The application does not establish:
- product safety or skin tolerance;
- clinical efficacy or substantiated cosmetic claims;
- actual solubility in the complete formula;
- preservative efficacy or microbial safety;
- physical/chemical stability, shelf life or packaging compatibility;
- legal permission or compliance in India or another market.

Water-containing prototypes require a professionally designed preservation system and appropriate microbiological testing, including preservative efficacy/challenge testing where applicable. Formulas must be assessed by qualified cosmetic chemists and tested in a competent laboratory before manufacture or sale. Retinoids and exfoliating acids require specialist product-category and jurisdiction-specific review.

## India regulatory starting sources
- CDSCO cosmetics portal: https://cdsco.gov.in/opencms/en/Cosmetics/cosmetics/
- Cosmetics Rules, 2020: https://cdsco.gov.in/opencms/resources/UploadCDSCOWeb/2022/cos_rules/Cosmetics%20Rules%202020.pdf
- CDSCO cosmetics FAQs: https://cdsco.gov.in/opencms/export/sites/CDSCO_WEB/Pdf-documents/cosmetics/Frequently-Asked-Questions-FAQcosmeticia.pdf
- BIS: https://www.bis.gov.in/
- IFRA Standards: https://ifrafragrance.org/safe-use/library
- PubChem: https://pubchem.ncbi.nlm.nih.gov/
- PubMed: https://pubmed.ncbi.nlm.nih.gov/

These are research starting points, not a complete legal rules engine. Verify current amendments, applicable BIS standards, product-category restrictions, labelling and licensing with an Indian regulatory professional.

## Data governance and next steps
Before expanding the ingredient database, add source/provenance, source date, exact grade, supplier document reference, confidence/status and jurisdiction/effective-date fields to each ingredient record. Do not invent missing values. Have a qualified cosmetic chemist review the rule set and an Indian regulatory specialist review India-specific requirements. Add automated tests for formula mass balance, ingredient-rule triggers and known incompatibility scenarios.

## Privacy and deployment
This prototype uses Streamlit session state only. It has no authentication, database, durable storage, backups or tenant separation. Do not deploy it publicly with confidential proprietary formulas. Add authentication, encrypted persistent storage, access controls, backups and privacy/security review before commercial use.
