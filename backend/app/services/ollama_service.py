import httpx
import json
import base64
from typing import Dict, Any, List

class OllamaService:
    def __init__(self, base_url: str = "http://127.0.0.1:11434"):
        self.base_url = f"{base_url}/api/generate"
        self.model = "qwen3-vl:4b" 
        print(f"OllamaService initialized with model: {self.model}, url: {self.base_url}")

    async def analyze_process_image(self, image_path: str, prompt: str) -> Dict[str, Any]:
        """Analyze process flowchart or table image using Qwen-VL via Ollama."""
        try:
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")

            payload = {
                "model": self.model,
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
            prompt = f"""반도체 공정 작업지도서 텍스트에서 공정 순서, 장비, 조건을 추출하여 JSON 리스트로 반환하라.
            텍스트: {text[:4000]}
            
            형식: [{{"id": "Step_01", "name": "...", "tool": "...", "params": {{"temp": "...", "pressure": "..."}}}}]"""
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            }

            print(f"Sending request to Ollama (Text): {self.base_url}")
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(self.base_url, json=payload)
                if response.status_code != 200:
                    print(f"Ollama Error Response: {response.text}")
                response.raise_for_status()
                result = response.json()
                raw_response = result.get("response", "[]")
                return self._safe_json_parse(raw_response, [])
        except Exception as e:
            print(f"Error in extract_process_steps_from_text: {str(e)}")
            raise e

    def _safe_json_parse(self, text: str, default: Any) -> Any:
        """Clean and parse JSON from LLM response, handling markdown blocks."""
        if not text:
            return default
        
        # Remove potential markdown code blocks
        clean_text = text.strip()
        if clean_text.startswith("```"):
            lines = clean_text.splitlines()
            if lines[0].startswith("```json"):
                clean_text = "\n".join(lines[1:-1])
            elif lines[0].startswith("```"):
                clean_text = "\n".join(lines[1:-1])
        
        try:
            return json.loads(clean_text)
        except json.JSONDecodeError:
            # Try to find something that looks like JSON if direct parsing fails
            import re
            json_match = re.search(r'(\{.*\}|\[.*\])', clean_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group(0))
                except:
                    pass
            print(f"Failed to parse JSON: {clean_text}")
            return default

    async def generate_summary(self, comparison_data: str) -> str:
        """Generate a comparison summary report."""
        prompt = f"다음은 두 반도체 공정 간의 차이점 데이터입니다. 주요 차이점을 요약하여 마크다운 형식으로 보고서를 작성해줘:\n\n{comparison_data}"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.post(self.base_url, json=payload)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "")

ollama_service = OllamaService()
