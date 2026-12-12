## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
psql -d cs348_db -f SCHEMA_001.sql -f SCHEMA_002.sql -f TEST_DATA_001.sql -f TEST_DATA_002.sql
export DATABASE_URL=postgresql+psycopg2://<user>@localhost:5432/cs348_db   # optional
flask --app mealplanner:create_app run
```

## AI Usage

- All planning of requirement satisfaction was done alone by me on paper
- I used chatGPT to troubleshoot while downloading/installing postgres and setting up GCP
- I used Claude Code in VS Code to implement my designs into actual code
- Most SQL queries were written by me as well, I used Claude Code (again) to help me figure out where to insert the queries and debug
- I used Claude code again, to generate sample data to test the application with
- The main schema and frontend was AI generated but I ensured that I understand what each component was doing
