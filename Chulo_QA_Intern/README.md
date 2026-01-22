# Registration Form Automation (Selenium + pytest)

Demo under test: `https://chulo-solutions.github.io/qa-internship/`

## Setup (Windows / PowerShell)

```powershell
cd "C:\Users\ACER\OneDrive\Desktop\Chulo_QA_Intern"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run tests

```powershell
py -m pytest -q
```

## Notes

- Tests use `webdriver-manager` to auto-download a compatible ChromeDriver.
- Locators are resilient (based on nearby label text) so the tests don’t depend on specific `id` values.
