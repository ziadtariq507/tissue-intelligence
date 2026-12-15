# Tissue Intelligence – Database & Authentication Stage

## Overview
Persistent SQLite database + FastAPI backend with role-based authentication (Administrator / Employee).

## Default Credentials
- **Username**: admin  
- **Password**: admin123  
(Change immediately in production)

## Running the Backend
```bash
cd backend
pip install -r requirements.txt
python main.py
```
API available at http://localhost:8000  
Docs at http://localhost:8000/docs

## Database Tables
- users (with roles)
- pulp_prices, energy_prices, shipping_rates
- competitors
- opportunities (business development)
- daily_reports
- alerts
- activity_logs

## Security Notes
- Passwords hashed with bcrypt
- JWT tokens (8-hour expiry)
- Admin-only endpoints protected
- SECRET_KEY should be set via environment variable in production
- CORS currently open for development

## Next Steps
- Connect frontend login form to /token endpoint
- Build data ingestion scripts that populate tables from daily automated reports
- Add user management UI for admins
- Implement alert generation rules
- Add data export and historical comparison endpoints
