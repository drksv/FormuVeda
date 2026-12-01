import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import date

st.set_page_config(page_title="FormuLab India | In-silico", page_icon="🧪", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 1250px;}
.hero {padding:1.25rem 1.4rem;border-radius:16px;background:linear-gradient(120deg,#102a43,#176b67);color:white}
.hero p {color:#e2f1ef;margin-bottom:0}
.smallnote {font-size:0.85rem;color:#64748b}
</style>
""", unsafe_allow_html=True)

INGREDIENTS = pd.DataFrame([
    ["Aqua / Water","Solvent","Water phase","Water soluble","Humectant/solvent carrier","Cosmetic ingredient identity; quality specification needed","General"],
    ["Glycerin","Humectant","Water phase","Water soluble","Humectant","Hygroscopic polyol; assess tack and viscosity at chosen level","General"],
    ["Propanediol","Humectant / solvent","Water phase","Water soluble","Humectant/solvent","Check grade, supplier specification and compatibility","General"],
    ["Niacinamide","Active","Water phase","Water soluble","Skin-conditioning active","Check pH, grade, supplier data and full formula stability","Skincare"],
    ["Panthenol","Active / humectant","Water phase","Water soluble","Skin/hair conditioning","Check grade and supplier recommended conditions","Skincare / Haircare"],
    ["Sodium Hyaluronate","Polymer / humectant","Water phase","Water dispersible","Film-forming humectant","Hydration, molecular weight and dispersion method matter","Skincare"],
    ["Carbomer","Rheology modifier","Water phase","Dispersible","Thickener","Requires suitable neutralisation; electrolyte sensitivity varies by grade","Skincare"],
    ["Xanthan Gum","Rheology modifier","Water phase","Water dispersible","Thickener/stabiliser","Hydration and sensory properties depend on grade and process","General"],
    ["Caprylic/Capric Triglyceride","Emollient","Oil phase","Oil soluble","Emollient","Oil-phase material; oxidation and sensory profile depend on grade","Skincare"],
    ["Squalane","Emollient","Oil phase","Oil soluble","Emollient","Confirm source, purity and supplier specification","Skincare"],
    ["Cetearyl Alcohol","Structuring agent","Oil phase","Oil soluble","Viscosity / emulsion structuring","Not a stand-alone emulsifier in every system","Skincare"],
    ["Glyceryl Stearate Citrate","Emulsifier","Oil / interface","Oil dispersible","Emulsifier","System-dependent; verify supplier processing guidance","Skincare"],
    ["Polysorbate 20","Solubiliser","Interface","Water dispersible","Solubiliser","Selection depends on fragrance/oil load and clarity target","General"],
    ["Tocopherol","Antioxidant","Oil phase","Oil soluble","Oil-phase antioxidant","Does not replace a preservative system","General"],
    ["Phenoxyethanol","Preservative","Water / interface","Partly water soluble","Preservative component","Check Indian applicable standards, supplier limits and full-system efficacy","General"],
    ["Ethylhexylglycerin","Preservative booster","Water / interface","Partly oil soluble","Preservative booster","Not a stand-alone proof of preservation efficacy","General"],
    ["Citric Acid","pH adjuster","Water phase","Water soluble","pH adjustment","Use dilute solution and measure final pH experimentally","General"],
    ["Sodium Hydroxide","pH adjuster","Water phase","Water soluble","Neutraliser / pH adjustment","Caustic; requires appropriate handling and measured pH","General"],
    ["Fragrance / Parfum","Fragrance","Oil / interface","Variable","Perfuming","Obtain composition/allergen and IFRA documentation for intended category","General"],
    ["Limonene","Fragrance material","Oil phase","Oil soluble","Citrus/terpene note","Oxidation and allergen/labelling considerations; supplier documentation needed","Perfume"],
    ["Linalool","Fragrance material","Oil phase","Oil soluble","Floral/woody note","Oxidation and allergen/labelling considerations; supplier documentation needed","Perfume"],
    ["Linalyl Acetate","Fragrance material","Oil phase","Oil soluble","Floral/citrus note","Check identity, purity, IFRA category and supplier documentation","Perfume"],
    ["Benzyl Salicylate","Fragrance material","Oil phase","Oil soluble","Floral/fixative character","Check applicable restrictions and declaration requirements","Perfume"],
    ["Vanillin","Fragrance material","Oil phase","Limited/variable","Sweet/vanillic note","Solubility and crystallisation depend on solvent and concentration","Perfume"],
], columns=["Ingredient","Function","Suggested phase","Solubility (general)","Role","Scientific / formulation note","Typical use case"])

INDIA_SOURCES = [
    ("CDSCO – Cosmetics overview", "https://cdsco.gov.in/opencms/en/Cosmetics/cosmetics/"),
    ("Cosmetics Rules, 2020 (official PDF)", "https://cdsco.gov.in/opencms/resources/UploadCDSCOWeb/2022/cos_rules/Cosmetics%20Rules%202020.pdf"),
    ("CDSCO – Cosmetics FAQs", "https://cdsco.gov.in/opencms/export/sites/CDSCO_WEB/Pdf-documents/cosmetics/Frequently-Asked-Questions-FAQcosmeticia.pdf"),
    ("BIS – Indian Standards portal", "https://www.bis.gov.in/"),
    ("IFRA Standards Library", "https://ifrafragrance.org/safe-use/library"),
    ("PubChem", "https://pubchem.ncbi.nlm.nih.gov/"),
    ("PubMed", "https://pubmed.ncbi.nlm.nih.gov/"),
    ("CosIng (EU ingredient information; not Indian law)", "https://ec.europa.eu/growth/tools-databases/cosing/"),
]

def make_audit(df, product_type, batch_g, target_ph):
    findings = []
    if df.empty:
        return [("BLOCKER", "No ingredients entered.", "Add at least one ingredient to run the screen.")]
    names = [str(x).strip().lower() for x in df["Ingredient"].fillna("")]
    amounts = pd.to_numeric(df["Percent"], errors="coerce").fillna(0)
    total = float(amounts.sum())
    if abs(total - 100) > 0.01:
        findings.append(("BLOCKER", f"Formula totals {total:.2f}%, not 100%.", "Rebalance the formula to 100% before interpreting batch quantities."))
    if (amounts < 0).any():
        findings.append(("BLOCKER", "Negative percentages found.", "All ingredient percentages must be zero or positive."))
    if (amounts > 100).any():
        findings.append(("BLOCKER", "An ingredient exceeds 100%.", "Check the entered percentage."))
    water_present = any(n in ("aqua / water", "water", "aqua") for n in names)
    preservative_present = any(any(k in n for k in ["phenoxyethanol", "benzoate", "sorbate", "dehydroacetic", "benzyl alcohol", "preservative"]) for n in names)
    oil_present = any(any(k in n for k in ["triglyceride", "squalane", "oil", "butter", "tocopherol"]) for n in names)
    emulsifier_present = any(any(k in n for k in ["emulsifier", "glyceryl stearate", "polysorbate", "ceteareth", "emulsifying wax"]) for n in names)
    if water_present and not preservative_present:
        findings.append(("HIGH", "Water-containing formula: no obvious preservative name detected.", "This is a screening flag, not a preservation assessment. A qualified formulator must design a suitable preservation system and a competent lab must perform preservative efficacy testing (PET/challenge testing) before sale."))
    if water_present and oil_present and not emulsifier_present:
        findings.append(("HIGH", "Water and oil-like ingredients detected without an obvious emulsifier.", "Review emulsion architecture, emulsifier system, processing and stability. Some systems use other stabilisation approaches; this simple screen cannot decide."))
    if product_type == "Perfume":
        findings.append(("INFO", "Perfume materials detected / perfume workflow selected.", "Obtain supplier SDS, allergen declarations and current IFRA conformity documentation for the exact intended product category and use level. Do not infer IFRA compliance from this tool."))
    if target_ph is not None:
        if target_ph < 0 or target_ph > 14:
            findings.append(("BLOCKER", "Target pH is outside the 0–14 scale.", "Enter a valid target pH."))
        elif target_ph < 3 or target_ph > 10:
            findings.append(("HIGH", f"Target pH {target_ph:.1f} is at an extreme for many leave-on skin products.", "Confirm product type, ingredient compatibility, irritation risk and applicable standards with a qualified assessor."))
        else:
            findings.append(("INFO", f"Target pH entered: {target_ph:.1f}.", "The engine does not predict or measure final pH. pH must be measured on a lab batch using a calibrated meter."))
    if product_type in ["Leave-on skincare", "Haircare", "Rinse-off skincare"]:
        findings.append(("INFO", "Product category selected.", "Check every ingredient against current Indian applicable standards, the relevant BIS standards and product-specific restrictions. This MVP does not contain a complete legal positive/negative list."))
    findings.append(("INFO", "In-silico assessment only.", "No stability, microbial, safety, efficacy, packaging compatibility or shelf-life claim is established by this report."))
    return findings

st.markdown('<div class="hero"><h1>🧪 FormuLab India</h1><p>In-silico formulation design and scientific screening for Indian beauty innovators</p></div>', unsafe_allow_html=True)
st.caption("Prototype v0.1 • India-focused • Evidence-aware • No laboratory claims")

with st.sidebar:
    st.header("Workspace")
    page = st.radio("Go to", ["Formulation Studio", "Formula Auditor", "Ingredient Library", "Perfume Studio", "India Regulatory Desk", "About & Limitations"])
    st.divider()
    st.caption("Prototype notice")
    st.caption("Decision-support only. Not a safety assessor, regulatory approval, laboratory test or manufacturing instruction.")

if page == "Formulation Studio":
    st.subheader("Formulation Studio")
    st.write("Create a draft formula, calculate batch weights and run a transparent rule-based screen.")
    c1, c2, c3 = st.columns(3)
    product_type = c1.selectbox("Product type", ["Leave-on skincare", "Rinse-off skincare", "Haircare", "Body care", "Perfume"])
    batch_g = c2.number_input("Target batch size (g)", min_value=1.0, value=100.0, step=10.0)
    target_ph = c3.number_input("Target pH (optional)", min_value=0.0, max_value=14.0, value=5.5, step=0.1)
    st.caption("Enter percentages as supplied/raw-material percentages. For blends or solutions, document active content separately.")
    if "formula" not in st.session_state:
        st.session_state.formula = pd.DataFrame([
            {"Ingredient":"Aqua / Water","Percent":75.0,"Phase":"Water"},
            {"Ingredient":"Glycerin","Percent":4.0,"Phase":"Water"},
            {"Ingredient":"Caprylic/Capric Triglyceride","Percent":10.0,"Phase":"Oil"},
            {"Ingredient":"Glyceryl Stearate Citrate","Percent":5.0,"Phase":"Oil"},
            {"Ingredient":"Cetearyl Alcohol","Percent":3.0,"Phase":"Oil"},
            {"Ingredient":"Phenoxyethanol","Percent":1.0,"Phase":"Cool-down"},
            {"Ingredient":"Panthenol","Percent":1.0,"Phase":"Cool-down"},
            {"Ingredient":"Tocopherol","Percent":0.5,"Phase":"Oil"},
            {"Ingredient":"Citric Acid","Percent":0.5,"Phase":"As required"},
        ])
    edited = st.data_editor(st.session_state.formula, num_rows="dynamic", use_container_width=True,
        column_config={"Ingredient":st.column_config.TextColumn("Ingredient"),"Percent":st.column_config.NumberColumn("Percent",min_value=0,max_value=100,step=0.1,format="%.2f"),"Phase":st.column_config.SelectboxColumn("Phase",options=["Water","Oil","Interface","Cool-down","As required","Perfume concentrate","Solvent"])},
        key="formula_editor")
    st.session_state.formula = edited
    total = pd.to_numeric(edited["Percent"], errors="coerce").fillna(0).sum()
    m1,m2,m3 = st.columns(3)
    m1.metric("Formula total", f"{total:.2f}%")
    m2.metric("Target batch", f"{batch_g:.1f} g")
    m3.metric("Total mass represented", f"{batch_g*total/100:.2f} g")
    if abs(total-100) <= 0.01:
        st.success("Mass balance: 100%")
    else:
        st.warning(f"Mass balance is {total:.2f}%. Adjust to 100% before using the batch weights.")
    out = edited.copy()
    out["Batch mass (g)"] = (pd.to_numeric(out["Percent"],errors="coerce").fillna(0)*batch_g/100).round(4)
    st.dataframe(out, use_container_width=True, hide_index=True)
    findings = make_audit(edited, product_type, batch_g, target_ph)
    st.subheader("Preliminary screening")
    for level, title, action in findings:
        if level == "BLOCKER": st.error(f"**{title}** {action}")
        elif level == "HIGH": st.warning(f"**{title}** {action}")
        else: st.info(f"**{title}** {action}")
    csv = out.to_csv(index=False).encode("utf-8")
    st.download_button("Download formula CSV", csv, "formulab_india_formula.csv", "text/csv")
    report = ["FORMULAB INDIA — IN-SILICO FORMULATION SCREEN", f"Date: {date.today().isoformat()}", f"Product: {product_type}", f"Batch: {batch_g} g", f"Target pH entered: {target_ph}", f"Formula total: {total:.2f}%", "", "FORMULA", out.to_string(index=False), "", "SCREENING FINDINGS"]
    for level,title,action in findings: report.append(f"[{level}] {title} {action}")
    report += ["", "LIMITATION: This is an automated preliminary screen, not experimental validation, a safety assessment, regulatory approval, or manufacturing instruction."]
    st.download_button("Download text screening report", "\n".join(report), "formulab_india_screen.txt", "text/plain")

elif page == "Formula Auditor":
    st.subheader("Formula Auditor")
    st.write("Paste or upload a CSV with columns **Ingredient** and **Percent**. Optional Phase column is supported.")
    upload = st.file_uploader("Upload formula CSV", type=["csv"])
    if upload:
        try:
            df = pd.read_csv(upload)
            if not {"Ingredient","Percent"}.issubset(df.columns):
                st.error("CSV must contain Ingredient and Percent columns.")
            else:
                st.dataframe(df, use_container_width=True)
                ptype = st.selectbox("Product category", ["Leave-on skincare","Rinse-off skincare","Haircare","Body care","Perfume"])
                ph = st.number_input("Target pH, if relevant", min_value=0.0, max_value=14.0, value=5.5)
                if st.button("Run in-silico audit", type="primary"):
                    for level,title,action in make_audit(df,ptype,100,ph):
                        if level=="BLOCKER": st.error(f"**{title}** {action}")
                        elif level=="HIGH": st.warning(f"**{title}** {action}")
                        else: st.info(f"**{title}** {action}")
        except Exception as e:
            st.error(f"Could not read CSV: {e}")
    else:
        st.info("Upload a formula CSV to begin. Do not upload confidential customer formulas to a public demo deployment.")

elif page == "Ingredient Library":
    st.subheader("Starter Ingredient Intelligence Library")
    st.write("A small, editable starter catalogue. Entries are descriptive, not approved use limits or legal determinations.")
    search = st.text_input("Search ingredient, function or note")
    filtered = INGREDIENTS.copy()
    if search:
        filtered = filtered[filtered.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)]
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button("Download starter ingredient library", INGREDIENTS.to_csv(index=False).encode("utf-8"), "formulab_india_ingredient_library.csv", "text/csv")
    st.warning("Expand this database only with verified INCI/chemical identity, supplier documents, authoritative standards and properly licensed data. Do not treat this starter list as exhaustive.")

elif page == "Perfume Studio":
    st.subheader("Perfume Studio — accord planner")
    st.write("A simple in-silico composition worksheet. It does not predict the actual smell or certify IFRA compliance.")
    batch = st.number_input("Concentrate planning mass (g)", min_value=1.0, value=10.0)
    perfume_default = pd.DataFrame([
        {"Material":"Linalool","Note family":"Floral","Role":"Heart","Percent":20.0},
        {"Material":"Linalyl Acetate","Note family":"Floral / citrus","Role":"Heart","Percent":25.0},
        {"Material":"Limonene","Note family":"Citrus","Role":"Top","Percent":10.0},
        {"Material":"Benzyl Salicylate","Note family":"Floral / balsamic","Role":"Base / fixative character","Percent":20.0},
        {"Material":"Vanillin","Note family":"Gourmand","Role":"Base","Percent":5.0},
        {"Material":"Perfumer's alcohol / carrier","Note family":"Carrier","Role":"Diluent","Percent":20.0},
    ])
    if "perfume_formula" not in st.session_state: st.session_state.perfume_formula = perfume_default
    pf = st.data_editor(st.session_state.perfume_formula, num_rows="dynamic", use_container_width=True, key="perfume_editor",
        column_config={"Role":st.column_config.SelectboxColumn(options=["Top","Heart","Base","Base / fixative character","Carrier","Modifier"])})
    st.session_state.perfume_formula = pf
    total = pd.to_numeric(pf["Percent"],errors="coerce").fillna(0).sum()
    st.metric("Composition total",f"{total:.2f}%")
    pfout = pf.copy()
    pfout["Mass (g)"] = (pd.to_numeric(pfout["Percent"],errors="coerce").fillna(0)*batch/100).round(4)
    st.dataframe(pfout,use_container_width=True,hide_index=True)
    if abs(total-100)>0.01: st.warning("Composition must total 100% for mass calculations.")
    st.warning("Before any real-world use, verify each material identity, purity, SDS, allergen declaration, oxidation/stability information and current IFRA conformity for the exact product category. India-specific labelling and applicable legal requirements must also be reviewed.")
    st.download_button("Download perfume plan CSV",pfout.to_csv(index=False).encode("utf-8"),"formulab_india_perfume_plan.csv","text/csv")

elif page == "India Regulatory Desk":
    st.subheader("India Regulatory Desk")
    st.write("Official starting points for an India-focused cosmetics workflow.")
    st.warning("This is a research navigation aid, not legal advice or a complete regulatory rules engine. Confirm current amendments, applicable BIS standards and state licensing requirements with a qualified Indian regulatory professional.")
    for label,url in INDIA_SOURCES:
        st.markdown(f"- [{label}]({url})")
    st.markdown("""
**Important India-specific context**
- Cosmetics manufacture in India is regulated through State Licensing Authorities; import is regulated through CDSCO/Central Licensing Authority.
- The Cosmetics Rules, 2020 include requirements for standards, labelling, manufacture/import and new cosmetics.
- The applicable BIS standards and schedules must be checked for each product and ingredient.
- Do not assume an ingredient is permitted merely because it is listed in an overseas database.
- Claims must not be false or misleading.
- A software report does not replace the manufacturer's legal obligations or safety substantiation.
""")
    st.caption("Official source: CDSCO Cosmetics portal and Cosmetics Rules, 2020. Access date should be checked when conducting a live regulatory review.")

elif page == "About & Limitations":
    st.subheader("About this prototype")
    st.markdown("""
**What this MVP does**
- Formula mass balance and batch calculations.
- Editable ingredient starter library.
- Basic transparent heuristic flags.
- Simple perfume accord composition worksheet.
- CSV and text report exports.
- India regulatory source links.

**What it does not do**
- It does not calculate a validated compatibility score.
- It does not predict shelf life, viscosity, microbial safety or actual fragrance perception.
- It does not determine legal ingredient permissions or maximum concentrations.
- It does not replace a cosmetic safety assessor, qualified formulator, BIS standard, CDSCO advice or laboratory tests.
- It does not store customer accounts or persist private formulas across app restarts.

**Before commercial launch**
1. Have an Indian cosmetic chemist review the rule set and ingredient data.
2. Have an Indian regulatory specialist verify every regulatory rule and amendment.
3. Add versioned sources, provenance, confidence and effective dates to every rule.
4. Add authentication, encrypted persistent storage, backups and privacy terms.
5. Conduct retrospective validation against documented formulations.
6. Obtain professional liability / cyber-risk advice appropriate to the service.
""")
    st.markdown("**Suggested next technical upgrade:** replace the heuristic rules with a versioned rule engine backed by verified ingredient records, source citations, confidence levels and product-category-specific constraints.")

st.divider()
st.caption("FormuLab India • In-silico decision support • Prototype v0.1 • Not for direct manufacturing or consumer use")
