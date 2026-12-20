# E-commerce Test Automation Framework

[![Test Automation](https://github.com/aniruddha-09/ecommerce-test-automation-framework/actions/workflows/tests.yml/badge.svg)](https://github.com/aniruddha-09/ecommerce-test-automation-framework/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Playwright](https://img.shields.io/badge/Playwright-1.63-2EAD33)
![Pytest](https://img.shields.io/badge/pytest-9-0A9EDC)
![Allure](https://img.shields.io/badge/report-Allure-orange)

A production-style QA automation framework in Python that tests a full e-commerce
purchase flow in the browser ([SauceDemo](https://www.saucedemo.com/)) and a booking
REST API ([Restful Booker](https://restful-booker.herokuapp.com/)). It runs on every
push and pull request in GitHub Actions and publishes an Allure report.

**97 automated tests: 43 UI and 54 API.** The full suite runs in about 15 seconds in parallel
(about 30 seconds serially).

---

## Contents

- [Objectives](#objectives)
- [Technology stack](#technology-stack)
- [Architecture](#architecture)
- [Features](#features)
- [Test coverage](#test-coverage)
- [Getting started](#getting-started)
- [Running tests](#running-tests)
- [Reporting](#reporting)
- [CI/CD](#cicd)
- [Design decisions](#design-decisions)
- [Known limitations](#known-limitations)
- [Future improvements](#future-improvements)

## Objectives

- Cover the critical user journeys of an online shop: authentication, catalogue, cart and checkout.
- Verify a REST API at the contract level (status codes, JSON schemas, persisted state) for positive, negative and boundary cases.
- Keep tests **independent, deterministic and readable**, with test data kept outside the code.
- Give fast, actionable feedback in CI, with reports that show *why* a test failed.

## Technology stack

| Concern | Tool |
|---|---|
| Language | Python 3.11+ |
| Test runner | pytest 9 (+ pytest-xdist for parallelism, pytest-rerunfailures in CI) |
| Browser automation | Playwright for Python (via pytest-playwright) |
| API testing | requests + jsonschema |
| Design pattern | Page Object Model / API client layer |
| Test data | External JSON files |
| Configuration | Environment variables / `.env` (python-dotenv) |
| Reporting | Allure (allure-pytest), JUnit XML, log files |
| CI/CD | GitHub Actions |

## Architecture

```
ecommerce-test-automation-framework/
├── .github/workflows/tests.yml   # CI: API + UI jobs in parallel, then Allure report
├── api/
│   ├── clients/
│   │   ├── base_client.py        # requests.Session wrapper: retries, logging, Allure attachments
│   │   ├── auth_client.py        # POST /auth (token generation)
│   │   └── booking_client.py     # /booking CRUD operations
│   └── schemas/booking_schemas.py# JSON Schemas for response validation
├── config/
│   ├── settings.py               # Environment-driven settings (URLs, credentials, timeouts)
│   └── allure_categories.json    # Failure classification in the Allure report
├── data/
│   ├── ui/                       # users.json, products.json, checkout.json
│   └── api/                      # auth.json, bookings.json
├── pages/                        # Page Object Model
│   ├── base_page.py              # Navigation, "page is ready" checks, header/menu actions
│   ├── login_page.py
│   ├── inventory_page.py         # Product list + product details
│   ├── cart_page.py
│   └── checkout_page.py          # Information -> Overview -> Complete
├── tests/
│   ├── ui/                       # conftest.py (browser fixtures, screenshots) + UI tests
│   └── api/                      # conftest.py (clients, token, self-cleaning bookings) + API tests
├── utils/
│   ├── assertions.py             # Status/schema/field assertions with clear messages
│   ├── booking_factory.py        # Unique, valid booking payloads
│   ├── data_loader.py            # JSON loader with ${ENV} placeholder resolution
│   └── logger.py                 # Central logging (file + pytest capture)
├── reports/                      # Generated: allure-results, logs (git-ignored)
├── screenshots/                  # Generated: failure screenshots (git-ignored)
├── conftest.py                   # Shared hooks: Allure environment + categories
├── pytest.ini                    # Markers, default options
├── pyproject.toml                # Ruff lint/format settings
├── requirements.txt              # Pinned dependencies
└── .env.example                  # All configurable settings
```

**Layers:** tests describe *behaviour* only → page objects and API clients hide *how*
it is done (selectors, HTTP details) → `config`/`data` provide *what* is used. A
selector change touches one page object; a new test scenario is often just a new JSON entry.

## Features

- **Page Object Model** with a shared `BasePage`. Every page declares a "ready" element, so
  navigation waits for the view to render, not just for the URL to change.
- **Stable selectors.** Only SauceDemo's `data-test` attributes and ARIA roles are used, with no CSS/XPath chains.
- **No hard waits.** All synchronisation uses Playwright's auto-waiting and web-first `expect` assertions.
- **Reusable API clients.** One `requests.Session` per client, JSON headers, timeouts,
  gateway-error retries (502/503/504 only, never on real application errors), and every request
  and response logged and attached to Allure.
- **Data-driven tests.** JSON datasets feed `pytest.mark.parametrize` for positive and negative logins,
  cart scenarios, checkout validation, booking payloads, partial updates and boundary values.
- **No secrets in code or data.** Credentials come from environment variables. JSON files use
  `${SAUCE_PASSWORD}`-style placeholders that are resolved at runtime.
- **Test isolation.** Each UI test gets a fresh browser context. Every API booking is created by a fixture
  with a unique name and **deleted in teardown**, even when the test fails. The suite passes in parallel (`-n 4`).
- **Failure diagnostics.** Full-page screenshots attached inline to the failed Allure step, the page URL,
  Playwright traces in CI, per-test captured logs, request/response bodies and failure categories.
- **Severity, epics, features and stories** on every test, plus docstrings that become Allure descriptions.
- **Markers:** `ui`, `api`, `smoke`, `regression`, `negative`, `boundary`.

## Test coverage

### UI: SauceDemo (43 tests)

| Area | Scenarios |
|---|---|
| Login | Successful login; all 5 accepted demo users (data-driven); 7 invalid-credential cases (wrong password, unknown user, case sensitivity, empty fields, SQL-injection string); locked-out user; dismissing the error |
| Logout and access control | Logout via the side menu; protected page blocked after logout; deep link without a session is rejected |
| Product listing | Exactly 6 expected products, each with description, price and image; prices match the catalogue; product details page |
| Sorting | Name A→Z, Z→A, price low→high, high→low |
| Cart | Add (badge and button state); cart contents for 1, 2 and 6 products (data-driven); remove from the inventory page and from the cart page; cart kept after "continue shopping" and after a page reload; empty cart |
| Checkout | End-to-end purchase to the confirmation page; subtotal, 8% tax and total maths for 3 cart scenarios; field validation (first name, last name, postal code, all empty); cancel returns to the cart |

### API: Restful Booker (54 tests)

| Area | Scenarios |
|---|---|
| Authentication | Token generation and schema; unique tokens; 5 invalid-credential sets (`Bad credentials`); invalid or empty token rejected (403); delete with an invalid token leaves the booking intact; Basic auth accepted and rejected |
| Create (POST) | 5 payload variants (standard, deposit unpaid, Unicode, special characters, one night): response schema and echoed body |
| Read (GET) | By ID with schema; ID list contains the new booking; filtering by first and last name |
| Update (PUT) | Full replacement, persisted |
| Partial update (PATCH) | 3 field subsets; untouched fields preserved |
| Delete (DELETE) | 201 response, then 404 on read; full create→read→update→patch→delete lifecycle |
| Negative | Unknown, zero, negative and non-numeric IDs → 404; PUT, PATCH and DELETE of an unknown booking → 405; PUT, PATCH and DELETE without a token → 403 with no side effects; each required field missing → 500; malformed JSON → 400; empty body |
| Boundary | `totalprice` 0, 1 and 2³¹−1; first names of 1, 255 and 1000 characters; same-day stay, leap day, year rollover; decimal price stored as an integer |

> Restful Booker is a deliberately quirky practice API. The tests assert its **documented, actual**
> behaviour (for example DELETE → `201 Created`, a missing field → `500`) and name these quirks in the
> test docstrings, rather than asserting idealised REST semantics that would always fail.

## Getting started

Prerequisites: Python 3.11 or newer and Git. Java 8+ and the Allure CLI are needed only to view HTML reports locally.

```bash
git clone https://github.com/aniruddha-09/ecommerce-test-automation-framework.git
```

```bash
cd ecommerce-test-automation-framework
```

```bash
python -m venv .venv && source .venv/bin/activate
```

On Windows, activate with `.venv\Scripts\activate` instead.

```bash
pip install -r requirements.txt
```

```bash
python -m playwright install chromium
```

```bash
cp .env.example .env
```

The `.env` file is optional: every setting has a default that targets the public demo sites.

| Variable | Default | Purpose |
|---|---|---|
| `UI_BASE_URL` | `https://www.saucedemo.com` | Application under test (UI) |
| `SAUCE_PASSWORD` | public demo password | SauceDemo password |
| `UI_TIMEOUT_MS` | `10000` | Action and assertion timeout |
| `API_BASE_URL` | `https://restful-booker.herokuapp.com` | Application under test (API) |
| `BOOKER_USERNAME` / `BOOKER_PASSWORD` | public demo credentials | Restful Booker admin credentials |
| `API_TIMEOUT_S` | `30` | HTTP timeout |
| `LOG_LEVEL` | `INFO` | Framework log level |

## Running tests

Run the whole suite:

```bash
python -m pytest
```

Run the suites separately:

```bash
python -m pytest tests/ui
```

```bash
python -m pytest tests/api
```

Run in parallel:

```bash
python -m pytest -n 4
```

Select by marker:

```bash
python -m pytest -m smoke
```

```bash
python -m pytest -m "api and negative"
```

Watch the browser (headed, slowed down):

```bash
python -m pytest tests/ui --headed --slowmo 300
```

Run on another browser (install it first with `python -m playwright install firefox`):

```bash
python -m pytest tests/ui --browser firefox
```

Keep a Playwright trace for failed tests:

```bash
python -m pytest tests/ui --tracing retain-on-failure
```

## Reporting

Every run writes Allure results to `reports/allure-results` (set in `pytest.ini`). To view them:

```bash
allure serve reports/allure-results
```

Or build a static report:

```bash
allure generate reports/allure-results -o reports/allure-report --clean
```

What the report contains:

- **Overview:** totals, pass rate, duration, environment (URLs, Python, OS, browser).
- **Behaviors:** tests grouped by epic → feature → story, with severity labels.
- **Failure details:** error and call log, Allure category, and steps (`Log in as …`, `Add … to the cart`).
  UI failures include a **full-page screenshot and the URL**; API tests include every **request and response body**.
- **Timeline and durations** per test, plus captured logs.

Other outputs: `reports/logs/test_run.log` (framework log), `screenshots/` (failure screenshots), and
JUnit XML in CI.

| Overview | Behaviors |
|---|---|
| ![Allure overview](docs/images/allure-overview.png) | ![Allure behaviors](docs/images/allure-behaviors.png) |

Example failure, from a deliberately failing test used to verify reporting: the screenshot is attached inline to the failing step.

![Allure failure details](docs/images/allure-failure-details.png)

## CI/CD

`.github/workflows/tests.yml` runs on **every push, every pull request** and on manual dispatch.
A manual run can take an optional marker expression, for example `smoke`.

```
push / PR ──► api-tests ─┐
          └─► ui-tests  ─┴─► allure-report (runs even if tests failed)
```

| Job | Steps |
|---|---|
| `api-tests` | Python 3.12 with pip cache → install requirements → `pytest tests/api -n 4` → upload Allure results, JUnit XML and logs |
| `ui-tests` | Same, plus `playwright install --with-deps chromium` → `pytest tests/ui -n 4 --tracing retain-on-failure` → upload Allure results; on failure also upload **screenshots and Playwright traces** |
| `allure-report` | Merge both result sets → generate the HTML report → upload the `allure-report` artifact → write a pass/fail table to the run summary |

A failing test fails its job, so the workflow and the badge go red. CI retries a failed test once
(`--reruns 1`) to absorb outages of the shared public sandboxes. Retries are visible in Allure's
*Retries* tab, so flaky tests are not hidden. To view a CI report, download the `allure-report`
artifact and run `allure open allure-report`.

Credentials can be overridden through repository secrets (`SAUCE_PASSWORD`, `BOOKER_USERNAME`,
`BOOKER_PASSWORD`). When no secrets are set, the public demo defaults are used.

## Design decisions

- **Page "ready" locators.** SauceDemo is a single-page app: the URL changes *before* the new view renders,
  and the inventory and cart rows share `data-test="inventory-item"`. Waiting only for the URL produced a
  real race condition during development, so every page object now also waits for an element unique to that page.
- **Assertion timeout = action timeout.** `performance_glitch_user` takes about 5 s to log in, which equals Playwright's
  default `expect` timeout. Both timeouts come from `UI_TIMEOUT_MS`.
- **Third-party telemetry blocked.** SauceDemo calls an external error-tracking service (backtrace.io).
  It is not under test, so the browser context aborts those requests to cut noise and latency.
- **Self-cleaning API fixtures** (`booking_factory`) instead of shared data. Each test owns its bookings, so
  tests can run in any order and in parallel on a public, shared, periodically reset sandbox.
- **Retries only on gateway errors.** The HTTP client retries 502/503/504 and connection errors.
  A 4xx or 500 is a real result and is never retried.

## Known limitations

- Both applications are **public third-party demo sites**. Their outages, rate limits or content changes
  (Restful Booker resets its data periodically) can fail tests without any defect in the framework.
- Restful Booker performs almost no input validation, so the "negative" API tests document its actual
  behaviour (for example `500` for a missing field) rather than ideal REST error handling.
- CI runs the UI suite on Chromium only. Firefox and WebKit work through `--browser` but are not in the CI matrix.
- The Allure HTML report is published as a workflow artifact, not on GitHub Pages, so it has no run-to-run trend history.

## Future improvements

- Publish the Allure report to GitHub Pages with history and trends.
- Cross-browser matrix (Chromium, Firefox, WebKit) and mobile viewport emulation.
- Visual regression checks (for example on `visual_user`) and accessibility scans with axe-core.
- Reuse an authenticated `storage_state` so non-login UI tests can skip the login screen.
- Contract tests generated from an OpenAPI description, and API performance smoke tests with Locust or k6.
- Scheduled nightly runs with Slack or Teams notifications.
- Docker image for a fully reproducible local and CI runtime.
