# FormuLab India — in-silico formulation MVP

An India-focused prototype for cosmetic and perfume formulation planning. It is deliberately rule-based and transparent: no paid AI API, no laboratory integration, and no claim that a formula is safe, stable, effective or legally compliant.

## Included (v0.2 update)
- Select product type and target pH before building the base.
- Select desired benefits and compatible candidate actives from the starter rule set.
- Adjust suggested active percentages; water is reduced q.s. to maintain a 100% formula.
- View ingredient functions, phases, batch weights and screening warnings.
- Compatibility flags are preliminary rules only. They do not establish ingredient safety, stability, efficacy, preservation efficacy or regulatory compliance.

## Included
- Benefit-led ingredient recommender for anti-ageing, brightening, hydration, acne-prone/oil-control support, barrier repair and soothing, with reasons, formulation phase, solubility, provisional screening levels and ingredient-specific notes.
- Formulation Studio v0.2: base-first cream/gel/serum/lotion templates, benefit-led active selection, automatic water q.s. recalculation, batch weights, and rule-based pH/solubility/preservative/emulsion screening with CSV and text report export.
- Formula Auditor: upload a CSV with `Ingredient` and `Percent` columns.
- Ingredient Library: small starter catalogue with general notes.
- Perfume Studio: accord composition worksheet and mass calculations.
- India Regulatory Desk: official research links.
- Limitations page.

## Run locally
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Deploy free with Streamlit Community Cloud
1. Create a GitHub account if you do not have one.
2. Create a new **public** GitHub repository, e.g. `formulab-india`.
3. Upload `app.py`, `requirements.txt`, and `README.md` from this folder. (The app is self-contained.)
4. Visit https://share.streamlit.io and sign in with GitHub.
5. Choose **Create app**.
6. Select your repository, branch (`main`), and main file path (`app.py`).
7. Deploy. Streamlit provides a `*.streamlit.app` URL.

Official deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app

## Important deployment and privacy notes
- Community Cloud is suitable for a public prototype/demo, not automatically suitable for confidential commercial formula records.
- This prototype uses Streamlit session state only. It has no user authentication, database, durable storage, backups, billing, or tenant separation.
- Do not upload proprietary customer formulas or personal data to a public demo.
- For a paid product, add authentication, a managed database (e.g. PostgreSQL), encryption, access controls, backups, privacy policy and security review before accepting confidential data.
- Free hosting quotas and terms can change. Check the provider's current plan.

## Scientific and regulatory limitations
This MVP is an educational/research decision-support prototype. Its rule checks are intentionally conservative heuristics, not validated chemical compatibility, toxicology, stability, shelf-life or safety models. The starter ingredient list is not exhaustive and contains no legal maximum-use table. Benefit recommendations are educational starting points only; they do not establish efficacy, safety, compatibility or regulatory permission. Some materials are supplier blends and must be formulated from the exact supplier specification. Retinol and salicylic acid are specifically flagged for specialist and regulatory review.

For India, check current Cosmetics Rules, 2020 and amendments, applicable BIS standards and schedules, state licensing requirements, and CDSCO guidance. Verify every ingredient and claim for the specific product category with a qualified Indian regulatory professional. Perfume materials need supplier documentation and current IFRA review for the exact intended product category.

Official starting sources:
- CDSCO cosmetics portal: https://cdsco.gov.in/opencms/en/Cosmetics/cosmetics/
- Cosmetics Rules, 2020: https://cdsco.gov.in/opencms/resources/UploadCDSCOWeb/2022/cos_rules/Cosmetics%20Rules%202020.pdf
- CDSCO cosmetics FAQs: https://cdsco.gov.in/opencms/export/sites/CDSCO_WEB/Pdf-documents/cosmetics/Frequently-Asked-Questions-FAQcosmeticia.pdf
- BIS: https://www.bis.gov.in/
- IFRA Standards: https://ifrafragrance.org/safe-use/library
- PubChem: https://pubchem.ncbi.nlm.nih.gov/
- PubMed: https://pubmed.ncbi.nlm.nih.gov/

## Roadmap before commercial use
1. Review ingredient identities and notes with a cosmetic chemist.
2. Create a versioned, sourced regulatory dataset with effective dates.
3. Add structured evidence records and confidence grades.
4. Retrospectively test against known formulations and outcomes.
5. Have an Indian regulatory specialist review India-specific rules.
6. Only then add more advanced prediction models, trained on appropriately licensed experimental datasets.
