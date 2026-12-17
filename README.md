# Jaydeepsinh Chavda — Portfolio

Personal portfolio of Jaydeepsinh Chavda, Frontend Developer (Ahmedabad, India).
The design, layout, sections and animations are a faithful clone of
`https://atlasuiuxdesign.com/en/`. All text, images, projects, services and
personal details belong to Jaydeepsinh Chavda.

## Run the site

Requirements: Node.js 18 or newer, plus Python 3 for the build script.
No npm packages need to be installed.

```bash
npm install
npm run build
npm start
```

Open **http://localhost:3000**. The root URL redirects to `/en/`.

```bash
npm run dev                 # same as npm start
PORT=3001 npm start         # use another port
```

## Pages (22)

- `/en/` — home
- `/en/work/` and 5 case studies: `medi-payment-reminder`, `ssems`, `visitsafe`,
  `actionverse`, `portfolio-v1`
- `/en/services/` and 8 service pages: `project-planning`, `ui-ux-design`,
  `frontend-development`, `full-stack-development`, `wordpress-shopify`,
  `testing-qa`, `data-automation`, `deployment-care`
- `/en/about/`, `/en/contact/`, `/en/insights/` and 2 articles
  (`plan-your-mvp`, `website-that-brings-customers`), `/en/privacy/`, `/en/terms/`

## Build

`en/` pages are generated from the captured reference pages in `.tmp/live/`:

```bash
npm run build               # = python tools/build_clone.py
```

The build keeps the original Next.js server-rendered DOM, its React Server
Component (RSC) payload and the original `_next` CSS/JS chunks, so every
animation and interaction works. It replaces content in both the DOM and the
RSC flight stream (with recomputed text-chunk lengths) and re-encodes the
payload.

- `tools/build_clone.py` — pipeline: DOM/RSC split, Flight row parser,
  replacements, JSON-LD patch, page output
- `tools/clone_content.py` — global + home/work/project text pairs
- `tools/clone_pages.py` — about, contact, insights, privacy, terms
- `tools/clone_services.py` — 8 service detail pages
- `assets/clone.css`, `assets/clone.js` — hide placeholder cards/filters and the
  language switcher, fix project count, swap card chip text after hydration
- `assets/img/Profile_LinkedIN.jpeg` — I-Card photo
- `assets/docs/Jaydeep_Resume.pdf` — resume

`.tmp/live/` is required for rebuilds. `.tmp/` also holds test scripts
(`verify.py` checks all pages for console errors and hydration problems).

## Contact form

The contact form posts to `/api/contact/`. Messages are saved to
`data/messages.jsonl`. When `RESEND_API_KEY` and `EMAIL_FROM` are set, a copy is
also sent to `chavdajaydeep128@gmail.com`.

## Deployment

Deployed to Antideploy: https://jaydeep.antideploy.app
