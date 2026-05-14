from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models.watchlist import Watchlist, PriceHistory
from ..services.flight_service import fetch_flight_price
from ..services.alert_service import send_email_alert

def check_all_watchlists():
    db: Session = SessionLocal()
    try:
        for w in db.query(Watchlist).filter(Watchlist.is_active == True).all():
            price = fetch_flight_price(w.origin, w.destination, w.departure_date, w.return_date)
            db.add(PriceHistory(watchlist_id=w.id, price=price))
            db.commit()

            if price <= w.target_price:
                send_email_alert(
                    w.email,
                    f"Flight Alert: ${price}",
                    f"{w.origin} -> {w.destination} is now ${price} (target ${w.target_price})."
                )
    finally:
        db.close()
