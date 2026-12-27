# Listify AI — AI Listing Optimizer SaaS Starter

Beginner-friendly Streamlit project with:
- Sign up and login
- Salted password hashing
- SQLite database
- AI listing generation with Gemini
- Dashboard and saved listings
- Download listing output as TXT
- Pricing page (payment integration not yet connected)

## 1. Requirements
- Python 3.10 or newer (3.11 recommended)
- VS Code
- Gemini API key from https://aistudio.google.com/apikey

## 2. Setup in VS Code

Open this folder in VS Code. In Terminal, create a virtual environment:

### Windows
```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:
```powershell
pip install -r requirements.txt
```

Create a folder named `.streamlit` if it doesn't exist. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and replace the placeholder with your API key.

Run:
```powershell
python -m streamlit run app.py
```

The browser will open the app. Create an account, log in, and generate a listing.

## 3. How the project works
- `app.py`: UI, navigation, dashboard, signup/login screens, listing form, pricing
- `database.py`: SQLite tables, account creation, password hashing, saving/retrieving listings
- `auth.py`: logout/session cleanup
- `ai_service.py`: Gemini API prompt and generation
- `requirements.txt`: packages to install
- `.streamlit/secrets.toml`: private API key (never upload this file to GitHub)

## 4. Deploy to Streamlit Community Cloud
1. Create a GitHub repository.
2. Upload project files, but do NOT upload `.streamlit/secrets.toml` or `listify.db`.
3. Go to https://share.streamlit.io/ and sign in with GitHub.
4. Click Create app and select your repository and `app.py`.
5. In the app's Settings / Secrets area, add:
```toml
GEMINI_API_KEY = "your-real-key"
```
6. Deploy. If requirements install successfully, your app should start.

## 5. Important deployment limitation
SQLite is fine for local learning and a prototype. Streamlit Cloud app filesystems may be ephemeral and multiple instances are not a durable database solution. For a real public SaaS, migrate user/listing data to hosted PostgreSQL (for example Supabase) before onboarding paying users.

## 6. Before charging customers
This starter does not implement paid billing, monthly quotas, email verification, password reset, or production abuse protection. The Pricing page is a presentation page only. Integrate a payment provider available to your business, verify webhook/payment status on the server, and enforce plan access in your database before selling subscriptions.

## 7. Security checklist
- Keep API keys in Streamlit secrets, not source code.
- Never commit `secrets.toml` or the SQLite database.
- Use HTTPS hosting.
- Add rate limits and monthly usage tracking before public launch.
- Add privacy policy and terms before collecting real customer data.
