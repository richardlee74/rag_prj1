import httpx
import json
import base64
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class OllamaService:
    def __init__(self, base_url: str = "http://127.0.0.1:11434"):
        self.base_url = f"{base_url}/api/generate"
        self.model = "llama3.1:latest" 
        self.vl_model = "qwen2.5vl:7b" # Use a vision model for images
        logger.info(f"OllamaService initialized. Primary: {self.model}, VL: {self.vl_model}")

    async def check_models(self):
        async with httpx.AsyncClient() as client:
            try:
                res = await client.get(f"{self.base_url}/tags")
                models = [m['name'] for m in res.json().get('models', [])]
                logger.info(f"Available models in Ollama: {models}")
                return models
            except Exception as e:
                logger.error(f"Failed to check models: {e}")
                return []

    async def analyze_process_image(self, image_path: str, prompt: str) -> Dict[str, Any]:
        """Analyze process flowchart or table image using Qwen-VL via Ollama."""
        try:
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")

            payload = {
                "model": self.vl_model,
                "prompt": prompt,
                "images": [image_data],
                "stream": False,
                "format": "json"
            }

            print(f"Sending request to Ollama (Vision): {self.base_url}")
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(self.base_url, json=payload)
                if response.status_code != 200:
                    print(f"Ollama Error Response: {response.text}")
                response.raise_for_status()
                result = response.json()
                raw_response = result.get("response", "{}")
                return self._safe_json_parse(raw_response, {})
        except Exception as e:
            print(f"Error in analyze_process_image: {str(e)}")
            raise e

    async def extract_process_steps_from_text(self, text: str) -> List[Dict[str, Any]]:
        """Extract process steps from text content using LLM."""
        try:
            text_context = text[:8000]
            prompt = f"""[반도체 공정 작업지도서 데이터]
{text_context}

위 데이터에서 공정 단계(Step)들을 순서대로 추출하세요. 
**주의: 답변 시작 시 '### Step', '여기 데이터입니다' 같은 어떤 설명이나 라벨도 붙이지 마십시오. 오직 순수한 JSON 리스트만 출력하십시오.**

**추출 규칙:**
1. 각 단계의 '이름(명칭)', '사용 장비', '주요 조건(온도, 압력 등)'을 찾아내세요.
2. 장비 이름을 공정명으로 쓰지 말고, 실제 행위(세정, 이온주입 등)를 `name`으로 사용하세요.
3. `params`에는 해당 단계의 수치 데이터를 최대한 포함하세요.
4. 결과는 다른 설명 없이 순수 JSON 리스트(`[...]`)만 출력하세요.

**출력 예시:**
[
  {{
    "id": "Step_1", 
    "name": "산화 (Oxidation)", 
    "tool": "TEL Alpha-8SE", 
    "params": {{"temp": "1000C", "time": "30min"}}
  }}
]"""
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }

            logger.info(f"Sending extract_steps request to {self.model}. Text length: {len(text_context)}")
            async with httpx.AsyncClient(timeout=600.0) as client:
                response = await client.post(self.base_url, json=payload)
                response.raise_for_status()
                result = response.json()
                raw_response = result.get("response", "")
                
                logger.info(f"Raw Response: {raw_response[:200]}...")
                steps = self._safe_json_parse(raw_response, [])
                
                logger.info(f"Extracted {len(steps)} steps.")
                return steps
        except Exception as e:
            logger.error(f"Error in extract_process_steps_from_text: {str(e)}")
            raise e

    def _safe_json_parse(self, text: str, default: Any) -> Any:
        """Clean and parse JSON from LLM response, handling prefixes and markdown blocks."""
        if not text:
            return default
        
        # 1. Clean markdown code blocks
        clean_text = text.strip()
        if "```" in clean_text:
            import re
            blocks = re.findall(r'```(?:json)?\s*(.*?)```', clean_text, re.DOTALL)
            if blocks:
                clean_text = blocks[0].strip()
        
        # 2. Try direct parse
        try:
            return json.loads(clean_text)
        except json.JSONDecodeError:
            pass

        # 3. Robust extraction: Find the actual JSON array [ ... ]
        # Conversational models often add labels like "Step: [전공정]" before the JSON.
        # We need to find the start of the real JSON array.
        import re
        try:
            # Find the start of what looks like a JSON array
            # We look for the first '[' that is followed by ' {' or '{"'
            matches = list(re.finditer(r'\[\s*\{', clean_text))
            if matches:
                for match in matches:
                    start_idx = match.start()
                    # Find the corresponding last ']'
                    end_idx = clean_text.rfind(']')
                    if end_idx > start_idx:
                        candidate = clean_text[start_idx:end_idx+1]
                        try:
                            return json.loads(candidate)
                        except:
                            continue
        except Exception as e:
            logger.debug(f"Regex extraction failed: {e}")

        logger.warning(f"Failed to parse JSON. Raw snippet: {clean_text[:200]}...")
        return default

    async def generate_summary(self, comparison_data: str) -> str:
        """Generate a comparison summary report."""
        prompt = f"""당신은 반도체 수율 및 공정 최적화 전문가입니다. 
제공된 [공정 비교 데이터]를 분석하여 상세한 기술 보고서를 마크다운 형식으로 작성하십시오.
반드시 제공된 실제 데이터(장비, 수치)에 기반해야 하며, 데이터에 없는 정보는 언급하지 마십시오.

[공정 비교 데이터]
{comparison_data}

전문적이고 분석적인 어조로 한국어로 작성해 주세요."""
        
        logger.info(f"Generating summary report. Prompt length: {len(prompt)}")
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        async with httpx.AsyncClient(timeout=600.0) as client:
            response = await client.post(self.base_url, json=payload)
            response.raise_for_status()
            result = response.json()
            answer = result.get("response", "")
            logger.info(f"Summary report generated. Length: {len(answer)}")
            return answer

    async def answer_process_question(self, question: str, context: str) -> str:
        """Answer a question about the process using provided context."""
        prompt = f"""당신은 반도체 공정 분야의 AI 전문가입니다. 
아래 제공된 [공정 데이터]의 실제 수치(온도, 압력, 시간, 장비명 등)를 바탕으로 사용자의 질문에 답변하십시오.
데이터에 없는 내용에 대해서는 추측하지 말고 데이터에 기반하여 답변해 주세요.

[공정 데이터]
{context}

[사용자 질문]
{question}

질문에 대해 한국어로 전문적이고 친절하게 답변해 주세요."""

        logger.info(f"Answering question: {question}. Context length: {len(context)}")
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        async with httpx.AsyncClient(timeout=600.0) as client:
            response = await client.post(self.base_url, json=payload)
            response.raise_for_status()
            result = response.json()
            answer = result.get("response", "")
            logger.info(f"Answer generated. Length: {len(answer)}")
            return answer

ollama_service = OllamaService()
