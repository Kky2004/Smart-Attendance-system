# SnapClass app

The Streamlit app where teachers take attendance by class photo or voice,
and students sign in with their face and join subjects.

## Run it locally

```
pip install -r requirements.txt
streamlit run app.py
```

Run it from this `app/` folder so the theme in `.streamlit/config.toml` is
used. The app needs Supabase credentials in `.streamlit/secrets.toml`
(`SUPABASE_URL` and `SUPABASE_KEY`). That file is ignored by git.

## Credit

Built by Khushboo.
