# Event Ticket Booking System

A full-stack Event Ticket Booking System built as part of the Incubyte TDD Kata assessment.

The application provides user authentication, event discovery and search, ticket booking, booking cancellation, and an admin interface for event management.

## Tech Stack

### Backend

- Python 3.14
- FastAPI
- SQLAlchemy
- PostgreSQL
- JWT authentication
- Passlib / bcrypt
- Pytest

### Frontend

- React
- Vite
- JavaScript
- HTML5
- CSS3
- Axios
- React Router

### Development

- Docker Compose
- Git / GitHub
- ESLint

## Features

### Authentication

- User registration
- User login
- Password hashing
- JWT-based authentication
- Role-based access control
- Admin-only event management

### Events

- Create events
- Update events
- Delete events
- Add seats
- View upcoming events
- Search events by:
  - Name
  - Venue
  - Category
  - Date range
  - Price range
- Unique event codes
- Prevention of past-event creation and booking

### Booking

- Book one or more tickets
- Validate ticket quantity
- Validate available seats
- Store booking price at booking time
- View personal bookings
- Cancel bookings
- Restore seats after cancellation
- Prevent cancellation after an event has started
- Prevent cancellation by another user
- Prevent duplicate cancellation

## Project Structure

```text
incubyte-event-ticket-booking/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── tests/
│   │   ├── integration/
│   │   └── unit/
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   └── pages/
│   ├── package.json
│   └── vite.config.js
│
├── prompts/
├── screenshots/
├── .github/
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Prerequisites

Install the following:

- Python 3.12+
- Node.js and npm
- Docker Desktop
- Git

## Database Setup

The project uses PostgreSQL through Docker Compose.

From the project root:

```powershell
docker compose up -d
```

Check that PostgreSQL is running:

```powershell
docker ps
```

The PostgreSQL container is named:

```text
event-booking-postgres
```

## Backend Setup

Open a terminal and move to the backend:

```powershell
cd backend
```

Create the virtual environment if required:

```powershell
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Start the backend:

```powershell
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## Frontend Setup

Open another terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Create `.env` from `.env.example` if required:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the development server:

```powershell
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

## Running Tests

From the backend directory:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest -q
```

Current test result:

```text
40 passed
```

The test suite covers authentication, database behavior, event models, repositories, event APIs, booking APIs, protected endpoints, and service-level behavior.

## Frontend Validation

Run ESLint:

```powershell
cd frontend
npm run lint
```

Create a production build:

```powershell
npm run build
```

The production build currently completes successfully.

## API Endpoints

### Authentication

```text
POST /api/auth/register
POST /api/auth/login
```

### Events

```text
POST   /api/events
GET    /api/events
GET    /api/events/search
PUT    /api/events/{event_id}
DELETE /api/events/{event_id}
POST   /api/events/{event_id}/add-seats
```

### Bookings

```text
POST /api/events/{event_id}/book
GET  /api/bookings/me
POST /api/bookings/{booking_id}/cancel
```

## Architecture

The backend follows a layered structure:

```text
API Layer
    ↓
Service Layer
    ↓
Repository Layer
    ↓
SQLAlchemy / PostgreSQL
```

The frontend communicates with the backend through REST APIs using Axios.

Authentication uses JWT tokens. The frontend stores the access token locally and sends it with authenticated API requests.

## TDD and Testing

The implementation was developed with a test-focused approach using unit and integration tests.

The test suite verifies:

- Authentication behavior
- Password handling
- Protected endpoints
- Admin authorization
- Event creation and validation
- Event searching
- Event updates
- Event deletion
- Seat management
- Booking validation
- Booking cancellation
- Database persistence

Final backend validation:

```text
40 passed
```

## Screenshots

Application screenshots are stored in the `screenshots/` directory.

The screenshots demonstrate:

- Registration/login
- Event dashboard
- Event search
- Booking
- My bookings
- Booking cancellation
- Admin event management
- Test execution


## My AI Usage

### AI Tool Used

I used **ChatGPT** as an AI development assistant during this assessment.

### How I Used AI

I used ChatGPT selectively during development for:

- Clarifying assessment requirements and expected application behavior.
- Understanding and debugging backend errors.
- Reviewing implementation approaches for the FastAPI, SQLAlchemy, and PostgreSQL layers.
- Troubleshooting authentication, JWT, frontend, and backend integration issues.
- Reviewing and improving test cases and identifying missing validation scenarios.
- Troubleshooting React/Vite development issues.
- Reviewing project structure and documentation.
- Preparing the project for final testing and submission.

I reviewed the suggestions before applying them and remained responsible for the implementation and verification of the final code.

### Reflection

AI assistance helped me understand errors more quickly and explore possible solutions when I was blocked during development. It was particularly useful for debugging and reviewing implementation approaches.

I did not rely on AI as a replacement for testing or verification. I ran the application locally, executed the backend test suite, ran frontend linting and production builds, and manually verified the main user and admin workflows.

Using AI as a supporting development tool helped me work through problems more efficiently while still requiring me to understand, review, test, and validate the final implementation.

### Transparency

The AI-assisted conversation history used during development is maintained in the `prompts/` directory. Sensitive credentials or personal information should be removed or redacted before submission.