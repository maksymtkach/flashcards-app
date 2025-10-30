# Frontend Setup Guide

## Prerequisites
- Node.js 16+ installed
- Backend Django server running on http://localhost:8000

## Installation

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start the development server:
```bash
npm start
```

The app will open at http://localhost:3000

## Default Test Account

```
Username: admin
Password: admin123
```

## Project Structure

```
frontend/src/
├── components/       # Reusable React components
│   └── PrivateRoute.js
├── contexts/         # React Context (Auth)
│   └── AuthContext.js
├── pages/            # Page components
│   ├── Login.js
│   ├── DeckList.js
│   └── StudySession.js
├── services/         # API integration
│   ├── api.js              # Axios configuration
│   ├── authService.js      # Authentication API
│   ├── deckService.js      # Deck CRUD
│   ├── cardService.js      # Card CRUD
│   └── studyService.js     # Study sessions
└── App.js            # Main app with routing
```

## Features Implemented

### ✅ Authentication
- JWT-based authentication
- Automatic token refresh
- Protected routes
- Persistent login (localStorage)

### ✅ Deck Management
- List all decks
- Create new deck
- Delete deck
- View deck details

### ✅ Study Sessions
- Start study session
- Flashcard mode
- Quality ratings (1-5)
- Progress tracking
- Session completion

## API Integration

All API calls go through the services layer:

```javascript
// Example: Login
import authService from './services/authService';
const result = await authService.login('admin', 'admin123');

// Example: Get decks
import deckService from './services/deckService';
const decks = await deckService.getUserDecks();

// Example: Start study
import studyService from './services/studyService';
const session = await studyService.startSession({ deck_id: 1, mode: 'flashcard' });
```

## Routes

- `/login` - Login page (public)
- `/decks` - Deck list (protected)
- `/study/:deckId` - Study session (protected)
- `/` - Redirects to `/decks`

## Troubleshooting

### CORS errors
Make sure Django backend has CORS enabled and configured for http://localhost:3000

### 401 Unauthorized
- Check that backend is running
- Verify test credentials (admin/admin123)
- Clear localStorage and try logging in again

### Module not found errors
Run `npm install` to install all dependencies

## Next Steps

To add more features:

1. **Deck Details Page** - View and edit cards in a deck
2. **Card Management** - Add, edit, delete cards with multi-sided support
3. **Public Decks** - Browse and clone public decks
4. **User Registration** - Sign up new users
5. **Statistics Dashboard** - View study progress and analytics
6. **Quiz Mode** - Multiple choice quizzes
7. **Search** - Search decks by name

## Available Scripts

- `npm start` - Start development server
- `npm run build` - Build for production
- `npm test` - Run tests
- `npm run eject` - Eject from Create React App (one-way operation)
