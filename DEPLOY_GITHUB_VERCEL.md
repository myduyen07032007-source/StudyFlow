# StudyFlow - GitHub + Vercel

## Important before publishing
- `.env` and `db.sqlite3` are intentionally excluded from this package.
- Never commit Google OAuth client secrets or Django secret keys.
- Vercel's serverless filesystem is not a persistent database. Configure a managed PostgreSQL database and set `DATABASE_URL` in Vercel.
- Existing local SQLite data is not copied to production. Production starts with an empty database after migrations.

## 1. Push to GitHub (PowerShell)
Open PowerShell in this folder:

```powershell
git init
git add .
git status
git commit -m "Initial StudyFlow project"
git branch -M main
```

Create an empty repository on GitHub, then run (replace the URL):

```powershell
git remote add origin https://github.com/YOUR-USERNAME/StudyFlow.git
git push -u origin main
```

Check `git status` before committing. `.env` and `db.sqlite3` should not appear in the staged files.

## 2. Create a PostgreSQL database
Create a managed PostgreSQL database (for example Neon). Copy its pooled connection URL. Do not put the URL in source code or GitHub.

## 3. Import the repository into Vercel
- In Vercel, choose Add New -> Project.
- Import the GitHub repository.
- Keep the project root at the repository root (the folder containing `manage.py`).
- Vercel should detect Django automatically.

## 4. Configure Vercel Environment Variables
Set these for Production (and Preview if needed):
- `DJANGO_SECRET_KEY`: a new long random secret (not the development key).
- `DJANGO_DEBUG`: `False`
- `DATABASE_URL`: PostgreSQL connection URL from your provider.
- `DJANGO_ALLOWED_HOSTS`: `.vercel.app`
- `CSRF_TRUSTED_ORIGINS`: `https://*.vercel.app`
- `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`: optional; only if Google login is used.

## 5. Apply migrations
After Vercel environment variables are configured, pull them locally (Vercel CLI required):

```powershell
npm install -g vercel
vercel login
vercel link
vercel env pull .env.local
```

Copy the production `DATABASE_URL` and other values into the local `.env` temporarily (never commit it), then run:

```powershell
.env\Scripts\Activate.ps1
python manage.py migrate
python manage.py collectstatic --noinput
```

If you use `.env.local`, the current settings loader reads `.env`; rename/copy it to `.env` temporarily and remove it after the migration.

## 6. Deploy
Connect the GitHub repository in Vercel. Every push to the production branch will trigger a deployment. Or use:

```powershell
vercel --prod
```

## 7. Google OAuth callback
If Google login is enabled, add your deployed Vercel domain to the OAuth client's authorized JavaScript origins and redirect URI list. Confirm the exact callback URI shown by django-allauth for your site before saving it. Also configure the production domain/site in Django Admin if required by your allauth setup.

## Notes
- Run `python manage.py check --deploy` before production and address warnings.
- Do not use SQLite on Vercel for user data: serverless storage is temporary.
- If you need to preserve existing demo records, migrate/export them deliberately into PostgreSQL; do not upload `db.sqlite3` to GitHub.
