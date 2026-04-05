@echo off
REM --- Django Project Start Script (Windows) ---

REM 1. Activate the existing virtual environment
echo Activating virtual environment...
call .env\Scripts\activate

REM 2. Install/update dependencies (optional, but good practice)
echo Installing/updating Python dependencies...
pip install -r requirements.txt

REM 3. Apply database migrations
echo Applying database migrations...
python manage.py migrate

REM 4. Start the Django server
echo Starting Django server at http://127.0.0.1:8000/
python manage.py runserver 127.0.0.1:8000

REM Keep the window open after the server is closed
pause