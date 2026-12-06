# Automated Website Testing Framework

A Python framework that checks a website's page loads, titles, links and elements in a real browser, using **pytest** and **Playwright**. It writes HTML and JSON reports and takes a screenshot when a browser test fails.

It includes a small demo site, so a first run needs no external website.

## Installation

Requires Python 3.9 or newer.

```bash
git clone https://github.com/<your-username>/automated-website-testing-framework.git
cd automated-website-testing-framework
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
```

On Linux, if the browser reports missing libraries: `python -m playwright install --with-deps chromium`.

## Execution

Run all commands from the project root.

```bash
python main.py                                   # test the bundled demo site
python main.py --url https://your-site.example   # test your own site
python main.py --url https://your-site.example --pages "/,/about"
python main.py --headed                          # show the browser
python main.py --browser firefox                 # install that browser first
python main.py -k links                          # extra arguments go to pytest
python main.py -m unit                           # tests that need no browser
pytest                                           # plain pytest also works
```

Only test websites you own or have permission to test.

## Configuration

Set environment variables to override the defaults in `config/settings.py`.

| Variable | Default (demo / your site) | Purpose |
|---|---|---|
| `BASE_URL` | empty (demo) | Website to test |
| `TEST_PAGES` | three demo pages / `/` | Comma-separated paths |
| `BROWSER_NAME` | `chromium` | `chromium`, `firefox` or `webkit` |
| `HEADLESS` | `true` | `false` shows the window |
| `TIMEOUT_MS` | `15000` | Browser and link timeout |
| `MAX_LOAD_SECONDS` | `5` | Page load limit |
| `EXPECTED_TITLE` | `Demo Site` / any non-empty | Text every title must contain |
| `REQUIRED_SELECTORS` | `header,nav,main h1,footer` / `body` | CSS selectors that must be visible |
| `FORM_PAGE` | `/contact.html` / skipped | Page containing a form |
| `FORM_SELECTORS` | demo fields / skipped | Controls that must be visible and enabled |
| `CHECK_EXTERNAL_LINKS` | `false` | Also request off-site links |
| `BROWSER_EXECUTABLE_PATH` | empty | Use a specific browser binary |

Selector lists are split on commas, so a single selector cannot contain a comma. `.env` files are not loaded automatically.

Example (macOS/Linux):

```bash
EXPECTED_TITLE="Acme" REQUIRED_SELECTORS="header,footer" python main.py --url https://your-site.example
```

PowerShell: `$env:EXPECTED_TITLE="Acme"; python main.py --url https://your-site.example`

## Architecture

```
main.py / pytest
      |
tests/conftest.py ── config/settings.py      (configuration)
      |           ── utilities/demo_server    (local demo site)
      |           ── utilities/browser_manager (browser, one fresh context per test)
      |
tests/test_*.py  ── utilities/validators      (page checks)
      |
pytest hooks     ── utilities/screenshot      (on failure)  -> screenshots/
                 ── utilities/report_generator (end of run) -> reports/html_reports/, test_results/
                    utilities/logger                        -> logs/framework.log
```

| Path | Contents |
|---|---|
| `config/` | Settings and paths |
| `utilities/` | Browser, validation, screenshot, report, logging and demo server modules |
| `tests/` | Test cases and shared fixtures |
| `demo_site/` | Three static pages used as the default target |
| `reports/html_reports/` | HTML reports |
| `test_results/` | JSON results |
| `screenshots/`, `logs/` | Failure screenshots and log file |

## Test cases

"Per page" tests run once for each path in `TEST_PAGES`.

| ID | File | Test | Passes when |
|---|---|---|---|
| PL-1 | `test_page_load.py` | Success status (per page) | HTTP status below 400 |
| PL-2 | `test_page_load.py` | Load time (per page) | Within `MAX_LOAD_SECONDS` |
| PL-3 | `test_page_load.py` | Script errors (per page) | No uncaught JavaScript errors |
| PT-1 | `test_page_title.py` | Expected title (per page) | Non-empty and contains `EXPECTED_TITLE` |
| PT-2 | `test_page_title.py` | Unique titles | No two pages share a title |
| LK-1 | `test_links.py` | Broken links (per page) | Every checked link returns below 400 |
| LK-2 | `test_links.py` | Anchors (per page) | Every `#fragment` has a target |
| EV-1 | `test_element_validation.py` | Required elements (per page) | All selectors are visible |
| EV-2 | `test_element_validation.py` | Images (per page) | All load and have an `alt` attribute |
| EV-3 | `test_element_validation.py` | Form controls | Visible and enabled |
| EV-4 | `test_element_validation.py` | Demo form submission | Confirmation appears (demo site only) |
| FW | `test_framework.py` | Framework self-tests | URL building, settings, reports and defect detection work |

The self-tests always use local content, but they run alongside your site tests. To leave them out:
`python main.py --url https://your-site.example --ignore=tests/test_framework.py`

## Reports

Every run that executes tests creates:

- `reports/html_reports/report_<timestamp>.html`: open it in any browser. It shows totals, each outcome, duration, error details and screenshot links.
- `test_results/results_<timestamp>.json`: the same data for other tools.

Screenshot links are relative, so keep `reports/` and `screenshots/` together when sharing. Generated files are ignored by Git. Delete old ones whenever you like.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Missing dependency` or `ModuleNotFoundError` | Activate the virtual environment, then `pip install -r requirements.txt` |
| `Executable doesn't exist` / `BrowserStartError` | `python -m playwright install chromium` |
| Missing shared libraries (Linux) | `python -m playwright install --with-deps chromium` |
| `ERR_NAME_NOT_RESOLVED` or connection refused | Check the URL, network, proxy and VPN |
| Timeouts on a slow site | Raise `TIMEOUT_MS` and `MAX_LOAD_SECONDS` |
| Link failures with HTTP 403 or 429 | Some sites block automated requests; check the link by hand |
| `Invalid configuration` | Correct the variable named in the message |
| Title or element failures on your site | Set `EXPECTED_TITLE` and `REQUIRED_SELECTORS` to match it |

## Limitations

- Pages are listed explicitly; the framework does not crawl a site.
- Links that need a login may be reported as broken.
- Tests run one at a time.
