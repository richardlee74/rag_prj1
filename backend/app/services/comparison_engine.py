import json
import logging
from typing import List, Dict, Any
from app.schemas.process import ProcessData, ProcessStep
from app.services.ollama_service import ollama_service

logger = logging.getLogger(__name__)

class ComparisonEngine:
    async def compare_factories(self, data_a: ProcessData, data_b: ProcessData) -> Dict[str, Any]:
        """
        Compare two factories' processes using semantic matching.
        """
        prompt = self._build_comparison_prompt(data_a, data_b)
        print(f"Comparison report prompt generated. Length: {len(prompt)}")
        print(f"Sample data from prompt: {prompt[:300]}...")
        
        # We use LLM to perform semantic matching and diffing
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
        def format_steps(steps: List[ProcessStep]):
            return "\n".join([f"- {s.name}: 장비({s.tool}), 조건({s.params})" for s in steps]) if steps else "데이터 없음"

        return f"""
다음은 두 반도체 공장(A, B)의 실제 공정 데이터입니다.
제공된 데이터를 정밀하게 비교하여 공정 차이점 리포트를 작성하십시오. **절대 가공의 데이터를 사용하지 말고 제공된 수치와 장비명만 사용하십시오.**

[공장 A: {data_a.factory}]
{format_steps(data_a.process_steps)}

[공장 B: {data_b.factory}]
{format_steps(data_b.process_steps)}

보고서는 다음 형식을 포함해야 합니다:
1. **공정 순서 차이 요약**: 추가되거나 누락된 단계 식별
2. **동일 공정 내 파라미터 비교**: 온도, 압력, 시간 등 수치 중심의 상세 비교
3. **종합 결론**: 두 공정의 특성 차이 요약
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
