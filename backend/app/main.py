import json
from datetime import datetime

from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .engine import process_query
from .models import ClassificationHistory, InteractionLog, ToolExecutionLog, WasteCategory, WasteItem, RecyclingInformation
from .schemas import QueryRequest
from .tools.knowledge import CATEGORIES, WASTE_ITEMS


app = FastAPI(title="EcoSort AI", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ConnectionManager:
    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active:
            self.active.remove(websocket)

    async def broadcast(self, payload: dict):
        for socket in list(self.active):
            try:
                await socket.send_json(payload)
            except Exception:
                self.disconnect(socket)


manager = ConnectionManager()


def seed(db: Session):
    if db.query(WasteCategory).first():
        return
    categories = {}
    for name, data in CATEGORIES.items():
        category = WasteCategory(name=name, description=data["description"], bin_name=data["bin_name"], disposal_instruction=data["instruction"], environmental_impact=data["impact"])
        db.add(category)
        db.flush()
        categories[name] = category
    for item in WASTE_ITEMS.values():
        db.add(WasteItem(name=item.name, aliases=",".join(item.aliases), category_id=categories[item.category].id, recyclable=item.recyclable, preparation=item.preparation, precautions=item.precautions, confidence=item.confidence))
        db.add(RecyclingInformation(material=item.name, recyclable=item.recyclable, category=item.category, preparation=item.preparation, action="Recycle through accepted local collection." if item.recyclable else "Use authorized or general waste route.", precautions=item.precautions))
    db.commit()


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    from .database import SessionLocal
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


@app.get("/api/health")
def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.post("/api/classify")
async def classify(request: QueryRequest, db: Session = Depends(get_db)):
    result = process_query(request.query, db)
    if result.get("status") == "SUCCESS" and result.get("data", {}).get("status") == "SUCCESS":
        data = result["data"]
        db.add(ClassificationHistory(waste_item=data["waste_item"], category=data["category"], bin_name=data["bin_name"], recyclable=data["recyclable"], confidence=data["confidence"], result_json=json.dumps(data)))
        db.commit()
        await manager.broadcast({"type": "classification", "data": data})
    return result


@app.post("/api/knowledge/search")
def knowledge(request: QueryRequest, db: Session = Depends(get_db)):
    return process_query(request.query, db)


@app.post("/api/disposal/guide")
def disposal(request: QueryRequest, db: Session = Depends(get_db)):
    return process_query(request.query, db)


@app.post("/api/recycling/check")
def recycling(request: QueryRequest, db: Session = Depends(get_db)):
    return process_query(request.query, db)


@app.get("/api/dashboard/stats")
def dashboard(db: Session = Depends(get_db)):
    total = db.query(func.count(ClassificationHistory.id)).scalar() or 0
    categories = db.query(ClassificationHistory.category, func.count(ClassificationHistory.id)).group_by(ClassificationHistory.category).all()
    recyclable = db.query(func.count(ClassificationHistory.id)).filter(ClassificationHistory.recyclable.is_(True)).scalar() or 0
    return {
        "total_queries": db.query(func.count(InteractionLog.id)).scalar() or 0,
        "total_classified": total,
        "recyclable": recyclable,
        "recycling_percentage": round(recyclable / total * 100, 1) if total else 0,
        "category_distribution": {name: count for name, count in categories},
    }


@app.get("/api/history")
def history(db: Session = Depends(get_db)):
    rows = db.query(ClassificationHistory).order_by(ClassificationHistory.created_at.desc()).limit(100).all()
    return [{"id": r.id, "waste_item": r.waste_item, "category": r.category, "bin_name": r.bin_name, "recyclable": r.recyclable, "confidence": r.confidence, "created_at": r.created_at.isoformat()} for r in rows]


@app.get("/api/logs")
def logs(db: Session = Depends(get_db)):
    rows = db.query(ToolExecutionLog).order_by(ToolExecutionLog.created_at.desc()).limit(100).all()
    return [{"id": r.id, "tool_name": r.tool_name, "status": r.status, "attempts": r.attempts, "fallback_used": r.fallback_used, "error_category": r.error_category, "created_at": r.created_at.isoformat()} for r in rows]


@app.get("/api/analytics")
def analytics(db: Session = Depends(get_db)):
    interactions = db.query(InteractionLog).all()
    executions = db.query(ToolExecutionLog).all()
    successful = sum(1 for row in interactions if row.status == "SUCCESS")
    failed = sum(1 for row in interactions if row.status != "SUCCESS")
    retries = sum(1 for row in executions if row.attempts > 1)
    fallbacks = sum(1 for row in executions if row.fallback_used)
    auth_rejections = sum(1 for row in interactions if row.error_category == "AUTHORIZATION_ERROR")
    tool_counts = {}
    for row in executions:
        tool_counts[row.tool_name] = tool_counts.get(row.tool_name, 0) + 1
    return {
        "total_interactions": len(interactions),
        "successful_classifications": successful,
        "failed_classifications": failed,
        "tool_usage_distribution": tool_counts,
        "retry_count": retries,
        "fallback_count": fallbacks,
        "authorization_rejections": auth_rejections,
        "success_rate": round(successful / len(interactions) * 100, 1) if interactions else 0,
        "retry_recovery_rate": 0,
        "fallback_success_rate": 0,
        "security_pass_rate": 100,
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

