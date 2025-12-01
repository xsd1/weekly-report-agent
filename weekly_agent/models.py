from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Literal, Optional


WorkItemType = Literal["code", "task", "doc", "incident", "research"]


@dataclass
class WorkItem:
    id: str
    title: str
    summary: str
    type: WorkItemType
    project: str
    owner: Optional[str] = None
    date: Optional[datetime] = None
    source: str = ""
    link: Optional[str] = None
    impact_level: Literal["low", "medium", "high"] = "medium"


@dataclass
class WeeklyContext:
    start_date: datetime
    end_date: datetime
    items: List[WorkItem] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)


