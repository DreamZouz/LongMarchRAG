import json
import random
from pathlib import Path
from typing import List, Dict, Any, Optional


class QuestionBank:
    """题库管理"""

    def __init__(self, bank_path: str):
        self.bank_path = Path(bank_path)
        self.questions: List[Dict[str, Any]] = []
        self.load()

    def load(self):
        """加载题库"""
        with open(self.bank_path, 'r', encoding='utf-8') as f:
            self.questions = json.load(f)

    def get_random_objective(self, count: int = 10, stage: Optional[str] = None) -> List[Dict[str, Any]]:
        """随机获取客观题（选择题+填空题+判断题）"""
        pool = [q for q in self.questions if q["type"] in ("choice", "fill", "truefalse")]
        if stage:
            pool = [q for q in pool if q.get("stage") == stage]
        random.shuffle(pool)
        return pool[:count]

    def get_random_essay(self, count: int = 5) -> List[Dict[str, Any]]:
        """随机获取简答题"""
        pool = [q for q in self.questions if q["type"] == "essay"]
        random.shuffle(pool)
        return pool[:count]

    def get_random_by_type(self, qtype: str, count: int = 5) -> List[Dict[str, Any]]:
        """按题型随机抽题"""
        pool = [q for q in self.questions if q["type"] == qtype]
        random.shuffle(pool)
        return pool[:count]

    def get_all_types(self) -> List[str]:
        """获取所有题型"""
        return list(set(q["type"] for q in self.questions))
