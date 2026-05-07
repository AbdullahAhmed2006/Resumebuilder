# Resume Builder

Simple Flask application for creating resumes and downloading as PDF.

## Prerequisites & Setup

Before you begin, make sure the following tools are installed:

- **Python 3.10+** (use a virtual environment for isolation).
- **Node.js 18+** (npm or yarn) to build the frontend.
- (Optional) **MySQL 5/8** if you want persistent storage; otherwise the
  app will fall back to an in‑memory store on startup.
- (Optional) **wkhtmltopdf** for PDF generation; without it the server
  will output HTML files instead.

### 1. Python environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Database

### Database configuration

By default the server attempts to connect to a MySQL database using the
standard environment variables:

```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=yourpassword
export DB_NAME=resume_builder
export SECRET_KEY=some_secret
```

If the MySQL connection cannot be established, the application now
falls back to a local SQLite file (`data.db` by default).  The first
start will create the required tables automatically, providing a
persistent store without needing an external database.  You can
override the SQLite path with `SQLITE_PATH=/path/to/file.db`.

The in‑memory store from earlier versions is no longer used; SQLite is
much easier when you just want the site to "work perfectly" out of the
box.

Run the `database/schema.sql` script only if you are using MySQL.

### 3. Frontend build

The UI lives in `build-my-resume-01-main/build-my-resume-01-main`.  To
compile it:

```bash
cd build-my-resume-01-main/build-my-resume-01-main
npm install         # or yarn install
npm run build       # or yarn build
```
For active development run `npm run dev` and open the URL shown in the
terminal.  The Vite server proxies `/api` traffic to the local Flask
backend (see `vite.config.ts`).

#### Full‑stack development

You can run both services side-by-side while working:

```powershell
# backend
cd d:\Old Data\victus\resume_builder
.venv\Scripts\activate
python app.py      # serve API on http://localhost:5000

# frontend (new terminal)
cd build-my-resume-01-main/build-my-resume-01-main
npm run dev         # open http://localhost:8080
```

Open the browser at `http://localhost:8080` – the UX routes are wired
and API calls will hit the Flask server automatically.  A helper
script (`simulate_flow.py`) is included for quickly exercising the API
from a terminal without the UI.

#### Editor setup (VS Code)

To work comfortably with the TypeScript React app, install the
following extensions:

* **ESLint** – enforces lint rules and shows warnings/errors inline
* **Prettier – Code formatter** (optional but handy)
* **Tailwind CSS IntelliSense** – autocompletion for Tailwind classes
* **Path IntelliSense** – helps with `@/…` import aliases
* **TypeScript React** – built‑in but ensure it’s enabled

The app uses a `tsconfig.json` path alias of `@/*` → `./src/*`; VS Code
will respect this automatically once the workspace is opened from the
`build-my-resume-01-main` subfolder (alternatively add a `jsconfig.json`
if editing from the repo root).

A `npm run lint` command is provided for catching issues; run it or
configure a VS Code task to run on save.

Warnings about fast-refresh in ESLint can be safely ignored or fixed by
moving shared constants into their own modules.
That creates a `dist/` directory with static files.  Flask is configured
to serve these at `/`.  For live frontend development, run `npm run dev`
and configure a proxy in `vite.config.ts`:

```ts
export default defineConfig({
  server: { proxy: { '/api': 'http://localhost:5000' } }
});
```

### 4. Run application

With the virtualenv active and frontend built, start the backend:

```bash
python app.py
# or
flask run
```

Open `http://localhost:5000` to use the SPA.  You can rerun `npm run
build` after changing frontend code and simply refresh the browser.

### Testing

A small set of sanity tests verify the core API flows.  They use Flask's
`test_client` so you don't have to run the server manually.  After
installing the dependencies above, run:

```bash
py -m pytest -q   # (or `python -m pytest -q` depending on your shell)
```

The tests will register/login, submit a resume and call preview; the
PDF is generated to `static/resumes` (or HTML fallback if wkhtmltopdf is
missing).  Feel free to add additional cases as you extend the project.

> **Troubleshooting network errors**
> 
> If you encounter a "Network error" message on the login or register
> pages, the issue is almost always that the front‑end wasn’t able to
> reach the backend API.  This can happen if:
> 
> * The Flask server isn’t running (`python app.py` or `flask run`).
> * You opened the `index.html` file directly instead of visiting
>   `http://localhost:8080` (dev server) or `http://localhost:5000`
>   (built frontend served by Flask).  Fetch requests on `file://` will
>   fail.
> * A firewall or proxy is blocking `localhost:5000` requests.
> 
> Check the browser console for messages like `Failed to fetch` or
> `ECONNREFUSED`.  The React context now logs errors as
> `login error`/`register error` so you can inspect them there as well.



### 5. Usage flow

1. Register or log in.
2. Enter resume details (including optional profile photo).
3. Choose a template and submit data.
4. View a preview page where you can download the generated PDF.

The frontend talks to the backend exclusively via the `/api/...`
endpoints documented below.  Session cookies are used to authenticate.

### Backend API endpoints

The Flask app exposes JSON endpoints used by the frontend:

| Path | Method | Description |
|------|--------|-------------|
| `/api/register` | POST | register with `{name,email,password}` |
| `/api/login` | POST | login with `{email,password}`; sets session cookie |
| `/api/logout` | POST | clear session |
| `/api/me` | GET | return current user info or `null` |
| `/api/templates` | GET | list available template names |
| `/api/submit` | POST | submit resume data + optional `profile_pic` file |
| `/api/preview` | GET | generate PDF for last resume and return `pdf_url` |

The React SPA can also fetch `/api/*` with `fetch` or any HTTP client.

## Cleanups & improvements

- Removed unused templates (`upload.html`, `template_selector.html`) and helper modules.
- Added navigation and improved template consistency.
- Passwords are hashed with `flask-bcrypt`.
- Environment variable support for configuration.
- Graceful handling when database is not reachable during import.
- Requirements file trimmed to necessary dependencies.

Feel free to extend templates or add user profile management.

> **Note:** some users may not see text while typing in the login/registration
> forms if the theme makes the input text color blend with the background.
> Inputs are now forced to have `text-foreground` and `bg-background` (with a
> visible caret) so you should always see what you're typing.  If you still
> encounter this issue, check your browser’s color scheme or disable dark
> mode in the navbar.
