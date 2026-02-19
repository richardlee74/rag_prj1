import json
from typing import List, Dict, Any
from app.schemas.process import ProcessData, ProcessStep
from app.services.ollama_service import ollama_service

class ComparisonEngine:
    async def compare_factories(self, data_a: ProcessData, data_b: ProcessData) -> Dict[str, Any]:
        """
        Compare two factories' processes using semantic matching.
        """
        prompt = self._build_comparison_prompt(data_a, data_b)
        
        # We use LLM to perform semantic matching and diffing
        # because semiconductor terms can vary (e.g., 'Clean' vs 'Wash')
        comparison_result_raw = await ollama_service.generate_summary(prompt)
        
        # In a real scenario, we might want to structured JSON back
        # For now, let's assume the LLM provides a structured analysis
        return {
            "factory_a": data_a.factory,
            "factory_b": data_b.factory,
            "comparison_summary": comparison_result_raw,
            "steps_comparison": self._perform_manual_diff(data_a.process_steps, data_b.process_steps)
        }

    def _build_comparison_prompt(self, data_a: ProcessData, data_b: ProcessData) -> str:
        return f"""
다음은 두 반도체 공장(A, B)의 공정 데이터입니다.
의미적으로 동일한 공정 단계를 매칭하고, 각 단계에서의 장비 및 조건 차이를 분석하십시오.

[공장 A: {data_a.factory}]
{json.dumps([s.model_dump() for s in data_a.process_steps], indent=2, ensure_ascii=False)}

[공장 B: {data_b.factory}]
{json.dumps([s.model_dump() for s in data_b.process_steps], indent=2, ensure_ascii=False)}

분석 결과는 다음 형식을 포함해야 합니다:
1. 공정 순서 차이 요약
2. 동일 공정 내 파라미터(온도, 압력 등) 상세 비교표
3. 누락된 공정 또는 추가된 공정 식별
"""

    def _perform_manual_diff(self, steps_a: List[ProcessStep], steps_b: List[ProcessStep]) -> List[Dict[str, Any]]:
        """
        A simple heuristic diff (can be replaced by more advanced vector-based matching if needed).
        """
        diff = []
        max_len = max(len(steps_a), len(steps_b))
        
        for i in range(max_len):
            step_a = steps_a[i] if i < len(steps_a) else None
            step_b = steps_b[i] if i < len(steps_b) else None
            
            comparison = {
                "step_index": i + 1,
                "factory_a": step_a.model_dump() if step_a else None,
                "factory_b": step_b.model_dump() if step_b else None,
                "is_match": self._is_semantic_match(step_a, step_b)
            }
            diff.append(comparison)
        return diff

    def _is_semantic_match(self, step_a: ProcessStep, step_b: ProcessStep) -> bool:
        if not step_a or not step_b:
            return False
        # Simple name-based matching for skeleton; 
        # real version would use embeddings or LLM check.
        return step_a.name.lower() in step_b.name.lower() or step_b.name.lower() in step_a.name.lower()

comparison_engine = ComparisonEngine()
