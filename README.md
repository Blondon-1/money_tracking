# Fintech Project

Personal Financial Behavior Analysis System with a premium application UI (inspired by the FT Premium specifications).

## Setup Instructions

### 1. Backend (Django)
Navigate to the `backend` folder:
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
cd fintech_backend
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

### 2. Frontend (Next.js)
In a separate terminal, navigate to the `frontend` folder:
```bash
cd frontend
npm install
npm run dev
```

Visit the application at `http://localhost:3000`.

## Features
- Glassmorphic UI with micro-interactions.
- Add and View Transactions.
- Automatic backend categorization and rule-based advice generation.
