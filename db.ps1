# db.ps1 - Database Access Script
Write-Host "Connecting to PostgreSQL database..." -ForegroundColor Green
docker exec -it geospatial_postgres psql -U postgres -d geospatial_db