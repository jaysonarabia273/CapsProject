@echo off
echo Creating MySQL database...
python manage.py makemigrations
python manage.py migrate
echo Database setup complete!
pause
