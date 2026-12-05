@echo off
cd /d "%~dp0.."
docker compose -f docker-compose.servidor.yml --env-file .env.servidor up -d
pause
