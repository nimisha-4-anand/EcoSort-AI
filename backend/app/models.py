from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class WasteCategory(Base):
    __tablename__ = "waste_categories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(40), unique=True)
    description: Mapped[str] = mapped_column(Text)
    bin_name: Mapped[str] = mapped_column(String(80))
    disposal_instruction: Mapped[str] = mapped_column(Text)
    environmental_impact: Mapped[str] = mapped_column(Text)


class WasteItem(Base):
    __tablename__ = "waste_items"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    aliases: Mapped[str] = mapped_column(Text, default="")
    category_id: Mapped[int] = mapped_column(ForeignKey("waste_categories.id"))
    recyclable: Mapped[bool] = mapped_column(Boolean, default=False)
    preparation: Mapped[str] = mapped_column(Text, default="")
    precautions: Mapped[str] = mapped_column(Text, default="")
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    category: Mapped[WasteCategory] = relationship()


class ClassificationHistory(Base):
    __tablename__ = "classification_history"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    waste_item: Mapped[str] = mapped_column(String(120))
    category: Mapped[str] = mapped_column(String(40))
    bin_name: Mapped[str] = mapped_column(String(80))
    recyclable: Mapped[bool] = mapped_column(Boolean)
    confidence: Mapped[float] = mapped_column(Float)
    result_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class InteractionLog(Base):
    __tablename__ = "interaction_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    query: Mapped[str] = mapped_column(Text)
    selected_tool: Mapped[str] = mapped_column(String(80))
    parameters_json: Mapped[str] = mapped_column(Text)
    authorization_status: Mapped[str] = mapped_column(String(30))
    attempts: Mapped[int] = mapped_column(Integer, default=1)
    error_category: Mapped[str | None] = mapped_column(String(40), nullable=True)
    status: Mapped[str] = mapped_column(String(30))
    tool_output: Mapped[str] = mapped_column(Text)
    final_response: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ToolExecutionLog(Base):
    __tablename__ = "tool_execution_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tool_name: Mapped[str] = mapped_column(String(80))
    parameters_json: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30))
    attempts: Mapped[int] = mapped_column(Integer, default=1)
    fallback_used: Mapped[bool] = mapped_column(Boolean, default=False)
    error_category: Mapped[str | None] = mapped_column(String(40), nullable=True)
    output_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RecyclingInformation(Base):
    __tablename__ = "recycling_information"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    material: Mapped[str] = mapped_column(String(120), unique=True)
    recyclable: Mapped[bool] = mapped_column(Boolean)
    category: Mapped[str] = mapped_column(String(40))
    preparation: Mapped[str] = mapped_column(Text)
    action: Mapped[str] = mapped_column(Text)
    precautions: Mapped[str] = mapped_column(Text)

