@echo off
cd /d "%~dp0.."
docker compose -f docker-compose.servidor.yml --env-file .env.servidor exec -T respaldo python -m scripts.respaldo --una-vez
pause
