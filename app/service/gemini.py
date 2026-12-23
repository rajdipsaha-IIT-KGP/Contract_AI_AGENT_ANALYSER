
from google import genai
from dotenv import load_dotenv
import json

from app.config import GEMINI_API_KEY
from app.service.prompt import CONTRACT_ANALYSIS_PROMPT
from app.Model.models import AnalysisResult, CluaseAnalysis, RiskFlag

load_dotenv()

client = genai.Client(api_key=GEMINI_API_KEY)


async def gemini_analyze_contract(contract_id: str, text_content: str):
    """
    Analyze a contract using Gemini and return clean, readable text.
    """

    try:
        prompt = CONTRACT_ANALYSIS_PROMPT.format(
            contract_text=text_content[:15000]
        )

        prompt += """

        FORMATTING INSTRUCTIONS:
        1. Return clean, professional, human-readable plain text.
        2. Do not use Markdown formatting.
        3. Do not use **, *, #, backticks, or Markdown headings.
        4. Use clear section titles in normal text.
        5. Use numbered sections where appropriate.
        6. Keep paragraphs short and well-organized.
        7. Use simple English and explain legal terminology.
        8. Do not invent information that is not present in the contract.
        9. Clearly mention the relevant clause numbers.
        """

        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={
                "temperature": 0.2,
                "max_output_tokens": 4096
            }
        )

        analysis_data = json.loads(response.text)

        if not analysis_data:
            raise ValueError("Gemini returned an empty response.")

        
   
    except Exception as e:
        raise RuntimeError(f"Contract analysis failed: {str(e)}")

    key_clause = [CluaseAnalysis(**clause) for clause in analysis_data.get("key_clauses", [])]
    risk_flags = [RiskFlag(**risk) for risk in analysis_data.get("risk_flags", [])]

    result = AnalysisResult(
        contract_id=contract_id,
        summary=analysis_data.get("summary", ""),
        contract_type=analysis_data.get("contract_type", ""),
        key_clauses=key_clause,
        risk_flags=risk_flags,
        overall_risk_level=analysis_data.get("overall_risk_level", ""),
        recommendations=analysis_data.get("recommendations", [])
    )
    return result
