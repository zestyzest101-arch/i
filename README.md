# LifeLink — Integrated Community Welfare Platform

**Connecting Needs. Empowering Lives.**

LifeLink is a Streamlit + SQLite community-welfare website prototype for connecting community members, volunteers and organisations.

## Main features

- Account registration, login and profile management
- Food assistance, education support and healthcare resource requests
- Community Give Support board for sharing food, books, supplies and tutoring offers
- Request reference numbers, urgency levels, status tracking and notifications
- Verified NGO / organisation directory with administrator review
- Volunteer profiles, skill and availability details, volunteer-interest submissions and review
- Community event publishing, search and participant registration with capacity limits
- Personal activity page and community impact dashboard
- Feedback and issue reporting
- Predefined FAQ help in English and Tamil (no AI or API key)
- Administrator console for requests, organisation verification, volunteer signups and feedback
- SQLite schema creation and backward-compatible additions for earlier database versions

## Deploy on Streamlit Community Cloud

1. Create or open your GitHub repository.
2. Extract the ZIP.
3. Upload all extracted contents to the repository root, preserving folders.
4. In Streamlit Community Cloud, set **Main file path** to `app.py`.
5. Optional administrator setup: add these values in Streamlit App → Settings → Secrets:

```toml
ADMIN_EMAIL = "your-admin-email@example.com"
ADMIN_PASSWORD = "use-a-long-unique-password"
```

The app creates or promotes that account to Administrator at startup. Do not commit secrets to GitHub.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data and safety notes

- SQLite is suitable for a demonstration. Streamlit Community Cloud's local filesystem is not a reliable permanent database; use a managed persistent database before a real launch.
- Use fictional test information during demonstrations. Do not collect government IDs, passwords used elsewhere, or unnecessary sensitive health details.
- NGO verification is performed by the administrator; a submitted listing is not automatically verified.
- Healthcare pages provide community-resource coordination only, not diagnosis or treatment.
- LifeLink is not an emergency response service and does not guarantee that a request can be fulfilled.
- Before real-world use, add persistent hosting, backups, stronger abuse prevention, privacy/consent policies, secure admin operations and verified partner organisations.
