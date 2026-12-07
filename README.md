

# Automated Website Testing Framework

A Python-based automated website testing framework built using **Pytest** and **Playwright**. It performs browser-based tests to check website functionality, identify issues, and generate detailed test reports.

The framework supports automated testing of page loading, navigation, links, images, forms, and other important website elements. It also includes a bundled demo website for running tests locally.

---

## Project Overview

The Automated Website Testing Framework is designed to simplify website testing by automating common testing activities.

Instead of manually checking every website feature, the framework uses browser automation to execute test cases, validate expected behaviour, and report the results.

### Main Objectives

- Automate website functionality testing.
- Validate website navigation and page elements.
- Identify broken links and missing images.
- Test forms and important website components.
- Detect JavaScript errors where supported by the tests.
- Generate detailed HTML and JSON test reports.
- Capture screenshots when tests fail.

---

## Screenshots

### Demo Website

![Demo Website](screenshots/demo-website.png)

### Automated Test Results

![Test Results](screenshots/test-results.png)

---

## Key Features

- **Browser Automation:** Uses Playwright to interact with websites through a real browser.
- **Automated Test Execution:** Uses Pytest to organize and execute test cases.
- **Navigation Testing:** Checks website pages and navigation links.
- **Link Validation:** Identifies broken or invalid links.
- **Image Validation:** Checks whether website images load correctly.
- **Form Testing:** Tests website forms and their expected behaviour.
- **Page Validation:** Checks page titles and important website elements.
- **JavaScript Error Detection:** Identifies JavaScript errors where supported.
- **HTML Reports:** Generates readable reports containing test results.
- **JSON Reports:** Stores structured test execution results.
- **Failure Screenshots:** Captures screenshots when tests fail.
- **Demo Website:** Includes a local demo website for testing without depending on an external website.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pytest | Test execution and test management |
| Playwright | Browser automation |
| Chromium | Browser used for automated testing |
| HTML | Demo website and HTML reports |
| JSON | Structured test results |
| Git and GitHub | Version control and project hosting |

---

## Project Structure

```text
automated-website-testing-framework/
│
├── config/
│   └── Configuration files
│
├── demo_site/
│   └── Local demo website
│
├── reports/
│   └── html_reports/
│
├── screenshots/
│   ├── demo-website.png
│   └── test-results.png
│
├── test_results/
│   └── JSON test results
│
├── tests/
│   └── Automated test cases
│
├── utilities/
│   └── Helper functions
│
├── main.py
├── conftest.py
├── pytest.ini
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Sara-png-ops/automated-website-framework.git
```

### 2. Navigate to the Project Folder

```bash
cd automated-website-framework
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Install Playwright Browser

```bash
playwright install chromium
```

---

## Running the Tests

### Run the Framework

```bash
python main.py
```

### Run Tests Using Pytest

```bash
python -m pytest -v
```

### Run Tests with a Specific URL

```bash
python main.py --url https://example.com
```

### Run Tests with a Custom Page Limit

```bash
python main.py --pages 5
```

### Run Tests in Headed Browser Mode

```bash
python main.py --headed
```

### Run Tests Using Firefox

```bash
python main.py --browser firefox
```

### Run Specific Tests

```bash
python -m pytest -k links
```

### Run Unit Tests

```bash
python -m pytest -m unit
```

---

## Running the Local Demo Website

The project includes a bundled demo website that can be used to test the framework locally.

Open a terminal in the project directory and execute:

```bash
python -m http.server 8000 --directory demo_site
```

Open the following address in your browser:

```text
http://localhost:8000
```

Keep the terminal running while accessing the demo website.

The local website provides pages and elements that can be used to test the framework without requiring an external website.

---

## Test Results

The framework was successfully executed against the bundled demo website.

**Latest recorded test execution: 8 December 2026**

| Test Metric | Result |
|---|---:|
| Total Tests | 38 |
| Passed | 38 |
| Failed | 0 |
| Errors | 0 |
| Skipped | 0 |

### Execution Summary

- All 38 automated tests passed.
- No failed tests were reported.
- No execution errors were reported.
- No tests were skipped.

<details>
<summary>Test Execution Result</summary>

```text
Total: 38
Passed: 38
Failed: 0
Errors: 0
Skipped: 0
```

</details>

---

## Reports

The framework generates test reports to help users understand the results of automated execution.

### HTML Reports

HTML reports provide a readable summary of test execution, including test outcomes.

Location:

```text
reports/html_reports/
```

### JSON Reports

JSON reports store structured test execution results.

Location:

```text
test_results/
```

### Failure Screenshots

Screenshots can be captured when a test fails, helping with debugging and issue identification.

---

## Test Coverage

The framework includes automated checks for important website functionality, including:

| Testing Area | Description |
|---|---|
| Page Loading | Checks whether website pages load successfully |
| Page Titles | Validates page titles |
| Navigation | Tests navigation links and page movement |
| Links | Identifies broken or invalid links |
| Images | Checks image loading |
| Forms | Tests form elements and behaviour |
| Page Elements | Validates important website components |
| JavaScript | Checks for JavaScript errors where supported |
| Reports | Generates test execution reports |

---

## Configuration

The framework can be configured to customize test execution and target website settings.

Configuration options may include:

- Target website URL
- Browser selection
- Maximum number of pages
- Headed or headless execution
- Report generation settings
- Screenshot settings

---

## Troubleshooting

### Playwright Browser Not Found

Run:

```bash
playwright install chromium
```

### Dependencies Missing

Run:

```bash
pip install -r requirements.txt
```

### Virtual Environment Activation Issue

For Windows PowerShell, if script execution is blocked, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Local Demo Website Not Opening

Make sure the local server is running:

```bash
python -m http.server 8000 --directory demo_site
```

Then visit:

```text
http://localhost:8000
```

---

## Limitations

- Test results depend on the accessibility and structure of the target website.
- Some websites may restrict automated browser access.
- Dynamic websites may require additional test configuration.
- The framework's checks are limited to the functionality implemented in its test cases.

---

## Future Enhancements

Possible future improvements include:

- Integration with GitHub Actions for continuous testing.
- Cross-browser testing with Chromium, Firefox, and WebKit.
- More advanced form validation.
- Expanded test coverage for dynamic web applications.
- Improved reporting and test result visualization.
- Integration with additional testing and monitoring tools.

---

## Author

**Sara Subhan**

B.Tech Computer Science and Engineering

GitHub: [Sara-png-ops](https://github.com/Sara-png-ops)

Project Repository: [Automated Website Testing Framework](https://github.com/Sara-png-ops/automated-website-framework)

---

## License

This project is developed for educational and academic purposes.


