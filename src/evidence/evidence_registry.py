"""
GenAR Evidence Registry Module
Defines atomic evidence items and the evidence registry for storing, querying,
and tracking facts derived from deterministic data analysis.
"""

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional
import json


@dataclass
class EvidenceItem:
    """Atomic unit of evidence derived from deterministic analysis."""
    id: str
    category: str
    metric_name: str
    value: Any
    unit: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    section_target: str = "global"
    source_ref: str = "deterministic_analysis_engine"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EvidenceItem":
        return cls(**data)


class EvidenceRegistry:
    """Registry to store and query evidence items."""

    def __init__(self):
        self._items: Dict[str, EvidenceItem] = {}

    def register(self, item: EvidenceItem) -> None:
        """Register an evidence item."""
        if item.id in self._items:
            raise ValueError(f"Evidence item with ID '{item.id}' already exists.")
        self._items[item.id] = item

    def register_many(self, items: List[EvidenceItem]) -> None:
        """Register multiple evidence items."""
        for item in items:
            self.register(item)

    def get(self, item_id: str) -> Optional[EvidenceItem]:
        """Retrieve evidence item by ID."""
        return self._items.get(item_id)

    def get_all(self) -> List[EvidenceItem]:
        """Retrieve all evidence items."""
        return list(self._items.values())

    def get_by_section(self, section_name: str) -> List[EvidenceItem]:
        """Get evidence items matching target section or marked 'global'."""
        section_clean = section_name.lower().strip()
        return [
            item for item in self._items.values()
            if item.section_target.lower() == section_clean or item.section_target.lower() == "global"
        ]

    def get_by_category(self, category: str) -> List[EvidenceItem]:
        """Get evidence items matching category."""
        cat_clean = category.lower().strip()
        return [
            item for item in self._items.values()
            if item.category.lower() == cat_clean
        ]

    def to_dict(self) -> Dict[str, Any]:
        return {item_id: item.to_dict() for item_id, item in self._items.items()}

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EvidenceRegistry":
        registry = cls()
        for item_dict in data.values():
            registry.register(EvidenceItem.from_dict(item_dict))
        return registry
