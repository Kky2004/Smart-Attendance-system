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

## Deploy it

On Streamlit Community Cloud, set the main file path to `app/app.py`. The
host starts the app from the repo root, so the theme is also copied to
`.streamlit/config.toml` there. After changing the theme here, copy it
there too.

Add the secrets in the host's settings: `SUPABASE_URL`, `SUPABASE_KEY` and
`SNAPCLASS_APP_URL` (the app's own https:// address, used in join links).
