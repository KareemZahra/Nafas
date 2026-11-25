# Nafas Platform

Backend setup (Windows):

1. cd backend
2. python -m venv venv
3. venv\Scripts\activate
4. pip install -r requirements.txt
5. Create a local PostgreSQL database named nafas_db
6. copy .env.example .env, then set your own DB password inside .env
7. python manage.py migrate
8. python manage.py createsuperuser
9. python manage.py runserver

Check: http://127.0.0.1:8000/api/health/