# 📚 Flashcards API Documentation

## 🚀 Quick Start

**Server:** http://localhost:8000
**Username:** admin
**Password:** admin123

---

## 🔐 Authentication

All endpoints (except login) require JWT authentication.

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

**Response:**
```json
{
  "access": "eyJhbGc...",
  "refresh": "eyJhbGc..."
}
```

### Use Token in Requests
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://localhost:8000/api/decks/
```

---

## 📦 Deck Endpoints

### List User's Decks
```bash
GET /api/decks/
```

### Create Deck
```bash
POST /api/decks/
{
  "name": "Spanish Vocabulary",
  "description": "Common Spanish words",
  "is_public": false
}
```

### Get Deck Details (with cards)
```bash
GET /api/decks/{id}/
```

### Update Deck
```bash
PATCH /api/decks/{id}/
{
  "name": "Updated Name",
  "is_public": true
}
```

### Delete Deck
```bash
DELETE /api/decks/{id}/
```

### List Public Decks
```bash
GET /api/decks/public/
```

### Clone Deck
```bash
POST /api/decks/{id}/clone/
```

### Search Decks
```bash
GET /api/decks/search/?q=spanish
```

---

## 🎴 Card Endpoints

### List Cards in Deck
```bash
GET /api/cards/?deck_id=1
```

### Create Card with Sides
```bash
POST /api/cards/
{
  "deck_id": 1,
  "position": 0,
  "sides": [
    {"side_type": "front", "content": "Hello"},
    {"side_type": "back", "content": "Hola"},
    {"side_type": "example", "content": "Hello, how are you?"}
  ]
}
```

**Side Types:**
- `front` - Front of card (required)
- `back` - Back of card (required)
- `example` - Example usage
- `hint` - Hint
- `pronunciation` - Pronunciation guide
- `extra` - Additional information

### Get Card Details
```bash
GET /api/cards/{id}/
```

### Update Card Sides
```bash
PUT /api/cards/{id}/
{
  "sides": [
    {"side_type": "front", "content": "Updated front"},
    {"side_type": "back", "content": "Updated back"}
  ]
}
```

### Delete Card
```bash
DELETE /api/cards/{id}/
```

### Reorder Cards
```bash
POST /api/cards/reorder/
{
  "deck_id": 1,
  "card_ids": [3, 1, 2]
}
```

---

## 📖 Study Session Endpoints

### List Study Sessions
```bash
GET /api/study-sessions/
```

### Start Study Session
```bash
POST /api/study-sessions/
{
  "deck_id": 1,
  "mode": "flashcard"
}
```

**Modes:**
- `flashcard` - Traditional flashcard mode
- `quiz` - Quiz mode
- `review` - Review mode

### Get Session Details
```bash
GET /api/study-sessions/{id}/
```

### Submit Answer
```bash
POST /api/study-sessions/{id}/submit_answer/
{
  "card_id": 1,
  "user_answer": "Hola",
  "is_correct": true,
  "quality_rating": 5
}
```

**Quality Rating:** 1-5
- 1 = Very hard
- 2 = Hard
- 3 = Medium
- 4 = Easy
- 5 = Very easy

### Complete Session
```bash
POST /api/study-sessions/{id}/complete/
```

### Abandon Session
```bash
POST /api/study-sessions/{id}/abandon/
```

### Get Next Card
```bash
GET /api/study-sessions/{id}/next_card/
```

### Get Session Progress
```bash
GET /api/study-sessions/{id}/progress/
```

**Response:**
```json
{
  "total_cards": 10,
  "answered_cards": 5,
  "remaining_cards": 5,
  "current_accuracy": 80.0,
  "progress_percentage": 50.0
}
```

### Get User Statistics
```bash
GET /api/study-sessions/statistics/
```

**Response:**
```json
{
  "total_sessions": 15,
  "completed_sessions": 12,
  "total_answers": 250,
  "avg_accuracy": 85.5
}
```

---

## 🧪 Testing Script

Run the automated test script:
```bash
./test_api.sh
```

---

## 🛠️ Development Tools

### Django Admin
http://localhost:8000/admin/

### Run Migrations
```bash
python manage.py migrate
```

### Create Superuser
```bash
python create_test_user.py
```

### Check Server Status
```bash
python manage.py check
```

---

## 📝 Example Workflow

```bash
# 1. Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}' \
  | jq -r '.access')

# 2. Create a deck
DECK=$(curl -s -X POST http://localhost:8000/api/decks/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "French 101", "description": "Basic French"}')

DECK_ID=$(echo $DECK | jq -r '.id')

# 3. Add cards
curl -X POST http://localhost:8000/api/cards/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"deck_id\": $DECK_ID, \"sides\": [{\"side_type\": \"front\", \"content\": \"Good morning\"}, {\"side_type\": \"back\", \"content\": \"Bonjour\"}]}"

# 4. Start study session
SESSION=$(curl -s -X POST http://localhost:8000/api/study-sessions/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"deck_id\": $DECK_ID, \"mode\": \"flashcard\"}")

SESSION_ID=$(echo $SESSION | jq -r '.id')

# 5. Get next card
curl -s -X GET http://localhost:8000/api/study-sessions/$SESSION_ID/next_card/ \
  -H "Authorization: Bearer $TOKEN" | jq

# 6. Submit answer
curl -X POST http://localhost:8000/api/study-sessions/$SESSION_ID/submit_answer/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"card_id": 1, "is_correct": true, "quality_rating": 5}'
```

---

## 🎯 Architecture

```
Frontend (React)
    ↓ HTTP + JWT
Backend (Django REST API)
    ↓ calls
ViewSets (API Layer)
    ↓ calls
Services (Business Logic)
    ↓ calls
Repositories (Data Access)
    ↓ queries
Models (PostgreSQL)
```

---

## 📚 Models

- **Deck** - Collection of flashcards
- **Card** - Individual flashcard
- **CardSide** - Multi-sided cards (front, back, etc.)
- **StudySession** - Study attempt tracking
- **StudyAnswer** - Individual answers with quality ratings
