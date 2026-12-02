import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import date

st.set_page_config(page_title="FormuVeda India v2.0 | Ingredient Intelligence Engine", page_icon="🧪", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 1250px;}
.hero {padding:1.25rem 1.4rem;border-radius:16px;background:linear-gradient(120deg,#102a43,#176b67);color:white}
.hero p {color:#e2f1ef;margin-bottom:0}
.smallnote {font-size:0.85rem;color:#64748b}
</style>
""", unsafe_allow_html=True)



def _hex_mix(base_hex, tint_hex, amount):
    """Blend two fixed hex colours for an illustrative appearance preview."""
    amount = max(0.0, min(0.65, float(amount)))
    base = tuple(int(base_hex[i:i+2], 16) for i in (1, 3, 5))
    tint = tuple(int(tint_hex[i:i+2], 16) for i in (1, 3, 5))
    mixed = tuple(round(a * (1 - amount) + b * amount) for a, b in zip(base, tint))
    return "#" + "".join(f"{v:02x}" for v in mixed)


def infer_product_appearance(product_type, formula_df):
    """Rule-of-thumb visual estimate; not a physical appearance/stability prediction."""
    defaults = {
        "Cream": ("#efe4d1", 0.96, "Rich, opaque cream"),
        "Lotion": ("#f2eadb", 0.86, "Fluid, opaque emulsion"),
        "Gel": ("#d9eef0", 0.48, "Translucent gel"),
        "Serum": ("#e5efeb", 0.34, "Light, translucent serum"),
    }
    base_colour, opacity, texture = defaults.get(product_type, defaults["Serum"])
    colour_rules = {
        "licorice extract (supplier-defined)": ("#b97832", 0.35),
        "retinol (raw material)": ("#d9a52c", 0.38),
        "tocopherol": ("#d9b33f", 0.20),
        "3-o-ethyl ascorbic acid": ("#e5d27b", 0.16),
        "oat extract (supplier-defined)": ("#c9ad83", 0.22),
        "bisabolol": ("#d9c36b", 0.12),
    }
    active_colour = base_colour
    colour_contributors = []
    oil_like = []
    for _, row in formula_df.iterrows():
        name = str(row.get("Ingredient", ""))
        pct = float(row.get("Percent", 0) or 0)
        key = name.lower()
        if key in colour_rules and pct > 0:
            tint, factor = colour_rules[key]
            active_colour = _hex_mix(active_colour, tint, min(0.45, pct * factor))
            colour_contributors.append(name)
        phase = str(row.get("Phase", "")).lower()
        if pct > 0 and ("oil" in phase or "oil soluble" in str(row.get("Function", "")).lower()):
            oil_like.append(name)
    cautions = []
    if product_type in ("Gel", "Serum") and oil_like:
        cautions.append("Oil-phase additions are present in a water-based format. The real batch may turn hazy or separate unless a suitable delivery system is designed and tested.")
    if not colour_contributors:
        colour_description = "Base-like colour; selected additions have no strong colour cue in this simple model"
    else:
        colour_description = "Subtle colour influence from: " + ", ".join(colour_contributors)
    return active_colour, opacity, texture, colour_description, cautions


def product_preview_svg(product_type, fill_colour, opacity):
    """Create a lightweight inline SVG mock-up that updates with the formula."""
    if product_type == "Cream":
        hardware = (
            f'<rect x="102" y="82" width="156" height="24" rx="7" fill="#d9dce0" stroke="#aeb5bd"/>'
            f'<rect x="110" y="103" width="140" height="103" rx="18" fill="#ffffff" fill-opacity=".72" stroke="#aeb5bd" stroke-width="2"/>'
            f'<rect x="116" y="139" width="128" height="61" rx="10" fill="{fill_colour}" fill-opacity="{opacity}"/>'
            f'<path d="M116 149 Q180 137 244 149" fill="none" stroke="#ffffff" stroke-opacity=".7" stroke-width="4"/>'
            f'<rect x="135" y="157" width="90" height="27" rx="4" fill="#ffffff" fill-opacity=".78"/>'
            f'<text x="180" y="169" text-anchor="middle" font-size="9" fill="#52616b">FORMUVEDA</text>'
            f'<text x="180" y="179" text-anchor="middle" font-size="8" fill="#52616b">CREAM</text>'
        )
    elif product_type == "Serum":
        hardware = (
            '<rect x="164" y="22" width="32" height="55" rx="7" fill="#303943"/>'
            '<rect x="170" y="8" width="20" height="19" rx="5" fill="#303943"/>'
            '<rect x="151" y="74" width="58" height="17" rx="5" fill="#d5d9dd" stroke="#aeb5bd"/>'
            '<path d="M133 91 Q133 83 145 83 H215 Q227 83 227 95 L238 196 Q239 211 223 211 H137 Q121 211 122 196 Z" fill="#ffffff" fill-opacity=".72" stroke="#aeb5bd" stroke-width="2"/>'
            f'<path d="M130 151 H230 L236 196 Q237 205 224 205 H136 Q123 205 124 196 Z" fill="{fill_colour}" fill-opacity="{opacity}"/>'
            '<rect x="142" y="151" width="76" height="31" rx="4" fill="#ffffff" fill-opacity=".82"/>'
            '<text x="180" y="164" text-anchor="middle" font-size="9" fill="#52616b">FORMUVEDA</text>'
            '<text x="180" y="175" text-anchor="middle" font-size="8" fill="#52616b">SERUM</text>'
        )
    else:
        hardware = (
            '<path d="M169 28 H191 V52 H169 Z" fill="#303943"/>'
            '<path d="M180 28 V16 H230 Q237 16 237 23 V28 H191" fill="none" stroke="#303943" stroke-width="8" stroke-linecap="round"/>'
            '<rect x="160" y="49" width="40" height="22" rx="5" fill="#d5d9dd" stroke="#aeb5bd"/>'
            '<path d="M145 69 Q145 62 155 62 H205 Q215 62 215 72 L228 202 Q229 214 216 214 H144 Q131 214 132 202 Z" fill="#ffffff" fill-opacity=".72" stroke="#aeb5bd" stroke-width="2"/>'
            f'<path d="M139 143 H221 L227 201 Q228 208 216 208 H144 Q132 208 133 201 Z" fill="{fill_colour}" fill-opacity="{opacity}"/>'
            '<rect x="145" y="151" width="70" height="31" rx="4" fill="#ffffff" fill-opacity=".82"/>'
            '<text x="180" y="164" text-anchor="middle" font-size="9" fill="#52616b">FORMUVEDA</text>'
            f'<text x="180" y="175" text-anchor="middle" font-size="8" fill="#52616b">{product_type.upper()}</text>'
        )
    return (
        '<svg viewBox="0 0 360 250" role="img" aria-label="Illustrative product preview" xmlns="http://www.w3.org/2000/svg">'
        '<ellipse cx="180" cy="222" rx="82" ry="9" fill="#64748b" opacity=".16"/>'
        + hardware +
        '<path d="M132 95 Q138 88 143 89" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round" opacity=".8"/>'
        '<text x="180" y="241" text-anchor="middle" font-size="10" fill="#64748b">ILLUSTRATIVE FORMULA PREVIEW</text></svg>'
    )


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


ACTIVE_RULES = {
    "Niacinamide": {"benefits":["Brightening","Barrier repair","Anti-ageing","Acne control"],"level":3.0,"range":"2–5%","phase":"Water / cool-down","function":"Skin-conditioning; supports more even-looking tone and barrier function","ph":(5.0,7.0),"solubility":"Water soluble","why":"A versatile option for uneven-looking tone, barrier support and oily/acne-prone skin appearance.","notes":"Dissolve in water or add in cool-down according to supplier instructions. Keep final pH within supplier-supported range; do not combine blindly with strongly acidic systems."},
    "Panthenol": {"benefits":["Hydration","Barrier repair","Soothing"],"level":1.0,"range":"0.5–2%","phase":"Water / cool-down","function":"Humectant and skin-conditioning active","ph":(4.0,7.0),"solubility":"Water soluble","why":"Useful for hydration, comfort and barrier-support positioning.","notes":"Confirm whether the supplied material is powder or a diluted solution; adjust the formula for its active content and carrier."},
    "Sodium Hyaluronate": {"benefits":["Hydration","Anti-ageing","Soothing"],"level":0.1,"range":"0.05–0.3%","phase":"Cool-down","function":"Film-forming humectant","ph":(4.0,7.0),"solubility":"Water dispersible","why":"Provides surface hydration and a temporary plumping/film-forming effect; molecular weight changes sensory and performance.","notes":"Pre-disperse and hydrate using the supplier's method. Different molecular weights and grades are not interchangeable."},
    "Glycerin": {"benefits":["Hydration","Barrier repair"],"level":2.0,"range":"Typically 2–5% total formula","phase":"Water","function":"Humectant","ph":(3.0,8.0),"solubility":"Water soluble","why":"A core water-binding humectant. The base already contains glycerin; this selection adds to the existing amount.","notes":"Watch total glycerin from all sources, tack and sensory feel. Check the final combined percentage."},
    "Propanediol": {"benefits":["Hydration"],"level":2.0,"range":"1–5%","phase":"Water","function":"Humectant / solvent","ph":(3.0,8.0),"solubility":"Water soluble","why":"Supports humectancy and can help dissolve some water-compatible materials; not itself a treatment for acne.","notes":"Check supplier grade, total solvent load and compatibility with the selected actives and preservative."},
    "Betaine": {"benefits":["Hydration","Soothing","Barrier repair"],"level":2.0,"range":"1–5%","phase":"Water","function":"Osmolyte / humectant","ph":(4.0,7.0),"solubility":"Water soluble","why":"A water-phase humectant option for hydration and skin comfort.","notes":"Confirm grade and supplier use guidance; assess tack and viscosity in the complete formula."},
    "Allantoin": {"benefits":["Soothing","Barrier repair"],"level":0.2,"range":"0.1–0.5%","phase":"Water / heated phase as supplier directs","function":"Skin protectant / soothing skin-conditioning ingredient","ph":(4.0,7.0),"solubility":"Limited water solubility","why":"Commonly used in soothing and skin-comfort products.","notes":"Solubility is limited and depends on temperature and grade. Avoid assuming it will dissolve at room temperature; check crystallisation risk and supplier process."},
    "Oat Extract (supplier-defined)": {"benefits":["Soothing","Barrier repair"],"level":1.0,"range":"Supplier-specific; illustrative 0.5–2%","phase":"Cool-down","function":"Soothing skin-conditioning extract","ph":(4.0,7.0),"solubility":"Depends on extract carrier","why":"Can support soothing product positioning; extract composition varies substantially by supplier.","notes":"Use the supplier's exact INCI, solvent carrier, recommended dose and microbiological specification. This is not interchangeable with colloidal oatmeal."},
    "Squalane": {"benefits":["Hydration","Barrier repair","Soothing"],"level":2.0,"range":"1–5%","phase":"Oil","function":"Emollient","ph":None,"solubility":"Oil soluble","why":"Adds emolliency and helps reduce the dry feel associated with moisture loss.","notes":"Requires a suitable emulsion system in water-based products. The cream/lotion base already contains squalane; selection adds to it."},
    "Ceramide Complex (supplier blend)": {"benefits":["Barrier repair","Hydration","Anti-ageing"],"level":2.0,"range":"Supplier-specific; illustrative 1–3%","phase":"Supplier-defined (often oil/interface or cool-down blend)","function":"Barrier-lipid blend","ph":(4.5,7.0),"solubility":"Depends on supplied complex","why":"A supplier-formulated ceramide blend can support barrier-focused moisturiser concepts.","notes":"Use the complete supplier blend as supplied; do not treat this as pure ceramide. Follow its phase, temperature, dosage and emulsifier instructions."},
    "Tocopherol": {"benefits":["Anti-ageing","Barrier repair"],"level":0.2,"range":"0.05–0.5%","phase":"Oil","function":"Oil-phase antioxidant","ph":None,"solubility":"Oil soluble","why":"Helps protect the oil phase against oxidation; it is not a stand-alone skin anti-ageing treatment or preservative.","notes":"Oil-phase antioxidant; does not replace a broad-spectrum preservative. Needs a suitable oil phase or delivery system."},
    "Retinol (raw material)": {"benefits":["Anti-ageing"],"level":0.1,"range":"Supplier- and jurisdiction-specific; prototype screening only","phase":"Oil / supplier-defined encapsulated system","function":"Retinoid active","ph":None,"solubility":"Oil soluble; sensitive to light, oxygen and heat","why":"A recognised retinoid option for appearance of fine lines and uneven texture, but technically demanding.","notes":"HIGH CAUTION: use only a documented cosmetic-grade material with exact active assay, stabilisation/encapsulation and supplier instructions. Check current Indian and target-market restrictions, warnings and labelling. Protect from light/oxygen; do not use this generic level as a manufacturing recommendation."},
    "Peptide Complex (supplier blend)": {"benefits":["Anti-ageing","Barrier repair"],"level":2.0,"range":"Supplier-specific; use supplier recommended level","phase":"Usually cool-down; supplier-defined","function":"Peptide skin-conditioning blend","ph":(4.0,7.0),"solubility":"Depends on supplied blend","why":"Can be selected for a firming/line-care concept; evidence and performance are peptide- and supplier-specific.","notes":"Use the complete supplier blend and its recommended dose, pH, temperature and compatibility data. Do not infer the dose of pure peptide from a commercial blend percentage."},
    "Alpha-Arbutin": {"benefits":["Brightening"],"level":1.0,"range":"Supplier- and jurisdiction-specific; illustrative 0.5–2%","phase":"Water / cool-down","function":"Tone-evening active","ph":(4.5,6.5),"solubility":"Water soluble","why":"A targeted option for uneven-looking pigmentation and tone-evening formulations.","notes":"Confirm identity, purity, supplier pH/temperature guidance and current market-specific restrictions before use. Avoid unsupported skin-lightening or medical claims."},
    "3-O-Ethyl Ascorbic Acid": {"benefits":["Brightening","Anti-ageing"],"level":1.0,"range":"Supplier-specific; illustrative 0.5–3%","phase":"Water / cool-down per supplier","function":"Vitamin C derivative / antioxidant skin-conditioning active","ph":(4.0,6.0),"solubility":"Water compatible; verify grade","why":"A vitamin C derivative option for antioxidant and brightening product concepts.","notes":"Vitamin C derivatives differ in solubility and stability. Follow exact supplier pH, solvent, temperature and packaging recommendations."},
    "Licorice Extract (supplier-defined)": {"benefits":["Brightening","Soothing"],"level":0.5,"range":"Supplier-specific; illustrative 0.2–1%","phase":"Cool-down","function":"Botanical skin-conditioning extract","ph":(4.0,7.0),"solubility":"Depends on extract carrier","why":"A botanical option often used in tone-evening and soothing concepts; composition varies by extract.","notes":"Require exact INCI, marker compound/standardisation, carrier, preservative and supplier use level. Do not assume all licorice extracts are equivalent."},
    "Zinc PCA": {"benefits":["Acne control"],"level":0.3,"range":"Supplier-specific; illustrative 0.1–1%","phase":"Water / cool-down","function":"Zinc salt skin-conditioning ingredient","ph":(4.5,7.0),"solubility":"Water soluble; electrolyte effects possible","why":"A supportive option for oily-skin and blemish-prone product concepts; not a substitute for a proven acne medicine.","notes":"Check salt/electrolyte effects on carbomer and other polymers, supplier pH range and local rules. Avoid claiming it treats acne without substantiation."},
    "Salicylic Acid": {"benefits":["Acne control"],"level":0.5,"range":"Regulatory and product-category specific; do not use default as legal limit","phase":"Solvent system / supplier-defined","function":"Beta-hydroxy acid exfoliant","ph":(3.0,4.5),"solubility":"Poorly water soluble; needs validated solvent/pH design","why":"A recognised exfoliating ingredient for some blemish-prone/rinse-off or leave-on concepts, but requires careful product-category review.","notes":"HIGH CAUTION: check current Indian BIS/Cosmetics Rules and target-market limits, product type, warnings and claims. Solubility and pH are critical; do not add directly to a water gel. Confirm the exact permitted use with a regulatory specialist."},
    "Bisabolol": {"benefits":["Soothing"],"level":0.2,"range":"0.1–0.5%","phase":"Oil / supplier-defined","function":"Soothing skin-conditioning ingredient","ph":None,"solubility":"Oil soluble","why":"An oil-soluble soothing ingredient for creams and emulsions.","notes":"Needs a compatible oil phase or solubilisation system; verify natural/synthetic grade, purity and supplier guidance."},
}

st.markdown('<div class="hero"><h1>🧪 FormuVeda India</h1><p>Ingredient intelligence, explainable recommendations and in-silico formulation design for Indian beauty innovators</p></div>', unsafe_allow_html=True)
st.caption("Version 2.1 • Ingredient Intelligence Engine • Live formulation appearance preview")

with st.sidebar:
    st.header("Workspace")
    page = st.radio("Go to", ["Ingredient Intelligence Engine", "Formulation Studio", "Formula Auditor", "Ingredient Library", "Fragrance Creation Lab", "India Regulatory Desk", "About & Limitations"])
    st.divider()
    st.caption("Scientific decision-support prototype")
    st.caption("Decision-support only. Not a safety assessor, regulatory approval, laboratory test or manufacturing instruction.")


if page == "Ingredient Intelligence Engine":
    st.subheader("Ingredient Intelligence Engine")
    st.write("Start with the cosmetic benefit and product format. The engine ranks candidate ingredients using transparent, preliminary rules and explains the reasons and cautions.")
    st.info("Recommendations are formulation starting points only. They are not proof of efficacy, safety, legal permission, stability or compatibility. Supplier documentation and laboratory testing remain essential.")

    left, right = st.columns(2)
    with left:
        engine_product = st.selectbox("Product format", ["Serum", "Gel", "Cream", "Lotion"], key="engine_product")
        engine_ph = st.number_input("Target pH", min_value=0.0, max_value=14.0, value=5.5, step=0.1, key="engine_ph")
    with right:
        engine_benefits = st.multiselect("Desired cosmetic benefits",
            ["Anti-ageing", "Brightening", "Hydration", "Acne control", "Barrier repair", "Soothing"],
            default=["Anti-ageing", "Hydration"], key="engine_benefits")
        engine_focus = st.selectbox("Recommendation emphasis",
            ["Balanced shortlist", "Prefer water-compatible ingredients", "Prefer simple formulations"], key="engine_focus")

    if not engine_benefits:
        st.warning("Select at least one benefit to generate an ingredient shortlist.")
    else:
        matched = [(n, r) for n, r in ACTIVE_RULES.items()
                   if any(b in r["benefits"] for b in engine_benefits)]

        def candidate_assessment(name, rule):
            score = 0
            reasons = []
            cautions = []
            matched_benefits = [b for b in engine_benefits if b in rule["benefits"]]
            score += 3 * len(matched_benefits)
            reasons.append("Matches: " + ", ".join(matched_benefits))
            ph_range = rule.get("ph")
            if ph_range:
                if ph_range[0] <= engine_ph <= ph_range[1]:
                    score += 2
                    reasons.append(f"Target pH {engine_ph:.1f} is within the provisional ingredient window ({ph_range[0]:.1f}–{ph_range[1]:.1f})")
                else:
                    score -= 3
                    cautions.append(f"Target pH {engine_ph:.1f} is outside the provisional window ({ph_range[0]:.1f}–{ph_range[1]:.1f})")
            else:
                cautions.append("No generic pH window is encoded; check exact supplier documentation")
            sol = rule.get("solubility", "").lower()
            phase = rule.get("phase", "").lower()
            if engine_product in ("Gel", "Serum") and ("oil soluble" in sol or phase == "oil"):
                score -= 4
                cautions.append("Oil-phase ingredient in a primarily water-based format; a validated delivery/solubilisation system is needed")
            elif engine_product in ("Cream", "Lotion") and ("oil" in phase or "oil soluble" in sol):
                score += 1
                reasons.append("Oil-phase placement is plausible for an emulsion format, subject to the actual base system")
            if "supplier-defined" in name.lower() or "supplier blend" in name.lower():
                score -= 1
                cautions.append("Exact commercial blend, carrier, active content and supplier process data are required")
            if name == "Retinol (raw material)":
                score -= 2
                cautions.append("Specialist stabilised retinoid system and market-specific regulatory review required")
            if name == "Salicylic Acid":
                score -= 2
                cautions.append("Solvent, pH, product-category and regulatory design require specialist review")
            if engine_focus == "Prefer water-compatible ingredients":
                if "water soluble" in sol or "water dispersible" in sol:
                    score += 2
                elif "oil soluble" in sol:
                    score -= 2
            if engine_focus == "Prefer simple formulations" and cautions:
                score -= 1
            if cautions:
                status = "Review required"
            else:
                status = "Better initial fit"
            return score, status, "; ".join(reasons), cautions

        assessed = []
        for name, rule in matched:
            score, status, reason, cautions = candidate_assessment(name, rule)
            assessed.append((score, name, rule, status, reason, cautions))
        assessed.sort(key=lambda x: (-x[0], x[1]))

        st.markdown("### Recommended ingredient shortlist")
        st.caption("Ranking is a transparent heuristic based on benefit match, encoded pH window and broad phase/solubility flags. It is not an AI prediction or validated compatibility score.")
        best = [x for x in assessed if x[3] == "Better initial fit"]
        review = [x for x in assessed if x[3] != "Better initial fit"]
        c1, c2, c3 = st.columns(3)
        c1.metric("Candidates found", len(assessed))
        c2.metric("Better initial fits", len(best))
        c3.metric("Need review", len(review))

        for score, name, rule, status, reason, cautions in assessed:
            with st.container(border=True):
                h1, h2 = st.columns([4, 1])
                h1.markdown(f"**{name}**")
                h2.metric("Rule score", score)
                st.write(rule["why"])
                st.caption(f"Benefit match: {reason}")
                st.write(f"**Screening level:** {rule['range']}  ·  **Phase:** {rule['phase']}  ·  **Solubility:** {rule['solubility']}")
                if cautions:
                    for caution in cautions:
                        st.warning(caution)
                else:
                    st.success("No caution was triggered by the limited rules currently encoded. This does not establish safety or compatibility.")
                with st.expander("Ingredient-specific formulation notes"):
                    st.write(rule["notes"])
                    st.caption(f"Function: {rule['function']}")
        st.markdown("### What the engine has not verified")
        st.write("Exact INCI identity, supplier grade, assay, carrier composition, regulatory maximums, full-formula interactions, preservative efficacy, stability, skin safety and clinical performance must be checked separately.")
        st.download_button("Download ingredient shortlist CSV",
            pd.DataFrame([{"Ingredient":n, "Benefits":", ".join(r["benefits"]), "Why recommended":r["why"],
                           "Screening level":r["range"], "Phase":r["phase"], "Solubility":r["solubility"],
                           "Rule status":status, "Rule reasons":reason, "Cautions":"; ".join(cautions)}
                          for score,n,r,status,reason,cautions in assessed]).to_csv(index=False).encode("utf-8"),
            "formuveda_india_ingredient_shortlist.csv", "text/csv")

elif page == "Formulation Studio":
    st.subheader("Formulation Studio")
    st.write("Build a starting base first, then add benefit-led actives. Water is recalculated q.s. to 100%.")
    PRODUCT_BASES = {
        "Cream": {
            "ph": 5.5, "range": (4.5, 6.5),
            "ingredients": [
                ("Aqua / Water", 74.0, "Water", "Solvent / continuous phase"),
                ("Glycerin", 4.0, "Water", "Humectant"),
                ("Xanthan Gum", 0.2, "Water", "Rheology modifier"),
                ("Caprylic/Capric Triglyceride", 8.0, "Oil", "Emollient"),
                ("Squalane", 3.0, "Oil", "Emollient"),
                ("Glyceryl Stearate Citrate", 4.0, "Oil / interface", "Primary emulsifier"),
                ("Cetearyl Alcohol", 3.0, "Oil", "Co-structurant"),
                ("Phenoxyethanol", 0.8, "Cool-down", "Preservative component"),
                ("Ethylhexylglycerin", 0.3, "Cool-down", "Preservative booster"),
                ("Tocopherol", 0.2, "Oil", "Antioxidant"),
                ("Citric Acid", 0.5, "As required", "pH adjuster allowance; actual q.s. by measurement"),
            ],
        },
        "Lotion": {
            "ph": 5.5, "range": (4.5, 6.5),
            "ingredients": [
                ("Aqua / Water", 81.0, "Water", "Solvent / continuous phase"),
                ("Glycerin", 4.0, "Water", "Humectant"),
                ("Xanthan Gum", 0.15, "Water", "Rheology modifier"),
                ("Caprylic/Capric Triglyceride", 5.0, "Oil", "Emollient"),
                ("Squalane", 2.0, "Oil", "Emollient"),
                ("Glyceryl Stearate Citrate", 3.0, "Oil / interface", "Emulsifier"),
                ("Cetearyl Alcohol", 2.0, "Oil", "Co-structurant"),
                ("Phenoxyethanol", 0.8, "Cool-down", "Preservative component"),
                ("Ethylhexylglycerin", 0.3, "Cool-down", "Preservative booster"),
                ("Tocopherol", 0.2, "Oil", "Antioxidant"),
                ("Citric Acid", 0.55, "As required", "pH adjuster allowance"),
            ],
        },
        "Gel": {
            "ph": 5.5, "range": (4.5, 6.5),
            "ingredients": [
                ("Aqua / Water", 89.0, "Water", "Solvent / continuous phase"),
                ("Glycerin", 4.0, "Water", "Humectant"),
                ("Propanediol", 3.0, "Water", "Humectant / solvent"),
                ("Carbomer", 0.5, "Water", "Gelling polymer; requires suitable neutralisation"),
                ("Phenoxyethanol", 0.8, "Cool-down", "Preservative component"),
                ("Ethylhexylglycerin", 0.3, "Cool-down", "Preservative booster"),
                ("Sodium Hydroxide", 0.4, "As required", "Neutralisation allowance; adjust only by measured pH"),
                ("Citric Acid", 0.0, "As required", "Optional pH adjustment; not a fixed dose"),
            ],
        },
        "Serum": {
            "ph": 5.5, "range": (4.5, 6.5),
            "ingredients": [
                ("Aqua / Water", 88.0, "Water", "Solvent / continuous phase"),
                ("Glycerin", 3.0, "Water", "Humectant"),
                ("Propanediol", 4.0, "Water", "Humectant / solvent"),
                ("Sodium Hyaluronate", 0.15, "Cool-down", "Film-forming humectant"),
                ("Xanthan Gum", 0.15, "Water", "Rheology modifier"),
                ("Phenoxyethanol", 0.8, "Cool-down", "Preservative component"),
                ("Ethylhexylglycerin", 0.3, "Cool-down", "Preservative booster"),
                ("Citric Acid", 0.6, "As required", "pH adjuster allowance"),
            ],
        },
    }
    # Benefit-led ingredient recommendation catalogue. Ranges are illustrative
    # screening ranges for common cosmetic raw materials, not legal limits or
    # universal supplier directions. Verify each exact grade and blend.


    c1, c2 = st.columns(2)
    product_type = c1.selectbox("1. Product type", list(PRODUCT_BASES.keys()), key="builder_product")
    batch_g = c2.number_input("Batch size (g)", min_value=1.0, value=100.0, step=10.0, key="builder_batch")
    base = PRODUCT_BASES[product_type]
    target_ph = st.number_input("2. Target pH", min_value=0.0, max_value=14.0, value=float(base["ph"]), step=0.1, key="builder_ph")
    st.caption(f"Suggested starting pH window for this template: {base['range'][0]:.1f}–{base['range'][1]:.1f}. This is a formulation-screening range, not a universal product specification.")
    benefits = st.multiselect("3. Desired benefits", ["Anti-ageing","Brightening","Hydration","Acne control","Barrier repair","Soothing"], default=["Hydration"])
    candidate_actives = [name for name, rule in ACTIVE_RULES.items() if any(b in rule["benefits"] for b in benefits)]
    st.markdown("#### Ingredient recommendations for your selected benefits")
    st.caption("Recommendations are ranked by benefit match and limited pH/phase heuristics. Always verify exact raw-material supplier data.")
    if not benefits:
        st.info("Choose one or more benefits to see ingredient recommendations.")
    else:
        rec_rows = []
        for name in candidate_actives:
            rule = ACTIVE_RULES[name]
            matched = ", ".join(b for b in benefits if b in rule["benefits"])
            rec_rows.append({"Ingredient to consider":name,"Benefit match":matched,"Why it is suggested":rule["why"],"Typical screening level":rule["range"],"Formula phase":rule["phase"],"Solubility":rule["solubility"]})
        st.dataframe(pd.DataFrame(rec_rows), use_container_width=True, hide_index=True)
        with st.expander("Read ingredient-specific formulation notes"):
            for name in candidate_actives:
                rule = ACTIVE_RULES[name]
                st.markdown(f"**{name}** — {rule['why']}  ")
                st.caption(rule["notes"])
    chosen_actives = st.multiselect("4. Add the ingredients you want to the formula", candidate_actives, default=[])
    st.caption("The recommendations explain what to consider and why. Suggested levels are preliminary screening values only—not universal safe levels, legal limits or experimentally validated doses. Follow the exact raw-material supplier specification and applicable Indian requirements.")
    levels = {}
    if chosen_actives:
        cols = st.columns(min(3, len(chosen_actives)))
        for i, name in enumerate(chosen_actives):
            with cols[i % len(cols)]:
                levels[name] = st.number_input(f"{name} (%)", min_value=0.0, max_value=20.0, value=float(ACTIVE_RULES[name]["level"]), step=0.1, key=f"active_{name}")
    rows = [{"Ingredient":n,"Percent":v,"Phase":ph,"Function":fn} for n,v,ph,fn in base["ingredients"]]
    for name in chosen_actives:
        rule = ACTIVE_RULES[name]
        existing = next((r for r in rows if r["Ingredient"].lower() == name.lower()), None)
        if existing:
            existing["Percent"] += levels[name]
        else:
            rows.append({"Ingredient":name,"Percent":levels[name],"Phase":rule["phase"],"Function":rule["function"]})
    formula = pd.DataFrame(rows)
    # Active additions displace water q.s.; preserve all other base components.
    nonwater = formula[formula["Ingredient"].str.lower() != "aqua / water"]["Percent"].sum()
    water_qs = max(0.0, 100.0 - float(nonwater))
    formula.loc[formula["Ingredient"].str.lower() == "aqua / water", "Percent"] = water_qs
    total = float(pd.to_numeric(formula["Percent"], errors="coerce").fillna(0).sum())
    st.subheader("5–6. Revised formula")
    st.metric("Formula total", f"{total:.2f}%")
    if water_qs <= 0:
        st.error("The selected active levels exceed the available formula space. Reduce active levels or revise the base.")
    elif abs(total - 100.0) < 0.001:
        st.success("Water phase recalculated q.s. to 100%.")
    formula["Batch weight (g)"] = (formula["Percent"] * batch_g / 100).round(4)

    # Live visual mock-up updates whenever product type, selected actives or levels change.
    preview_colour, preview_opacity, preview_texture, colour_note, appearance_cautions = infer_product_appearance(product_type, formula)
    preview_left, preview_right = st.columns([1, 1.15], gap="large")
    with preview_left:
        st.markdown("### Live product appearance")
        st.markdown(
            f'<div style="background:linear-gradient(145deg,#f8fafc,#eef2f7);border:1px solid #e2e8f0;border-radius:18px;padding:12px;text-align:center">{product_preview_svg(product_type, preview_colour, preview_opacity)}</div>',
            unsafe_allow_html=True,
        )
    with preview_right:
        st.markdown("### What the preview suggests")
        st.markdown(f"**Format:** {product_type}  ")
        st.markdown(f"**Indicative texture:** {preview_texture}  ")
        st.markdown(f"**Colour cue:** {colour_note}")
        st.markdown(f'<div style="display:flex;align-items:center;gap:10px;margin:10px 0"><div style="width:34px;height:34px;border-radius:9px;border:1px solid #cbd5e1;background:{preview_colour}"></div><span style="font-size:0.9rem;color:#475569">Illustrative colour swatch</span></div>', unsafe_allow_html=True)
        for caution in appearance_cautions:
            st.warning(caution)
        st.caption("This is a design visualisation, not a photograph or AI prediction of the finished batch. Actual colour, clarity, viscosity, texture and phase behaviour depend on raw-material grade, processing, pH, packaging and stability testing.")

    st.dataframe(formula, use_container_width=True, hide_index=True)
    st.caption("Water q.s. is recalculated automatically. pH adjusters and neutralisers are allowances only: actual quantities must be determined by measured lab pH, not assumed from this spreadsheet.")
    findings = []
    lo, hi = base["range"]
    if not (lo <= target_ph <= hi):
        findings.append(("HIGH", f"Target pH {target_ph:.1f} is outside the template's screening window ({lo:.1f}–{hi:.1f}).", "Review product purpose, ingredient stability, preservative performance and supplier guidance."))
    else:
        findings.append(("INFO", f"Target pH {target_ph:.1f} is within the template screening window.", "This is not a prediction or measurement of final pH; verify on a lab batch using a calibrated pH meter."))
    for name in chosen_actives:
        rule = ACTIVE_RULES[name]
        if rule["ph"] and not (rule["ph"][0] <= target_ph <= rule["ph"][1]):
            findings.append(("HIGH", f"{name}: target pH may be outside the ingredient's provisional screening window.", f"Rule window {rule['ph'][0]:.1f}–{rule['ph'][1]:.1f}; confirm exact supplier data and stability at final pH."))
        findings.append(("INFO", f"{name} — {rule['solubility']}.", rule["notes"]))
        if rule["phase"] == "Oil" and product_type in ("Gel", "Serum"):
            findings.append(("HIGH", f"{name} is oil-soluble but the selected {product_type.lower()} base is water-based.", "A compatible solubiliser/emulsifier and validated process are not currently included in this base."))
        if name == "Retinol (raw material)":
            findings.append(("HIGH", "Retinol requires a specialist-designed, stabilised delivery system.", "Confirm active assay, supplier-stabilised form, light/oxygen protection, packaging, safety assessment and current market-specific restrictions. The displayed screening level is not a manufacturing instruction."))
        if name == "Salicylic Acid":
            findings.append(("HIGH", "Salicylic acid needs a validated solvent and pH design plus regulatory review.", "It is poorly water soluble. Do not assume it dissolves in this base; verify current Indian product-category restrictions and the target market before proceeding."))
        if name in ("Ceramide Complex (supplier blend)", "Peptide Complex (supplier blend)", "Oat Extract (supplier-defined)", "Licorice Extract (supplier-defined)"):
            findings.append(("HIGH", f"{name} is supplier-defined and cannot be formulated from its generic name alone.", "Obtain the full INCI composition, carrier, active content, recommended use level, pH/temperature limits and compatibility data for the exact commercial grade."))
    if "Niacinamide" in chosen_actives and target_ph < 5.0:
        findings.append(("HIGH", "Niacinamide selected below its provisional pH screening window.", "Review supplier stability data; avoid assuming compatibility with strongly acidic systems."))
    if "Citric Acid" in chosen_actives and "Niacinamide" in chosen_actives:
        findings.append(("HIGH", "Niacinamide and a pH-adjusting acid were selected together.", "This is not an automatic incompatibility, but final pH and stability must be confirmed; citric acid is not an acne-treatment active."))
    names = set(formula["Ingredient"].str.lower())
    water_present = "aqua / water" in names
    preservative_present = "phenoxyethanol" in names or "preservative" in names
    oil_names = {"squalane","caprylic/capric triglyceride","tocopherol"}
    oil_present = bool(names & oil_names)
    emulsifier_present = "glyceryl stearate citrate" in names
    if water_present and not preservative_present:
        findings.append(("HIGH", "Water-containing formula has no identified preservative system.", "Select a broad-spectrum system appropriate to the full formula and packaging; perform preservative efficacy/challenge testing."))
    else:
        findings.append(("INFO", "Preservative component is present in the template.", "Presence alone does not establish broad-spectrum protection, legal compliance or efficacy. Validate the complete system with PET/challenge testing."))
    if water_present and oil_present and not emulsifier_present:
        findings.append(("HIGH", "Oil-soluble material present without a listed emulsifier.", "Check solubilisation/emulsion architecture. Do not assume an oil-phase active will remain uniformly dispersed in a water gel/serum."))
    if product_type in ("Gel","Serum") and oil_present:
        findings.append(("HIGH", "Oil-soluble active/emollient selected in a water-based gel/serum.", "The current base has no dedicated oil-phase emulsifier/solubiliser; choose a compatible delivery system or remove the oil-soluble selection."))
    if "carbomer" in names and target_ph < 5.5:
        findings.append(("HIGH", "Carbomer gel viscosity may be sensitive to neutralisation and final pH.", "Confirm the exact polymer grade and neutralisation curve; measure viscosity and pH experimentally."))
    if any(n in names for n in ("citric acid","sodium hydroxide")):
        findings.append(("HIGH", "pH adjuster/neutraliser is an allowance, not a fixed validated dose.", "Add dilute solution incrementally and measure pH; account for the solution's water in the final mass balance."))
    findings.append(("INFO", "Compatibility screen is rule-based and incomplete.", "No thermodynamic solubility prediction, interaction model, stability study, microbial assessment or experimental validation is performed."))
    st.subheader("Scientific and formulation checks")
    for level, title, action in findings:
        if level == "HIGH": st.warning(f"**{title}** {action}")
        else: st.info(f"**{title}** {action}")
    out = formula.copy()
    st.download_button("Download revised formula CSV", out.to_csv(index=False).encode("utf-8"), "formuveda_india_revised_formula.csv", "text/csv")
    report = ["FORMUVEDA INDIA — RULE-BASED FORMULATION DRAFT", f"Date: {date.today().isoformat()}", f"Product type: {product_type}", f"Target pH: {target_ph:.1f}", f"Batch size: {batch_g:.2f} g", f"Benefits: {', '.join(benefits) or 'None selected'}", f"Selected actives: {', '.join(chosen_actives) or 'None'}", "", "BENEFIT-LED RECOMMENDATIONS", "\n".join([f"{n}: {ACTIVE_RULES[n]['why']} Suggested screening level: {ACTIVE_RULES[n]['range']}." for n in candidate_actives]), "", "FORMULA", out.to_string(index=False), "", "RULE-BASED FINDINGS"]
    report.extend([f"[{level}] {title} {action}" for level,title,action in findings])
    report += ["", "LIMITATION: Preliminary rule-based decision support only. Not experimentally validated, not a safety assessment, not regulatory approval, and not manufacturing instructions."]
    st.download_button("Download formulation screening report", "\n".join(report), "formuveda_india_formulation_report.txt", "text/plain")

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
    st.download_button("Download starter ingredient library", INGREDIENTS.to_csv(index=False).encode("utf-8"), "formuveda_india_ingredient_library.csv", "text/csv")
    st.warning("Expand this database only with verified INCI/chemical identity, supplier documents, authoritative standards and properly licensed data. Do not treat this starter list as exhaustive.")

elif page == "Fragrance Creation Lab":
    st.subheader("Fragrance Creation Lab")
    st.markdown("Explore fragrance directions, build a note pyramid, create a blend brief and export a working composition sheet.")
    st.caption("Creative concept-planning only. The starter materials below are illustrative; this module does not predict odour, establish safe use levels, validate stability or certify IFRA / Indian regulatory compliance.")

    # Curated starter accords are creative starting points, not validated perfume formulas.
    ACCORDS = {
        "Bright Citrus Floral": pd.DataFrame([
            {"Material":"Limonene","Note family":"Citrus","Role":"Top","Percent":12.0},
            {"Material":"Linalyl Acetate","Note family":"Fresh floral / citrus","Role":"Heart","Percent":18.0},
            {"Material":"Linalool","Note family":"Floral / fresh","Role":"Heart","Percent":10.0},
            {"Material":"Benzyl Salicylate","Note family":"Floral / balsamic","Role":"Base","Percent":5.0},
            {"Material":"Perfumer's alcohol / carrier","Note family":"Carrier","Role":"Carrier","Percent":55.0},
        ]),
        "Soft Floral Amber": pd.DataFrame([
            {"Material":"Linalool","Note family":"Floral / fresh","Role":"Top","Percent":8.0},
            {"Material":"Linalyl Acetate","Note family":"Floral","Role":"Heart","Percent":17.0},
            {"Material":"Benzyl Salicylate","Note family":"Floral / balsamic","Role":"Base","Percent":15.0},
            {"Material":"Vanillin","Note family":"Sweet / gourmand","Role":"Base","Percent":5.0},
            {"Material":"Perfumer's alcohol / carrier","Note family":"Carrier","Role":"Carrier","Percent":55.0},
        ]),
        "Warm Vanilla Comfort": pd.DataFrame([
            {"Material":"Vanillin","Note family":"Sweet / gourmand","Role":"Base","Percent":8.0},
            {"Material":"Benzyl Salicylate","Note family":"Floral / balsamic","Role":"Base","Percent":12.0},
            {"Material":"Linalool","Note family":"Floral / fresh","Role":"Heart","Percent":8.0},
            {"Material":"Linalyl Acetate","Note family":"Floral","Role":"Heart","Percent":7.0},
            {"Material":"Perfumer's alcohol / carrier","Note family":"Carrier","Role":"Carrier","Percent":65.0},
        ]),
        "Fresh Green Citrus": pd.DataFrame([
            {"Material":"Limonene","Note family":"Citrus","Role":"Top","Percent":16.0},
            {"Material":"Linalyl Acetate","Note family":"Fresh floral / citrus","Role":"Heart","Percent":14.0},
            {"Material":"Linalool","Note family":"Floral / fresh","Role":"Heart","Percent":10.0},
            {"Material":"Benzyl Salicylate","Note family":"Floral / balsamic","Role":"Base","Percent":5.0},
            {"Material":"Perfumer's alcohol / carrier","Note family":"Carrier","Role":"Carrier","Percent":55.0},
        ]),
        "Sweet Floral Veil": pd.DataFrame([
            {"Material":"Linalyl Acetate","Note family":"Floral","Role":"Top","Percent":8.0},
            {"Material":"Linalool","Note family":"Floral / fresh","Role":"Heart","Percent":12.0},
            {"Material":"Benzyl Salicylate","Note family":"Floral / balsamic","Role":"Base","Percent":13.0},
            {"Material":"Vanillin","Note family":"Sweet / gourmand","Role":"Base","Percent":7.0},
            {"Material":"Perfumer's alcohol / carrier","Note family":"Carrier","Role":"Carrier","Percent":60.0},
        ]),
    }
    ACCORD_DESCRIPTIONS = {
        "Bright Citrus Floral": "A sparkling, upbeat direction with a fresh opening and a soft floral centre.",
        "Soft Floral Amber": "A rounded floral direction with a warmer, balsamic-sweet base impression.",
        "Warm Vanilla Comfort": "A cosy, sweet direction designed as a gentle gourmand concept.",
        "Fresh Green Citrus": "A crisp, bright direction suited to a clean and energetic fragrance brief.",
        "Sweet Floral Veil": "A soft floral direction with a sweet base and a smoother overall character.",
    }

    def load_perfume_template():
        chosen = st.session_state.get("perfume_template", "Build from scratch")
        if chosen in ACCORDS:
            st.session_state["perfume_formula"] = ACCORDS[chosen].copy()
            st.session_state.pop("perfume_editor", None)

    # Discovery experience: turns a few creative preferences into a suggested starting point.
    st.markdown("### 1. Discover your fragrance direction")
    q1, q2, q3 = st.columns(3)
    with q1:
        mood = st.selectbox("What mood should it evoke?", ["Fresh & energetic", "Elegant & soft", "Warm & comforting", "Sweet & playful"], key="perfume_mood")
    with q2:
        preferred_family = st.selectbox("Which direction attracts you?", ["Citrus / fresh", "Floral", "Warm / sweet", "Surprise me"], key="perfume_family")
    with q3:
        strength = st.select_slider("Desired impression", options=["Very light", "Light", "Balanced", "Expressive"], value="Balanced", key="perfume_strength")

    if preferred_family == "Citrus / fresh" or mood == "Fresh & energetic":
        suggested = "Bright Citrus Floral" if preferred_family != "Citrus / fresh" else "Fresh Green Citrus"
    elif mood == "Warm & comforting" or preferred_family == "Warm / sweet":
        suggested = "Warm Vanilla Comfort"
    elif mood == "Sweet & playful":
        suggested = "Sweet Floral Veil"
    elif preferred_family == "Surprise me":
        suggested = "Soft Floral Amber"
    else:
        suggested = "Soft Floral Amber"

    st.success(f"Your suggested starting direction: **{suggested}** — {ACCORD_DESCRIPTIONS[suggested]}")
    st.caption(f"Creative brief: {mood.lower()} · {preferred_family.lower()} · {strength.lower()} impression. These preferences guide the concept only; they do not calculate a safe concentration.")

    st.markdown("### 2. Choose a creative starting point")
    choices = ["Build from scratch"] + list(ACCORDS.keys())
    if "perfume_template" not in st.session_state:
        st.session_state["perfume_template"] = suggested
        st.session_state["perfume_formula"] = ACCORDS[suggested].copy()
    selected_template = st.selectbox("Accord inspiration", choices, key="perfume_template", on_change=load_perfume_template)
    if selected_template in ACCORDS:
        st.info(ACCORD_DESCRIPTIONS[selected_template])
    else:
        st.info("Start with your own materials and build a unique fragrance brief.")

    st.markdown("### 3. Build your fragrance pyramid")
    st.write("Edit the materials, note families, roles and planning percentages. Add or remove rows as needed.")
    if "perfume_formula" not in st.session_state:
        st.session_state.perfume_formula = pd.DataFrame([
            {"Material":"Limonene","Note family":"Citrus","Role":"Top","Percent":10.0},
            {"Material":"Linalool","Note family":"Floral / fresh","Role":"Heart","Percent":15.0},
            {"Material":"Benzyl Salicylate","Note family":"Floral / balsamic","Role":"Base","Percent":10.0},
            {"Material":"Perfumer's alcohol / carrier","Note family":"Carrier","Role":"Carrier","Percent":65.0},
        ])
    pf = st.data_editor(
        st.session_state.perfume_formula,
        num_rows="dynamic",
        use_container_width=True,
        key="perfume_editor",
        column_config={
            "Material": st.column_config.TextColumn("Material"),
            "Note family": st.column_config.TextColumn("Note family"),
            "Role": st.column_config.SelectboxColumn("Role", options=["Top","Heart","Base","Modifier","Carrier"]),
            "Percent": st.column_config.NumberColumn("Planning %", min_value=0.0, max_value=100.0, step=0.5, format="%.2f%%"),
        },
    )
    st.session_state.perfume_formula = pf

    # Guard against blank or non-numeric editor cells.
    pfout = pf.copy()
    pfout["Percent"] = pd.to_numeric(pfout["Percent"], errors="coerce").fillna(0.0)
    total = float(pfout["Percent"].sum())
    batch = st.number_input("Planning batch size (g)", min_value=1.0, max_value=10000.0, value=10.0, step=1.0, key="perfume_batch")
    pfout["Planning mass (g)"] = (pfout["Percent"] * batch / 100.0).round(4)

    m1, m2, m3 = st.columns(3)
    m1.metric("Composition total", f"{total:.2f}%")
    m2.metric("Batch size", f"{batch:.2f} g")
    m3.metric("Balance to 100%", f"{100-total:+.2f}%")
    if abs(total - 100.0) <= 0.01:
        st.success("The planning composition totals 100%. This is an arithmetic check only.")
    else:
        st.warning("The planning composition must total 100% before the mass breakdown is balanced. Adjust the percentages in the table.")

    # Show the pyramid as a simple visual distribution of the user's own planning percentages.
    role_order = ["Top", "Heart", "Base", "Modifier", "Carrier"]
    role_totals = pfout.groupby("Role")["Percent"].sum().reindex(role_order, fill_value=0).reset_index()
    role_totals.columns = ["Pyramid layer", "Planning %"]
    visible_roles = role_totals[role_totals["Planning %"] > 0]
    v1, v2 = st.columns([1.1, 1])
    with v1:
        st.markdown("#### Your scent pyramid")
        if not visible_roles.empty:
            st.bar_chart(visible_roles.set_index("Pyramid layer"), height=230)
        else:
            st.caption("Add percentages to see your pyramid.")
    with v2:
        st.markdown("#### Blend breakdown")
        st.dataframe(pfout, use_container_width=True, hide_index=True)

    st.markdown("### 4. Give your fragrance an identity")
    name_col, story_col = st.columns([1, 2])
    with name_col:
        fragrance_name = st.text_input("Your fragrance name", value="Monsoon Reverie", max_chars=50, key="perfume_name")
        fragrance_tagline = st.text_input("Short tagline", value="A little memory in every note", max_chars=90, key="perfume_tagline")
    with story_col:
        st.markdown("#### Fragrance concept card")
        note_summary = ", ".join([str(x) for x in pfout.loc[pfout["Percent"] > 0, "Note family"].dropna().unique()]) or "Your chosen notes"
        st.markdown(f"**{fragrance_name or 'Untitled fragrance'}**")
        st.write(fragrance_tagline)
        st.caption(f"{suggested} direction · {strength} impression · Note palette: {note_summary}")
        st.write("A creative brief for your next fragrance experiment. Refine the accord, evaluate it with a qualified perfumer and document the sensory result after a physical blotter evaluation.")

    st.markdown("### 5. Save and share your concept")
    export = pfout.copy()
    export.insert(0, "Fragrance name", fragrance_name)
    export.insert(1, "Suggested direction", suggested)
    export.insert(2, "Mood brief", mood)
    export.insert(3, "Desired impression", strength)
    export.insert(4, "Tagline", fragrance_tagline)
    st.download_button("Download fragrance concept sheet (CSV)", export.to_csv(index=False).encode("utf-8"), "formuveda_fragrance_concept.csv", "text/csv")
    st.download_button("Download fragrance pyramid (CSV)", role_totals.to_csv(index=False).encode("utf-8"), "formuveda_fragrance_pyramid.csv", "text/csv")

    with st.expander("Professional review checklist and limitations"):
        st.markdown("""
- Confirm exact identity, purity, supplier, SDS and allergen documentation for every raw material.
- Check current IFRA Standards and the applicable product category and use level for the complete fragrance composition.
- Review applicable Indian Cosmetics Rules, BIS standards, labelling and claims for the intended product.
- Assess oxidation, colour, odour drift, solubility, packaging compatibility and stability using suitable testing.
- Do not use the sample accord percentages as a ready-to-manufacture or skin-safe formula. A 100% total only confirms arithmetic balance; it does not establish safe use.
        """)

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
st.caption("FormuVeda India v2.0 • Ingredient Intelligence Engine • Rule-based decision support • Not for direct manufacturing or consumer use")
