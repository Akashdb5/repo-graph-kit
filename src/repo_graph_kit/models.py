from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class GraphNode:
    id: str
    type: str
    name: str
    file: str | None = None
    line: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "name": self.name,
            "file": self.file,
            "line": self.line,
            "metadata": self.metadata,
        }


@dataclass(frozen=True)
class GraphEdge:
    source: str
    target: str
    type: str
    file: str | None = None
    line: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "target": self.target,
            "type": self.type,
            "file": self.file,
            "line": self.line,
            "metadata": self.metadata,
        }
