# Startocode Student Portal — Front-End Starter Kit

For students building the **backend only**. The client-side (HTML, CSS,
images, and the JavaScript scaffolding) is provided and styled to the
Startocode brand. Your job is to build the Flask backend and wire in the two
asynchronous features where marked `TODO`.

## What's included

```
portal-kit/
├── app_stub.py             ← READY-TO-RUN backend skeleton (start here)
├── requirements.txt
├── templates/              ← Jinja2 templates (complete UI)
│   ├── base.html           ← navbar + footer (every page extends this)
│   ├── index.html          ← landing page
│   ├── portal_form.html    ← registration form
│   ├── students.html       ← all-students table + filters
│   └── student_details.html← one student + async status change
├── static/
│   ├── css/style.css       ← complete theme — no edits needed
│   ├── js/
│   │   ├── locations.js    ← State➜LGA dropdowns  (fetch = your TODO)
│   │   └── status.js       ← async status update  (fetch = your TODO)
│   ├── img/                ← logo.svg, hero.svg, avatar.svg
│   ├── data/states-lgas.json ← 36 states + FCT with their LGAs (seed data)
│   └── uploads/            ← save uploaded student photos here
├── BACKEND_CONTRACT.md     ← the routes / variables / JSON shapes to implement
└── README.md
```

## How to run

You don't start from a blank file — `app_stub.py` is a **ready-to-run
skeleton** that already boots and renders every page:

```
pip install -r requirements.txt
python app_stub.py
# open http://127.0.0.1:5000
```

Rename it to `app.py` when you're ready (or keep both). Then implement the
parts marked `TODO` — see **BACKEND_CONTRACT.md** for the full spec.

What already works in the skeleton:
- Every page renders (the students table starts empty until you add a DB).
- The State➜LGA data endpoints (`/api/states`, `/api/lgas/<state>`), so the
  form dropdowns work as soon as you write the `fetch()` calls in
  `locations.js`.
- Status-change input validation (rejects anything but admitted/undecided/
  rejected).

What you implement (search the stub for `TODO`):
- A database, form validation, saving the uploaded image, the search/filter
  query, and persisting the status change.

## What you implement

- **All Flask routes** — see BACKEND_CONTRACT.md for names, methods, and the
  data each template expects.
- **Form handling** — validate fields, save the uploaded image to
  `static/uploads/`, store its filename in the DB, redirect to the list.
- **The two async calls** — the DOM wiring is done; you write the `fetch()`
  calls (marked `TODO` in `locations.js` and `status.js`).

## Notes

- Templates use `url_for('endpoint_name')`, so name your route functions exactly
  as listed in the contract (`home`, `portal`, `save_student`, `students`,
  `student_detail`, `update_status`).
- `student.firstname` in a template works for both ORM objects and dicts.
- The status pill colours (`admitted` / `undecided` / `rejected`) come from the
  status value as a CSS class — keep those three spellings.
- Fonts load from Google Fonts (Poppins); the layout degrades gracefully
  offline.
