"""
IBM Watson AI Client for KrishiSahay.
Uses IBM watsonx.ai (granite-13b-chat or ibm/granite models) for response generation.
Falls back to a local rule-based system when IBM credentials are not configured.
"""
import os
import requests
import json
from typing import Optional


class IBMWatsonClient:
    def __init__(self):
        self.api_key = os.getenv("IBM_API_KEY", "")
        self.project_id = os.getenv("IBM_PROJECT_ID", "")
        self.region = os.getenv("IBM_REGION", "us-south")
        self.model_id = os.getenv("IBM_MODEL_ID", "ibm/granite-13b-chat-v2")
        self.base_url = f"https://{self.region}.ml.cloud.ibm.com"
        self._token = None
        self._is_configured = bool(self.api_key and self.project_id)

        if self._is_configured:
            print("[IBMWatson] Credentials found. IBM watsonx.ai enabled.")
        else:
            print("[IBMWatson] No credentials found. Using local fallback engine.")

    def _get_iam_token(self) -> Optional[str]:
        """Fetch IBM IAM token using API key."""
        try:
            response = requests.post(
                "https://iam.cloud.ibm.com/identity/token",
                data={
                    "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                    "apikey": self.api_key
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=10
            )
            if response.status_code == 200:
                return response.json()["access_token"]
        except Exception as e:
            print(f"[IBMWatson] Token fetch error: {e}")
        return None

    def generate_response(self, prompt: str) -> str:
        """Generate a response using IBM Watson or fallback."""
        if self._is_configured:
            return self._call_watson_api(prompt)
        return self._local_fallback(prompt)

    def _call_watson_api(self, prompt: str) -> str:
        """Call IBM watsonx.ai text generation API."""
        try:
            token = self._get_iam_token()
            if not token:
                return self._local_fallback(prompt)

            url = f"{self.base_url}/ml/v1/text/generation?version=2023-05-29"
            headers = {
                "Accept": "application/json",
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}"
            }
            payload = {
                "input": prompt,
                "model_id": self.model_id,
                "project_id": self.project_id,
                "parameters": {
                    "decoding_method": "greedy",
                    "max_new_tokens": 512,
                    "min_new_tokens": 50,
                    "temperature": 0.7,
                    "repetition_penalty": 1.1
                }
            }
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                generated = result.get("results", [{}])[0].get("generated_text", "")
                return generated.strip() if generated else self._local_fallback(prompt)
            else:
                print(f"[IBMWatson] API error {response.status_code}: {response.text}")
                return self._local_fallback(prompt)
        except Exception as e:
            print(f"[IBMWatson] Generation error: {e}")
            return self._local_fallback(prompt)

    def _local_fallback(self, prompt: str) -> str:
        """
        Local rule-based fallback engine.
        Used when IBM credentials are not configured or API fails.
        Extracts the question from the prompt and returns contextual guidance.
        """
        # Extract the question from prompt
        question = ""
        if "Farmer's Question:" in prompt:
            question = prompt.split("Farmer's Question:")[-1].split("Instructions:")[0].strip()

        q_lower = question.lower()

        # Pest-related queries
        if any(w in q_lower for w in ["pest", "insect", "aphid", "borer", "whitefly", "caterpillar", "bug"]):
            return (
                "For pest management, first identify the specific pest by observing leaf damage patterns. "
                "For sucking pests (aphids, whiteflies): spray neem oil solution (5ml/litre water) every 7 days. "
                "For stem borers: use Chlorpyrifos 20EC @ 2ml/litre or Carbofuran 3G granules in soil. "
                "For caterpillars: use Bacillus thuringiensis (Bt) spray which is eco-friendly. "
                "Always spray in early morning or evening. Rotate pesticides to prevent resistance. "
                "Check PM Fasal Bima Yojana for crop loss compensation due to pest attacks."
            )

        # Fertilizer-related queries
        elif any(w in q_lower for w in ["fertilizer", "fertiliser", "urea", "npk", "nutrient", "manure", "compost"]):
            return (
                "For balanced crop nutrition, follow the NPK ratio recommended for your soil type. "
                "General recommendation: Apply 120:60:60 kg N:P:K per hectare for most cereal crops. "
                "Apply 50% Nitrogen + full Phosphorus + full Potassium as basal dose before sowing. "
                "Remaining 50% Nitrogen in 2 split doses: at tillering and at panicle initiation. "
                "Use organic manure (FYM) @ 10 tonnes/hectare to improve soil health. "
                "Soil testing is recommended every 3 years — available free at Krishi Vigyan Kendras (KVK). "
                "Urea should be applied in the evening to reduce volatilization losses."
            )

        # Government schemes
        elif any(w in q_lower for w in ["scheme", "subsidy", "yojana", "government", "loan", "insurance", "pm"]):
            return (
                "Key Government Schemes for Farmers in 2024:\n"
                "1. PM-KISAN: Rs 6,000/year direct benefit transfer to eligible farmers. Register at pmkisan.gov.in\n"
                "2. PM Fasal Bima Yojana: Crop insurance at 2% premium for Kharif, 1.5% for Rabi crops.\n"
                "3. Kisan Credit Card (KCC): Loan up to Rs 3 lakh at 4% interest rate.\n"
                "4. PM Krishi Sinchai Yojana: Subsidy up to 55% on micro-irrigation (drip/sprinkler).\n"
                "5. Soil Health Card Scheme: Free soil testing and nutrient recommendations.\n"
                "Visit your nearest Common Service Centre (CSC) or call Kisan Call Centre: 1800-180-1551."
            )

        # Irrigation-related
        elif any(w in q_lower for w in ["water", "irrigation", "drip", "sprinkler", "drought", "flood"]):
            return (
                "Efficient water management for crops:\n"
                "- Drip irrigation saves 40-50% water and increases yield by 20-30%. "
                "Get 55% subsidy under PM Krishi Sinchai Yojana.\n"
                "- Critical irrigation stages for rice: transplanting, tillering, flowering (avoid drought stress).\n"
                "- For wheat: 5-6 irrigations — crown root initiation, tillering, jointing, booting, milking, dough stage.\n"
                "- Use tensiometers or soil moisture sensors for precision irrigation.\n"
                "- Mulching with crop residue reduces soil moisture loss by 25-30%.\n"
                "- Rainwater harvesting through farm ponds — get construction subsidy from NABARD."
            )

        # Soil health
        elif any(w in q_lower for w in ["soil", "ph", "organic", "carbon", "micronutrient", "zinc", "boron"]):
            return (
                "Soil health management recommendations:\n"
                "- Get a free Soil Health Card from your nearest Agriculture Department office or KVK.\n"
                "- Ideal soil pH for most crops: 6.0–7.5. Apply lime to acidic soils, gypsum to alkaline soils.\n"
                "- For zinc deficiency (yellowing in young leaves): apply Zinc Sulphate @ 25 kg/hectare.\n"
                "- For boron deficiency (stunted growth, hollow stems): spray Borax 0.2% solution.\n"
                "- Green manuring with Dhaincha or Sunhemp before planting improves organic matter.\n"
                "- Avoid burning crop residue — incorporate it to improve soil organic carbon."
            )

        # Weather / Season
        elif any(w in q_lower for w in ["weather", "rain", "monsoon", "kharif", "rabi", "season", "sowing"]):
            return (
                "Seasonal cropping guidance for Indian agriculture:\n"
                "- Kharif season (June–November): Rice, Maize, Sorghum, Cotton, Soybean, Groundnut.\n"
                "  Sow after first monsoon rains. Ensure field drainage for excess water.\n"
                "- Rabi season (November–April): Wheat, Mustard, Chickpea, Peas, Potato.\n"
                "  Sow when temperature drops below 25°C. Irrigation is critical.\n"
                "- Zaid/Summer season (March–June): Cucumber, Watermelon, Muskmelon, Fodder crops.\n"
                "- Check weather forecasts via Meghdoot App or Kisan Suvidha App for sowing decisions.\n"
                "- Join Damini App for lightning alerts to stay safe during fieldwork."
            )

        # Seeds
        elif any(w in q_lower for w in ["seed", "variety", "hybrid", "germination", "nursery", "transplant"]):
            return (
                "Seed selection and management:\n"
                "- Always use certified seeds from government recognized sources or reputed companies.\n"
                "- Seed treatment before sowing: Use Thiram 75WP @ 2.5g/kg seed for fungal protection.\n"
                "  For bacterial diseases: Streptocycline 0.01% solution soaking for 30 min.\n"
                "- Test germination: Place 100 seeds on wet cloth for 5 days — aim for >85% germination.\n"
                "- High Yielding Varieties (HYV) are available free/subsidized through National Seeds Corporation.\n"
                "- Use Rhizobium inoculant for legume seeds (Dal crops) to fix atmospheric nitrogen.\n"
                "- Seed storage: keep in airtight containers with silica gel, in cool dry place."
            )

        # Default/general answer
        else:
            return (
                f"Thank you for your query about '{question}'.\n\n"
                "Based on agricultural best practices:\n"
                "- Consult your local Krishi Vigyan Kendra (KVK) for region-specific advice.\n"
                "- Call the free Kisan Call Centre helpline: 1800-180-1551 (available in multiple languages).\n"
                "- Use the Kisan Suvidha mobile app for weather, market prices, and expert advice.\n"
                "- For government schemes, visit the PM-KISAN portal: pmkisan.gov.in\n"
                "- Local Agriculture Extension Officers (AEO) visit villages regularly — you can meet them "
                "at your nearest Krishi office for personalized crop guidance.\n\n"
                "Please provide more details about your specific crop and problem for a more targeted answer."
            )
