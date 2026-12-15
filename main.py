"""
Tissue Intelligence Platform - Authentication & API Server
Role-based access: admin / employee
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional
import os

from models import SessionLocal, User, init_db, PulpPrice, EnergyPrice, ShippingRate, Competitor, Opportunity, DailyReport, Alert, ActivityLog

# Security config - in production, use environment variables
SECRET_KEY = os.getenv("SECRET_KEY", "tissue-intelligence-dev-key-change-in-production-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 8  # 8 hours

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

# ... existing code up to app definition ...

# Serve frontend static files
app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/")
async def serve_frontend():
    return FileResponse("index.html")

@app.get("/styles.css")
async def serve_css():
    return FileResponse("styles.css")

@app.get("/app.js")
async def serve_js():
    return FileResponse("app.js")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(User).filter(User.username == username).first()
    if user is None or not user.is_active:
        raise credentials_exception
    return user

def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

@app.on_event("startup")
def startup():
    init_db()
    # Create default admin if none exists
    db = SessionLocal()
    if not db.query(User).filter(User.username == "admin").first():
        admin = User(
            username="admin",
            email="admin@tissue-intelligence.local",
            hashed_password=get_password_hash("admin123"),
            full_name="Platform Administrator",
            role="admin"
        )
        db.add(admin)
        db.commit()
        print("Default admin created: username=admin, password=admin123")
    db.close()

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="User inactive")
    user.last_login = datetime.utcnow()
    db.commit()
    access_token = create_access_token(data={"sub": user.username, "role": user.role})
    # Log activity
    log = ActivityLog(user_id=user.id, action="login", details="Successful login")
    db.add(log)
    db.commit()
    return {"access_token": access_token, "token_type": "bearer", "role": user.role, "username": user.username}

@app.get("/me")
async def read_users_me(current_user: User = Depends(get_current_user)):
    return {
        "username": current_user.username,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "email": current_user.email
    }

@app.get("/health")
def health():
    return {"status": "healthy", "platform": "Tissue Intelligence", "version": "1.0.0"}

# Data endpoints (protected)
@app.get("/api/pulp-prices")
async def get_pulp_prices(skip: int = 0, limit: int = 100, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prices = db.query(PulpPrice).order_by(PulpPrice.quote_date.desc()).offset(skip).limit(limit).all()
    return prices

@app.get("/api/competitors")
async def get_competitors(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Competitor).all()

@app.get("/api/opportunities")
async def get_opportunities(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Opportunity).order_by(Opportunity.created_at.desc()).all()

@app.post("/api/opportunities")
async def create_opportunity(title: str, type: str, country: str, description: str, company: str = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    opp = Opportunity(title=title, type=type, country=country, description=description, company=company, created_by=current_user.id)
    db.add(opp)
    db.commit()
    db.refresh(opp)
    return opp

@app.get("/api/alerts")
async def get_alerts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Alert).order_by(Alert.created_at.desc()).limit(50).all()

@app.get("/api/reports")
async def get_reports(report_type: str = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(DailyReport)
    if report_type:
        query = query.filter(DailyReport.report_type == report_type)
    return query.order_by(DailyReport.report_date.desc()).limit(30).all()

@app.post("/api/upload-report")
async def upload_report(
    report_type: str,
    content: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Simple endpoint to upload a daily report text and store it.
    report_type: pulp, energy, shipping, tissue, ceo
    """
    from ingest import (
        ingest_pulp_report, ingest_energy_report, ingest_shipping_report,
        ingest_tissue_report, ingest_ceo_report
    )
    report_date = datetime.utcnow()
    if report_type == "pulp":
        result = ingest_pulp_report(db, content, report_date)
    elif report_type == "energy":
        result = ingest_energy_report(db, content, report_date)
    elif report_type == "shipping":
        result = ingest_shipping_report(db, content, report_date)
    elif report_type == "tissue":
        result = ingest_tissue_report(db, content, report_date)
    elif report_type == "ceo":
        result = ingest_ceo_report(db, content, report_date)
    else:
        raise HTTPException(status_code=400, detail="Invalid report type")
    return {"status": "success", "result": result}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)