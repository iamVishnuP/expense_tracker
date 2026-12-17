# Expense Tracker API

A Django REST Framework backend for tracking personal expenses. It supports user registration, token authentication, full CRUD on expenses, spending summaries (daily/monthly, overall and category-wise), and an AI-powered bill scanner that extracts expense details from a uploaded bill image using Google Gemini.

## Features

- **Custom user model** with `phone` and `dob` fields
- **Signup** endpoint for account registration
- **Token authentication** via DRF's `ObtainAuthToken`
- **Expense CRUD** — create, list, retrieve, update and delete expenses
- **Ownership protection** — users can only access their own expenses (`IsOwner` permission)
- **Spending summary** — today's and this month's totals, plus category-wise breakdowns
- **AI bill scanning** — upload a bill/receipt image and let Gemini extract the amount, category, payment method and title, then automatically create the expense

## Tech Stack

- Python 3.14
- Django 6.1
- Django REST Framework
- SQLite (default database)
- Google Gen AI SDK (`google-genai`) for bill scanning
- Pillow (image handling for bill uploads)

## Project Structure

```
expense_tracker/
├── expense_tracker/        # Project configuration (settings, urls, wsgi, asgi)
├── accounts/               # Custom user model, signup view + serializer
│   ├── models.py           # User(AbstractUser) with phone, dob
│   ├── serializers.py      # UserSerializer
│   └── views.py            # SignupView
├── transactions/           # Expense domain
│   ├── models.py           # Expense model
│   ├── serializers.py      # ExpenseSerializer
│   ├── views.py            # Expense CRUD, summary, bill scan
│   ├── permissions.py      # IsOwner permission
│   ├── services.py         # scan_bill() -> Gemini bill extraction
│   └── ai_engine.py        # Gemini client setup
├── APIDOC.http             # Sample API requests
├── manage.py
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/iamVishnuP/expense_tracker.git
cd expense_tracker
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install django djangorestframework python-dotenv google-genai Pillow
```

### 4. Configure environment variables

Create a `.env` file in the project root with your Gemini API key:

```
GEMINI_API_KEY=your_gemini_api_key_here
```

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Run the development server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

## API Endpoints

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/user/register/` | No | Register a new user |
| POST | `/token/` | No | Obtain an auth token |
| GET | `/expenses/` | Token | List the current user's expenses |
| POST | `/expenses/` | Token | Create a new expense |
| GET | `/expenses/<id>/` | Token | Retrieve an expense |
| PUT | `/expenses/<id>/` | Token | Update an expense |
| DELETE | `/expenses/<id>/` | Token | Delete an expense |
| GET | `/expenses/summary/` | Token | Today's & monthly totals with category breakdowns |
| POST | `/bill/scan/` | Token | Scan a bill image and create an expense |

Authenticated requests require the header:

```
Authorization: Token <your_token>
```

## Example Usage

### Register

```http
POST /user/register/
Content-Type: application/json

{
    "username": "vishnu",
    "email": "vishnu@gmail.com",
    "password": "vishnu@123",
    "phone": 9063022304,
    "dob": "2026-07-07"
}
```

### Get a token

```http
POST /token/
Content-Type: application/json

{
    "username": "vishnu",
    "password": "vishnu@123"
}
```

### Create an expense

```http
POST /expenses/
Content-Type: application/json
Authorization: Token <your_token>

{
    "title": "house",
    "category": "rent",
    "amount": 1000
}
```

### Scan a bill

```http
POST /bill/scan/
Authorization: Token <your_token>
Content-Type: multipart/form-data

bill_image=<file>
```

On success, the extracted data is saved as an expense and returned:

```json
{
  "message": "Bill scanned successfully",
  "data": { "...": "..." }
}
```

### Get a summary

```http
GET /expenses/summary/
Authorization: Token <your_token>
```

```json
{
  "todays_total": 400.0,
  "monthly_total": 1000.0,
  "monthly_summary": [ { "category": "rent", "total": 1000.0 } ],
  "todays_summary": [ { "category": "food", "total": 400.0 } ]
}
```

More request samples are available in [APIDOC.http](APIDOC.http).

## Expense Model

| Field | Type | Notes |
|-------|------|-------|
| `title` | CharField | Optional |
| `category` | CharField | Choice of food, fuel, health, shopping, travel, education, rent, bills, entertainment, groceries, personal, other |
| `amount` | DecimalField | 10 digits, 2 decimal places |
| `description` | TextField | Optional |
| `payment_method` | CharField | `upi` (default) or `cash` |
| `owner` | ForeignKey | Related `User`; read-only via API |
| `bill_image` | ImageField | Uploaded to `bills/` |
| `created_at` | DateTimeField | Auto-set on creation; read-only via API |

## Notes

- `DEBUG` is enabled and `SECRET_KEY` is hardcoded — configure these for production before deploying.
- The bill scanner requires a valid `GEMINI_API_KEY`.
