from funseek.parsing.parser import FunctionInfo
from funseek.retrieval.types import ScoredFunction
from dataclasses import dataclass

@dataclass
class Fuser:
    """
    Fuse the BM25, vector and structural rankings with Reciprocal Rank Fusion (RRF).
    Each function gets a score equal to the sum of weight * (1 / (k + rank)) over
    the retrievers that retrieved it. The weight of each retriever can be set to suit
    the codebase. For example, in a codebase with many functions or methods sharing
    the same name, the structural retriever can introduce a lot of noise, so its
    weight should be decreased.
    """
    bm25_weight: float
    vector_weight: float
    structural_weight: float
    k: int = 60

    def fuse(
            self,
            bm25_results: list[ScoredFunction],
            vector_results: list[ScoredFunction],
            structural_results: list[ScoredFunction],
    ) -> list[ScoredFunction]:
        scores: dict[tuple[str, str, int], float] = {}
        function_map: dict[tuple[str, str, int], FunctionInfo] = {}

        self._accumulate_scores(results=bm25_results, scores=scores, function_map=function_map, weight=self.bm25_weight)
        self._accumulate_scores(results=vector_results, scores=scores, function_map=function_map, weight=self.vector_weight)
        self._accumulate_scores(results=structural_results, scores=scores, function_map=function_map, weight=self.structural_weight)

        sorted_keys = sorted(scores.keys(), key=lambda key: scores[key], reverse=True)

        return [
            ScoredFunction(function=function_map[key], score=scores[key], rank=rank, retriever="fused")
            for rank, key in enumerate(sorted_keys, start=1)
        ]

    def _accumulate_scores(
            self,
            results: list[ScoredFunction],
            scores: dict[tuple[str, str, int], float],
            function_map: dict[tuple[str, str, int], FunctionInfo],
            weight: float = 1.0,
    ) -> None:
        for result in results:
            key = ( result.function.file.as_posix() ,result.function.name, result.function.line)
            scores[key] = scores.get(key, 0) + (weight * (1 / (self.k + result.rank)))
            if key not in function_map:
                function_map[key] = result.function

