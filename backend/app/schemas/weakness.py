from pydantic import BaseModel


class WeaknessItem(BaseModel):
    system: str
    discipline: str
    accuracy: float
    questions_attempted: int
    gap_score: float


class WeaknessAnalysis(BaseModel):
    weaknesses: list[WeaknessItem]
    overall_accuracy: float


class HeatmapCell(BaseModel):
    system: str
    discipline: str
    accuracy: float | None = None
    questions_attempted: int
    color: str  # hex color


class WeaknessHeatmap(BaseModel):
    systems: list[str]
    disciplines: list[str]
    cells: list[HeatmapCell]


class GenerateCardsResult(BaseModel):
    cards_created: int
    cards: list[dict]
