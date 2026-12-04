# Luma Gatherings

A polished event-management landing page built with React and Django. Visitors can browse curated event formats and send a planning enquiry through the landing page.

## Stack

- Frontend: React 18 + Vite
- Backend: Django + Django REST Framework
- Styling: plain CSS (no UI framework)

## Run locally

### 1. Start the Django API

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
python backend\manage.py migrate
python backend\manage.py runserver
```

The API will run at `http://127.0.0.1:8000`.

### 2. Start the React app

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open the local address printed by Vite (normally `http://127.0.0.1:5173`). The Vite development server proxies `/api` requests to Django.

## API endpoints

- `GET /api/events/` - returns featured demo event formats
- `POST /api/inquiries/` - stores an event-planning enquiry
- `POST /api/assistant/` - provides booking-only chat responses and declines unrelated questions
- `POST /api/estimates/` - returns an illustrative itemized event estimate
- `POST /api/bookings/` - creates a pending booking request with a reference number

## Email confirmations

The backend sends a thank-you email after an enquiry and a booking-confirmation email when an administrator changes a booking to **Confirmed**. The booking email includes the event name, date/time, guest occupancy, contact phone number, payment preference, and booking reference.

When staff verify a payment and set a booking's **Payment status** to **Paid**, the backend records that status and sends a one-time payment-received email. The timestamp appears in the booking's Django admin record.

Copy `backend/.env.example` to a local environment file or configure the same values in your host. Add SMTP credentials from your chosen mail provider; do not place them in source control.

## Deploying on Render

`render.yaml` contains a two-service deployment: Django API plus React static website.

1. Push this project to GitHub and create a new **Blueprint** in Render from that repository. The blueprint creates a PostgreSQL database for persistent bookings, enquiries, CMS text, and payment states.
2. Deploy the API service first and copy its public URL.
3. Set the static website's `VITE_API_URL` to that API URL, for example `https://luma-gatherings-api.onrender.com`.
4. Set the API's `FRONTEND_ORIGIN` to the static website URL.
5. Configure `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, and `DEFAULT_FROM_EMAIL` in the API service's environment variables, then redeploy.

### Avoiding a Render database billing prompt

Use `render-free.yaml` instead of `render.yaml` when creating the Blueprint. It keeps the React static site and Django API on Render's Free plan, but expects a free external PostgreSQL `DATABASE_URL` (for example, from Neon). Configure the static frontend's `VITE_API_URL`, the API's `FRONTEND_ORIGIN`, and your mail provider values in Render.

Render Free web services cannot send SMTP traffic over ports 465 or 587, so the app automatically uses Resend's HTTPS API when `RESEND_API_KEY` is set. Use a verified `DEFAULT_FROM_EMAIL` address from Resend for a free Render deployment rather than the SMTP settings above.

If you use Brevo instead, set `BREVO_API_KEY`, `BREVO_SENDER_EMAIL`, and `BREVO_SENDER_NAME` in Render. Brevo takes priority over Resend, and the sender address must be registered and verified in Brevo.

### Creating the first deployed Django admin

Set `ADMIN_SETUP_USERNAME`, `ADMIN_SETUP_EMAIL`, and `ADMIN_SETUP_PASSWORD` as private Render environment variables, then deploy. The startup command creates the administrator once without printing the password. Remove `ADMIN_SETUP_PASSWORD` (or all three setup variables) after the first successful deploy.

For manual Render deployment, use this start command so database migrations run before the first administrator is created:

```text
python manage.py migrate --noinput && python manage.py ensure_admin && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

The fixed **Plan with Luma** assistant supports three in-chat actions: sending an enquiry, requesting a booking, and generating an illustrative event bill. It does not accept payments or make final reservations; a team member confirms availability before a booking is confirmed.

Example inquiry payload:

```json
{
  "name": "Alex Morgan",
  "email": "alex@example.com",
  "event_type": "Product launch",
  "guest_count": 120,
  "event_date": "2027-01-15",
  "notes": "A launch event with a short demo and dinner."
}
```
