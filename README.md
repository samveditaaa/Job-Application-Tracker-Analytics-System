# Job Application Tracker & Analytics System

Python, SQLite and Matplotlib application for managing job applications.

## Getting started

```bash
pip install -r requirements.txt
python main.py
```

## Features

- Add, view, update and delete applications.
- Input validation and deletion confirmation.
- Persistent SQLite storage beside the source files.
- Status counts, most applied role and recorded interview conversion rate.
- Matplotlib status visualization.

## Interview analytics

Applications recorded in Interview status remain counted after subsequent status changes. Existing databases are migrated without deleting records. Unrecorded historical interviews cannot be reconstructed.

## Author

Samvedita Soumya

## Web dashboard

```bash
streamlit run app.py
```

Features: company and role search, status and location filters, CSV export, interactive charts and application management.

## Deploy

On Streamlit Community Cloud select this repository, branch `main`, and entrypoint `app.py`. Hosted SQLite is shared and may reset; use fictional data only. For private production use, add authentication and durable per-user storage.
