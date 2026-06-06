@echo off
echo Starting SpriteGen services...

:: Start Redis
start "Redis" cmd /k "redis-server"

:: Start frontend
cd frontend
call npm install --silent
start "Frontend" cmd /k "npm run dev"
cd ..

echo.
echo -------------------------------------------------------
echo  Run these manually in your terminal / PyCharm:
echo.
echo  API:     uvicorn api.main:app --reload --port 8000
echo  Worker:  celery -A api.tasks.celery_app worker --loglevel=info --pool=solo
echo.
echo  Frontend: http://localhost:5173
echo  API docs: http://localhost:8000/docs
echo -------------------------------------------------------
