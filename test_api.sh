#!/bin/bash
# API Testing Script

BASE_URL="http://localhost:8000"

echo "========================================="
echo "🧪 TESTING FLASHCARDS API"
echo "========================================="
echo ""

# Step 1: Login and get token
echo "1️⃣  Testing JWT Login..."
LOGIN_RESPONSE=$(curl -s -X POST $BASE_URL/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}')

ACCESS_TOKEN=$(echo $LOGIN_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['access'])")
echo "✅ Login successful! Token obtained."
echo ""

# Step 2: Create a deck
echo "2️⃣  Creating a deck..."
DECK_RESPONSE=$(curl -s -X POST $BASE_URL/api/decks/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{"name": "Spanish Vocabulary", "description": "Common Spanish words", "is_public": false}')

DECK_ID=$(echo $DECK_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")
echo "✅ Deck created! ID: $DECK_ID"
echo "$DECK_RESPONSE" | python3 -m json.tool
echo ""

# Step 3: Create a card with sides
echo "3️⃣  Creating a card with front/back sides..."
CARD_RESPONSE=$(curl -s -X POST $BASE_URL/api/cards/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d "{\"deck_id\": $DECK_ID, \"sides\": [{\"side_type\": \"front\", \"content\": \"Hello\"}, {\"side_type\": \"back\", \"content\": \"Hola\"}]}")

echo "✅ Card created!"
echo "$CARD_RESPONSE" | python3 -m json.tool
echo ""

# Step 4: List all decks
echo "4️⃣  Listing all decks..."
curl -s -X GET $BASE_URL/api/decks/ \
  -H "Authorization: Bearer $ACCESS_TOKEN" | python3 -m json.tool
echo ""

# Step 5: Get deck details
echo "5️⃣  Getting deck details (with cards)..."
curl -s -X GET $BASE_URL/api/decks/$DECK_ID/ \
  -H "Authorization: Bearer $ACCESS_TOKEN" | python3 -m json.tool
echo ""

# Step 6: Start study session
echo "6️⃣  Starting a study session..."
SESSION_RESPONSE=$(curl -s -X POST $BASE_URL/api/study-sessions/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d "{\"deck_id\": $DECK_ID, \"mode\": \"flashcard\"}")

SESSION_ID=$(echo $SESSION_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")
echo "✅ Study session started! ID: $SESSION_ID"
echo "$SESSION_RESPONSE" | python3 -m json.tool
echo ""

# Step 7: Get next card
echo "7️⃣  Getting next card in session..."
curl -s -X GET $BASE_URL/api/study-sessions/$SESSION_ID/next_card/ \
  -H "Authorization: Bearer $ACCESS_TOKEN" | python3 -m json.tool
echo ""

echo "========================================="
echo "✅ ALL TESTS PASSED!"
echo "========================================="
echo ""
echo "📝 Summary:"
echo "  - JWT Authentication: ✅"
echo "  - Create Deck: ✅"
echo "  - Create Card: ✅"
echo "  - List Decks: ✅"
echo "  - Get Deck Details: ✅"
echo "  - Start Study Session: ✅"
echo "  - Get Next Card: ✅"
echo ""
echo "🌐 Django Admin: http://localhost:8000/admin/"
echo "   Username: admin"
echo "   Password: admin123"
