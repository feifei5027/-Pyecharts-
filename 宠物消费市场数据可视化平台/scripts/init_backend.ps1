$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..\\backend")

python -m pip install -r requirements.txt

python manage.py makemigrations api
python manage.py migrate

python manage.py seed_sample
python manage.py runserver 0.0.0.0:8000

