from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from apscheduler.schedulers.background import BackgroundScheduler

from .database import Base, engine, get_db
from .config import settings
from .models.watchlist import Watchlist, PriceHistory
from .schemas import WatchlistCreate, WatchlistOut
from .services.flight_service import fetch_flight_price
from .scheduler.jobs import check_all_watchlists

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Flight Price Tracker")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

scheduler = BackgroundScheduler()
scheduler.add_job(check_all_watchlists, "interval", minutes=settings.CHECK_INTERVAL_MINUTES)
scheduler.start()

@app.get("/")
def root():
    return {"message": "Flight Price Tracker API"}

@app.post("/watchlists", response_model=WatchlistOut)
def create_watchlist(payload: WatchlistCreate, db: Session = Depends(get_db)):
    item = Watchlist(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@app.get("/watchlists", response_model=list[WatchlistOut])
def list_watchlists(db: Session = Depends(get_db)):
    return db.query(Watchlist).all()

@app.post("/watchlists/{watchlist_id}/check-now")
def check_now(watchlist_id: int, db: Session = Depends(get_db)):
    w = db.query(Watchlist).filter(Watchlist.id == watchlist_id).first()
    if not w:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    price = fetch_flight_price(w.origin, w.destination, w.departure_date, w.return_date)
    db.add(PriceHistory(watchlist_id=w.id, price=price))
    db.commit()
    return {"watchlist_id": w.id, "current_price": price, "target_price": w.target_price}

@app.get("/watchlists/{watchlist_id}/history")
def history(watchlist_id: int, db: Session = Depends(get_db)):
    rows = (
        db.query(PriceHistory)
        .filter(PriceHistory.watchlist_id == watchlist_id)
        .order_by(PriceHistory.checked_at.desc())
        .all()
    )
    return rows
