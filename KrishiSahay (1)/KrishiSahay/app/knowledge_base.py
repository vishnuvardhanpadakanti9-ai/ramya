"""
Knowledge Base for KrishiSahay.
Loads agricultural knowledge from JSON files and provides document retrieval.
"""
import os
import json
from typing import List, Dict


KNOWLEDGE_DATA = [
    # === CROP MANAGEMENT ===
    {
        "id": "crop_001",
        "title": "Rice Cultivation Guide",
        "category": "Crop Management",
        "source": "ICAR Rice Research",
        "content": (
            "Rice cultivation requires well-puddled soil and standing water of 5-7 cm during vegetative stage. "
            "Transplant 25-30 day old seedlings at 20x15 cm spacing. Apply 120:60:60 NPK kg/ha. "
            "Key varieties: IR-36, Swarna, Pusa Basmati 1121. Harvest when 80% grains turn golden. "
            "Common diseases: Blast (use Tricyclazole), Bacterial Leaf Blight (use Copper Oxychloride). "
            "Yield potential: 5-7 tonnes/hectare with proper management."
        )
    },
    {
        "id": "crop_002",
        "title": "Wheat Farming Best Practices",
        "category": "Crop Management",
        "source": "ICAR Wheat Research",
        "content": (
            "Wheat sowing window: November 1-25 (timely), November 25-December 25 (late). "
            "Seed rate: 100 kg/ha for timely, 125 kg/ha for late sowing. Row spacing: 22.5 cm. "
            "Irrigation schedule: Crown root initiation (21 days), Tillering (40 days), Jointing (60 days), "
            "Booting (80 days), Milking (95 days), Dough stage (110 days). "
            "Top varieties: HD-2967, GW-322, DBW-17, PBW-343. "
            "Fertilizer: 120:60:40 NPK kg/ha. Apply full P&K + 1/3 N at sowing, remaining N in 2 splits."
        )
    },
    {
        "id": "crop_003",
        "title": "Cotton Cultivation",
        "category": "Crop Management",
        "source": "CICR Cotton Institute",
        "content": (
            "Cotton is a Kharif crop sown in May-June. Bt Cotton hybrids are recommended for bollworm resistance. "
            "Spacing: 90x60 cm for irrigated, 90x45 cm for rainfed. "
            "Nutrient management: 100:50:50 NPK kg/ha + micronutrients. "
            "Critical stages for irrigation: Squaring, Flowering, Boll development. "
            "Major pests: Pink Bollworm, Whitefly, Thrips. Use pheromone traps for monitoring. "
            "Pink Bollworm: apply Spinosad 45SC @ 0.2ml/litre. "
            "Avoid excess irrigation to prevent root rot. Pick cotton when bolls are fully open."
        )
    },
    {
        "id": "crop_004",
        "title": "Tomato Cultivation Guide",
        "category": "Crop Management",
        "source": "IIVR Vegetable Research",
        "content": (
            "Tomato is grown year-round. Nursery: sow seeds in raised beds, transplant at 25-30 days. "
            "Spacing: 60x45 cm. Apply FYM 20-25 tonnes/ha before transplanting. "
            "Fertilizer: 120:80:100 NPK kg/ha. "
            "Training on stakes improves yield and reduces disease. "
            "Common diseases: Early Blight (Mancozeb 2.5g/litre), Late Blight (Metalaxyl+Mancozeb), "
            "Wilt (soil drench with Carbendazim). "
            "Fruit borer: Spinosad or Emamectin benzoate sprays. "
            "Harvest at breaker to full red stage depending on market distance."
        )
    },
    {
        "id": "crop_005",
        "title": "Maize/Corn Farming",
        "category": "Crop Management",
        "source": "ICAR Maize Research",
        "content": (
            "Maize is a Kharif crop sown in June-July. Hybrid varieties: DKC-9144, NK-6240, Pusa HM-4. "
            "Seed rate: 20 kg/ha. Spacing: 60x25 cm. Nutrient: 150:75:50 NPK kg/ha. "
            "Critical irrigation: Knee-high stage, Tasseling, and Silking stages. "
            "Fall Armyworm (FAW) is a major threat — apply Emamectin Benzoate 5SG @ 0.4g/litre in whorl. "
            "Harvest when grain moisture is 25-30% for green fodder, 14-16% for grain. "
            "Yield: 8-10 tonnes/ha with hybrid varieties and good management."
        )
    },

    # === PEST CONTROL ===
    {
        "id": "pest_001",
        "title": "Integrated Pest Management (IPM)",
        "category": "Pest Control",
        "source": "NIPHT IPM Division",
        "content": (
            "IPM combines biological, cultural, mechanical and chemical control methods. "
            "Step 1: Scout fields regularly (weekly) to identify pests and beneficial insects. "
            "Step 2: Use pheromone traps for monitoring - place 8-12 traps per hectare. "
            "Step 3: Biological control - release Trichogramma @ 50,000/ha for lepidopteran pests. "
            "Step 4: Neem-based pesticides as first line of chemical control. "
            "Step 5: Synthetic pesticides only when Economic Threshold Level (ETL) is crossed. "
            "Yellow sticky traps control whiteflies. Blue sticky traps for thrips. "
            "Never spray during flowering to protect pollinators like bees."
        )
    },
    {
        "id": "pest_002",
        "title": "Aphid and Sucking Pest Management",
        "category": "Pest Control",
        "source": "NCIPM Pest Management",
        "content": (
            "Aphids, whiteflies, jassids and thrips are major sucking pests. "
            "They suck plant sap and transmit viral diseases. "
            "Management: "
            "1. Yellow sticky traps @ 8 traps/ha for monitoring and mass trapping. "
            "2. Neem oil 5ml + soap 1ml per litre of water — spray every 7 days. "
            "3. Imidacloprid 70WG @ 0.3g/litre or Thiamethoxam 25WG @ 0.3g/litre for severe infestation. "
            "4. Spray on undersides of leaves where pests congregate. "
            "5. Maintain field hygiene - remove weed hosts. "
            "Avoid spraying insecticides in hot afternoon — spray in early morning or evening."
        )
    },
    {
        "id": "pest_003",
        "title": "Stem Borer Management in Rice and Maize",
        "category": "Pest Control",
        "source": "ICAR Entomology Division",
        "content": (
            "Stem borers cause 'dead heart' in vegetative stage and 'white ear' at grain filling. "
            "Yellow Stem Borer in rice, Spotted Stem Borer in maize are most damaging. "
            "ETL: 5% dead heart or 2 egg masses per 25 hills. "
            "Management: "
            "1. Release Trichogramma japonicum @ 50,000 eggs/ha at egg-laying stage (2-3 releases). "
            "2. Carbofuran 3G granules @ 33 kg/ha in standing water (rice). "
            "3. Chlorantraniliprole 18.5SC @ 0.3ml/litre spray. "
            "4. Emamectin Benzoate 5SG @ 0.4g/litre for fall armyworm in maize. "
            "5. Use resistant varieties where available."
        )
    },

    # === FERTILIZERS ===
    {
        "id": "fert_001",
        "title": "Soil Testing and Nutrient Management",
        "category": "Fertilizers",
        "source": "IARI Soil Science",
        "content": (
            "Soil testing every 3 years is recommended for optimum fertilizer use. "
            "Collect soil sample from 0-15 cm depth, 8-10 spots per field, mix well. "
            "Key parameters: pH, EC, Organic Carbon, N, P, K, S, Zn, B, Fe. "
            "Free soil testing at Krishi Vigyan Kendra (KVK) or Agriculture University labs. "
            "Soil Health Card provides crop-wise fertilizer recommendations. "
            "For acidic soils (pH<6): Apply agricultural lime @ 500-1000 kg/ha. "
            "For alkaline soils (pH>8): Apply gypsum @ 1-2 tonnes/ha + organic matter. "
            "Micronutrient correction: Zinc Sulphate @ 25 kg/ha for Zn deficiency, "
            "Borax @ 10 kg/ha for Boron deficiency, Ferrous Sulphate 0.5% spray for iron deficiency."
        )
    },
    {
        "id": "fert_002",
        "title": "Organic Farming and Biofertilizers",
        "category": "Fertilizers",
        "source": "NCOF Organic Farming",
        "content": (
            "Biofertilizers improve soil health and reduce chemical fertilizer use by 25-30%. "
            "Rhizobium inoculant for legume crops (soybean, groundnut, chickpea) — fixes atmospheric N. "
            "Azospirillum for non-legume crops — provides 20-25 kg N/ha equivalent. "
            "Phosphate Solubilizing Bacteria (PSB) — makes insoluble P available to crops. "
            "Mycorrhiza inoculant — improves nutrient and water uptake. "
            "Vermicompost @ 2-4 tonnes/ha improves soil structure and microbial activity. "
            "Green manuring with Dhaincha (Sesbania) or Sunhemp before rice transplanting. "
            "FYM (Farm Yard Manure) @ 10-15 tonnes/ha — apply 3-4 weeks before sowing and incorporate. "
            "Organic certification available under Participatory Guarantee System (PGS India)."
        )
    },
    {
        "id": "fert_003",
        "title": "Urea and Nitrogen Management",
        "category": "Fertilizers",
        "source": "IARI Agronomy",
        "content": (
            "Urea is the most common N fertilizer (46% N). Proper application improves efficiency. "
            "Split application: 3 splits better than single dose — basal + top dressing(s). "
            "Apply urea in the evening to reduce volatilization. "
            "Do not apply urea on waterlogged or very dry fields. "
            "Neem-coated urea (NCU) — mandatory in India, reduces N loss by 10-15%. "
            "Urea deep placement (UDP): Place urea briquettes 7-10 cm deep in rice — saves 30-40% N. "
            "Do not mix urea with Single Super Phosphate (SSP) directly — causes N loss. "
            "Fertigation (drip + fertilizer): use water-soluble grades like 19-19-19 or Urea 46%."
        )
    },

    # === GOVERNMENT SCHEMES ===
    {
        "id": "scheme_001",
        "title": "PM-KISAN Scheme",
        "category": "Government Schemes",
        "source": "Ministry of Agriculture",
        "content": (
            "PM Kisan Samman Nidhi (PM-KISAN): Rs 6,000/year income support to all landholding farmer families. "
            "Paid in 3 installments of Rs 2,000 each directly to bank accounts. "
            "Eligibility: Small and marginal farmers with cultivable land. "
            "How to apply: Visit pmkisan.gov.in or nearest CSC (Common Service Centre). "
            "Documents needed: Aadhaar card, bank account linked to Aadhaar, land records. "
            "Helpline: 155261 or 011-24300606. "
            "e-KYC is mandatory — complete online at pmkisan.gov.in or at CSC. "
            "Ineligible: Institutional landholders, constitutional post holders, serving/retired officers, "
            "taxpayers, doctors/engineers/lawyers/CA."
        )
    },
    {
        "id": "scheme_002",
        "title": "PM Fasal Bima Yojana - Crop Insurance",
        "category": "Government Schemes",
        "source": "PMFBY Portal",
        "content": (
            "PM Fasal Bima Yojana (PMFBY) provides comprehensive crop insurance to farmers. "
            "Premium rates: 2% for Kharif crops, 1.5% for Rabi crops, 5% for commercial/horticulture crops. "
            "Coverage: Sowing risk, standing crop damage (drought, flood, pest, disease), "
            "post-harvest losses, localized calamities. "
            "Coverage amount up to full sum insured (state government decides). "
            "How to enroll: Through CSC, Bank branch, Agriculture Department, or pmfby.gov.in. "
            "Deadline: Last date for Kharif (July 31), Rabi (December 31). "
            "Claim: Report crop damage within 72 hours via 14447 or crop insurance app. "
            "Documents: Aadhaar, Bank passbook, Land records, Sowing certificate."
        )
    },
    {
        "id": "scheme_003",
        "title": "Kisan Credit Card (KCC)",
        "category": "Government Schemes",
        "source": "NABARD",
        "content": (
            "Kisan Credit Card (KCC) provides flexible revolving credit to farmers. "
            "Interest rate: 7% per annum; with prompt repayment, get 3% interest subvention = effective 4%. "
            "Loan amount: Based on land holding, crops, and allied activities. Up to Rs 3 lakh at 4% interest. "
            "Coverage: Crop cultivation, post-harvest expenses, maintenance of farm assets, consumption needs. "
            "Also covers fishermen and animal husbandry farmers under PM Matsya Sampada Yojana. "
            "How to apply: Approach nearest bank branch with Aadhaar, land records, passport photo. "
            "Repayment: Flexible, aligned with crop harvest and marketing period. "
            "Renewal: Annual renewal with review of credit limit based on crop performance."
        )
    },
    {
        "id": "scheme_004",
        "title": "PM Krishi Sinchai Yojana - Irrigation Subsidy",
        "category": "Government Schemes",
        "source": "Ministry of Jal Shakti",
        "content": (
            "Pradhan Mantri Krishi Sinchayee Yojana (PMKSY) - 'Har Khet Ko Pani, More Crop Per Drop'. "
            "Per Drop More Crop (PDMC) component provides subsidy for micro-irrigation. "
            "Subsidy: 55% for small/marginal farmers, 45% for others on drip/sprinkler systems. "
            "Drip irrigation saves 40-50% water, increases yield 20-30%, reduces weed growth. "
            "Sprinkler irrigation: 25-35% water saving, suitable for uneven terrain. "
            "How to apply: Online at pmksy.gov.in or through Agriculture Department. "
            "Watershed development for rainfed areas under PMKSY-WDC component. "
            "Farm Pond scheme: Get subsidy for constructing farm ponds for rainwater harvesting."
        )
    },
    {
        "id": "scheme_005",
        "title": "e-NAM and Minimum Support Price",
        "category": "Government Schemes",
        "source": "NAFED / Ministry of Agriculture",
        "content": (
            "e-NAM (National Agricultural Market) is an online platform for transparent crop price discovery. "
            "Farmers can sell produce at APMC mandis connected to enam.gov.in. "
            "Register free at e-NAM portal or Mandi office with Aadhaar and bank account. "
            "Minimum Support Price (MSP): Government announces MSP for 23 crops each season. "
            "Procurement agencies: FCI (wheat/rice), NAFED (oilseeds/pulses), State agencies. "
            "Price Deficiency Payment Scheme (PDPS): Compensation if market price < MSP. "
            "PM Annadata Aay Sanrakshan Abhiyan (PM-AASHA) for oilseeds, pulses, copra. "
            "Kisan Rail: Special trains for perishable produce transport at subsidized rates."
        )
    },

    # === SOIL HEALTH ===
    {
        "id": "soil_001",
        "title": "Soil Health Card Scheme",
        "category": "Soil Health",
        "source": "Department of Agriculture",
        "content": (
            "Soil Health Card (SHC) is a government initiative to provide crop-wise nutrient recommendations. "
            "Every farmer can get a free Soil Health Card every 2 years from Agriculture Department. "
            "SHC tests 12 parameters: N, P, K, S, Zn, B, Fe, Mn, Cu, pH, EC, Organic Carbon. "
            "Color-coded recommendations: Green (sufficient), Yellow (marginal), Red (deficient). "
            "Following SHC recommendations can save 10-15% on fertilizer costs. "
            "Apply only recommended doses — over-fertilization causes soil damage and water pollution. "
            "Register for SHC at soilhealth.dac.gov.in or nearest Agriculture office."
        )
    },

    # === WEATHER & ADVISORY ===
    {
        "id": "weather_001",
        "title": "Agro-Meteorological Advisory Services",
        "category": "Weather",
        "source": "IMD Agromet",
        "content": (
            "India Meteorological Department (IMD) provides weekly weather-based crop advisories. "
            "Meghdoot App: Get 5-day weather forecast and crop advisories free on mobile. "
            "Kisan Suvidha App: One-stop solution for weather, market prices, dealers, expert advice. "
            "Damini App: Lightning prediction and alerts — important for farmer field safety. "
            "mKisan Portal: SMS-based weather advisories in regional languages. "
            "Weather-based agro-advisories available at district level from KVKs. "
            "Automatic Weather Stations (AWS) data available at imdagrimet.gov.in. "
            "Sowing decisions: Sow after pre-sowing irrigation or first monsoon rain for good germination."
        )
    }
]


class KnowledgeBase:
    def __init__(self):
        self.documents = KNOWLEDGE_DATA
        # Optionally load additional documents from data/ directory
        self._load_external_data()

    def _load_external_data(self):
        """Load any additional JSON knowledge files from data directory."""
        data_dir = "data"
        if os.path.exists(data_dir):
            for filename in os.listdir(data_dir):
                if filename.endswith(".json"):
                    try:
                        filepath = os.path.join(data_dir, filename)
                        with open(filepath, "r", encoding="utf-8") as f:
                            extra_docs = json.load(f)
                            if isinstance(extra_docs, list):
                                self.documents.extend(extra_docs)
                                print(f"[KnowledgeBase] Loaded {len(extra_docs)} docs from {filename}")
                    except Exception as e:
                        print(f"[KnowledgeBase] Error loading {filename}: {e}")

    def get_all_documents(self) -> List[Dict]:
        return self.documents

    def get_by_category(self, category: str) -> List[Dict]:
        return [d for d in self.documents if d.get("category", "").lower() == category.lower()]

    def get_by_id(self, doc_id: str) -> Dict:
        for doc in self.documents:
            if doc.get("id") == doc_id:
                return doc
        return {}
