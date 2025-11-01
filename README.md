# 📚 Flashcards Application

A full-stack Quizlet-like flashcard application with Django REST API backend and React frontend.

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- Node.js 16+
- PostgreSQL 14+

### Backend Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up PostgreSQL:**
```bash
# Create database and user
createdb flashcards_db
psql flashcards_db -c "CREATE USER flashcards_user WITH PASSWORD 'flashcards_password_123';"
psql flashcards_db -c "GRANT ALL PRIVILEGES ON DATABASE flashcards_db TO flashcards_user;"
```

3. **Run migrations:**
```bash
python manage.py migrate
```

4. **Create test user:**
```bash
python create_test_user.py
```

5. **Start Django server:**
```bash
python manage.py runserver
```

Backend will run at: http://localhost:8000

### Frontend Setup

1. **Install dependencies:**
```bash
cd frontend
npm install
```

2. **Start React app:**
```bash
npm start
```

Frontend will open at: http://localhost:3000

## 🔐 Test Credentials

```
Username: admin
Password: admin123
```

## 📖 Features

### ✅ Backend (Django REST API)
- **Authentication:** JWT with access + refresh tokens
- **Clean Architecture:** Repository → Service → API layers
- **Models:**
  - Deck (flashcard collections)
  - Card (individual flashcards)
  - CardSide (multi-sided cards: front, back, example, hint, etc.)
  - StudySession (study attempts tracking)
  - StudyAnswer (answers with quality ratings for spaced repetition)
- **API Endpoints:** 20+ REST endpoints
- **Admin Interface:** Full Django admin panel
- **Database:** PostgreSQL with proper indexes
- **Docker Support:** docker-compose configuration

### ✅ Frontend (React)
- **Authentication:** JWT login with auto-refresh
- **Protected Routes:** React Router with authentication guards
- **Pages:**
  - Login
  - Deck List (view, create, delete decks)
  - Study Session (flashcard study with quality ratings)
- **API Integration:** Axios-based service layer
- **Responsive Design:** Custom CSS styling
- **State Management:** React Context for authentication

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│           React Frontend (Port 3000)        │
│  ┌────────────┐  ┌──────────────────────┐  │
│  │   Pages    │  │  Components/Context  │  │
│  └─────┬──────┘  └──────────┬───────────┘  │
│        │                    │               │
│  ┌─────▼────────────────────▼───────────┐  │
│  │         Services (API Layer)         │  │
│  │  auth, deck, card, study services    │  │
│  └─────────────────┬────────────────────┘  │
└────────────────────┼────────────────────────┘
                     │ HTTP + JWT
┌────────────────────▼────────────────────────┐
│     Django REST API Backend (Port 8000)     │
│  ┌──────────────────────────────────────┐  │
│  │     API Layer (ViewSets)             │  │
│  │  ┌─────────────────────────────────┐ │  │
│  │  │  Service Layer (Business Logic) │ │  │
│  │  │ ┌─────────────────────────────┐ │ │  │
│  │  │ │ Repository Layer (DB Access)│ │ │  │
│  │  │ └──────────┬──────────────────┘ │ │  │
│  │  └────────────┼────────────────────┘ │  │
│  └───────────────┼──────────────────────┘  │
│  ┌───────────────▼──────────────────────┐  │
│  │         Models (ORM)                 │  │
│  └────────────────┬─────────────────────┘  │
└───────────────────┼─────────────────────────┘
                    │
┌───────────────────▼─────────────────────────┐
│         PostgreSQL Database                 │
└─────────────────────────────────────────────┘
```

## 📁 Project Structure

```
flashcards-application/
├── backend/                  # Django project config
│   ├── settings.py          # Configuration (PostgreSQL, JWT, CORS)
│   └── urls.py              # Main URL routing
│
├── cards/                    # Main Django app
│   ├── models.py            # Data models (5 models)
│   ├── admin.py             # Admin interface
│   ├── repositories/        # Database queries
│   │   ├── deck_repository.py
│   │   ├── card_repository.py
│   │   └── study_repository.py
│   ├── services/            # Business logic
│   │   ├── deck_service.py
│   │   ├── card_service.py
│   │   └── study_service.py
│   └── api/                 # REST API
│       ├── serializers.py   # DTOs
│       ├── views.py         # ViewSets (controllers)
│       └── urls.py          # API routing
│
├── frontend/                 # React application
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── contexts/        # React Context (Auth)
│   │   ├── pages/           # Page components
│   │   ├── services/        # API integration
│   │   └── App.js           # Main app
│   ├── package.json
│   └── SETUP.md            # Frontend setup guide
│
├── requirements.txt         # Python dependencies
├── docker-compose.yml       # Docker configuration
├── test_api.sh             # API testing script
└── API_DOCUMENTATION.md    # Complete API reference
```

## 🧪 Testing

### Test Backend API
```bash
./test_api.sh
```

### Django Admin
Visit: http://localhost:8000/admin/
- Username: admin
- Password: admin123

### API Documentation
See [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) for complete API reference.

## 🐳 Docker Deployment

```bash
# Start PostgreSQL only
docker compose up -d db

# Start full stack
docker compose up -d
```

## 📊 Statistics

- **Backend:** ~2,700 lines of Python code
- **Frontend:** ~2,000 lines of JavaScript/JSX/CSS
- **Total:** ~4,700 lines of production code
- **Endpoints:** 20+ REST API endpoints
- **Models:** 5 Django models
- **Components:** 3 main React pages + services

## 🛠️ Technologies

### Backend
- Django 6.0
- Django REST Framework 3.16
- SimpleJWT 5.5
- PostgreSQL 14+
- Python 3.13

### Frontend
- React 19.2
- React Router DOM 6.20
- Axios 1.6
- Create React App 5.0

## 📝 Next Features

- [ ] Deck details page with card management
- [ ] Add/Edit/Delete cards
- [ ] Public deck browsing and cloning
- [ ] User registration
- [ ] Statistics dashboard
- [ ] Quiz mode (multiple choice)
- [ ] Import/Export decks (JSON)
- [ ] Spaced repetition algorithm
- [ ] Mobile responsive design
- [ ] Dark mode

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feat/feature-name`
2. Make changes
3. Commit: `git commit -m "feat: add feature"`
4. Merge to dev: `git merge feat/feature-name`

## 📄 License

MIT License - feel free to use for learning!

## 🙏 Acknowledgments

Built as a learning project to demonstrate:
- Clean architecture in Django
- Full-stack development with Django + React
- JWT authentication
- RESTful API design
- Modern frontend development
