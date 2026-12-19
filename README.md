# Growvia Theme for Frappe Learning (LMS)

Standalone Frappe app that applies the **Growvia Digital Academy** Light & Dark brand theme to Frappe Learning (`/lms` SPA and signup category selector) **without modifying `frappe/lms` source files or running Vite builds on your servers**.

## How it works

- Ships `growvia_theme/public/css/growvia-theme.css` as standard CSS served at `/assets/growvia_theme/css/growvia-theme.css`.
- Uses Frappe's `after_request` hook (`growvia_theme.theme.inject_lms_theme`) to:
  1. Inject the `<link rel="stylesheet">` right before `</head>` on `/lms` HTML responses (after all compiled LMS stylesheets), with an 8-character SHA-256 cache-busting query string (`?v=...`) so browsers pick up updates immediately.
  2. Update the light and dark `<meta name="theme-color">` tags to `#f4f8fb` and `#060913`.
  3. Inject the stylesheet right after `signup-select.css` on signup pages that render the LMS user-category selector.
- Includes `after_install` and `after_migrate` asset-linking safeguards (`growvia_theme.theme.ensure_assets_linked`).

> **Typography:** Keeps Frappe LMS's native bundled `InterVar` font everywhere (no external Google Fonts requests).

---

## 1. Push this repo to GitHub

```bash
cd growvia_theme
git add .
git commit -m "feat: initial Growvia Digital Academy theme app"
git remote add origin https://github.com/<YOUR_GITHUB_ORG_OR_USER>/growvia_theme.git
git push -u origin main
```

### Public vs. Private repository

- **Public (recommended for easiest pulls):** Any server or Docker build can pull directly over HTTPS without tokens or deploy keys. Because CSS served to browsers is inherently public, there are no secrets in this repository.
- **Private:** Also supported! In GitHub Actions, create a repository secret named `GH_PAT` (a fine-grained personal access token with `Contents: read` on this repo) — `.github/workflows/build-docker.yml` will automatically authenticate the clone during build.

---

## 2. Workflow A — Production Docker (`frappe_docker` + GitHub Actions)

1. Push to `main` (or trigger **Build Growvia LMS Docker Image** manually in GitHub Actions to pick up upstream `frappe/lms` updates).
2. Wait for GitHub Actions to publish:
   - `ghcr.io/<your-owner>/growvia-lms:latest`
   - `ghcr.io/<your-owner>/growvia-lms:sha-<commit>`
3. Update `deploy/apps.json` with your actual GitHub username/org if you run `frappe_docker` builds locally (the workflow substitutes `${{ github.repository }}` automatically).
4. **First-time site setup on your server:**
   ```bash
   bench --site yourdomain.com install-app payments lms growvia_theme
   ```
5. **Every future deploy on your VPS:**
   ```bash
   docker compose pull
   docker compose up -d
   ```

---

## 3. Workflow B — Persistent Bench Docker Container or VPS

If you run a long-lived Bench container or bare-metal server:

**First-time install:**
```bash
bench get-app --branch main https://github.com/<YOUR_GITHUB_ORG_OR_USER>/growvia_theme.git
bench --site yourdomain.com install-app growvia_theme
bench --site yourdomain.com clear-cache
```

**Updating after pushing CSS changes:**
```bash
bench update --apps growvia_theme
bench --site yourdomain.com clear-cache
```

No Node/Vite build of `frappe/lms` is required.

---

## 4. Customizing the Theme

- Edit `growvia_theme/public/css/growvia-theme.css`.
- Cache busting is automatic on worker restart (SHA-256 hash of the CSS file).
- **Optional Navy Sidebar & Header Experiment (Light Mode):** Uncomment the `[OPTIONAL EXPERIMENT]` block at the bottom of `growvia_theme/public/css/growvia-theme.css` to test a dark `#0c1122` sidebar and top header bar above the `#f4f8fb` light canvas.
