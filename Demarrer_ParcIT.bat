@echo off
cd /d F:\gestion-parc-it
call .venv\Scripts\activate.bat
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8000/"
python manage.py runserver --noreload
