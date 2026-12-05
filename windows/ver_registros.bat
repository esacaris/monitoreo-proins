@echo off
cd /d "%~dp0.."
docker compose -f docker-compose.servidor.yml --env-file .env.servidor logs --tail 100 backend respaldo
pause
