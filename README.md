# NEXORA

<p align="center">
  <img src="logo.png" alt="NEXORA Logo" width="250"/>
</p>

### *The Intelligent, Hands-Free Input Autofill & Web Test Runner*

**NEXORA** is a smart, automated tool designed to eliminate the tedious chore of filling out web forms and input fields during testing. Whether you are debugging a complex multi-step signup process, validating dynamic forms, or QA-testing custom components, NEXORA does it all for you automatically.

Unlike basic browser autofills that only recognize standard fields, NEXORA inspects, understands, generates context-aware mock data (including localized Indian formats and file uploads), types naturally to trigger React/Vue states, takes visual screenshots, and saves detailed test reports.

---

## How NEXORA Works (In 5 Simple Steps)

```mermaid
graph TD
    A[1. Launch Page] -->|Playwright Browser| B[2. Scan DOM Elements]
    B -->|Find Fields & Labels| C[3. Smart Classifier]
    C -->|Identify Data Intent| D[4. Smart Generator]
    D -->|Generate Fake/Mock Data| E[5. Interactive Filler]
    E -->|Simulate User Actions| F[6. Take Screenshot & Save Report]
```

1. **Launch & Wait**: NEXORA opens a chromium browser and navigates to your target URL. It pauses and lets you interact with the page (e.g., click a "+ Add Product" button or open a modal) until the form you want to fill is fully visible.
2. **Scan**: Once you press Enter, NEXORA inspects the page to find every input field, select dropdown, checkbox, radio button, and hidden file uploader.
3. **Classify**: It maps the scanned fields to identify what kind of data they need by reading their IDs, labels, placeholders, and accessibility (aria) hints.
4. **Generate**: It dynamically generates realistic mock data. It has built-in support for:
   * **General fields:** Names, emails, passwords, dates, numbers, paragraphs.
   * **Localized Indian fields:** GST numbers, PAN cards, Aadhaar numbers, Indian mobile numbers.
   * **Files:** Contextual mock files (e.g., uploading a `.pdf` or a `.jpg` based on the field constraints).
5. **Fill & Report**: It fills the form mimicking authentic user typing (triggering state managers like React/Vue). Finally, it snaps a full-page screenshot and exports a structured JSON report showing what worked and what failed.

---

## Key Features

* **Smart Classification Engine**: Automatically detects complex fields using heuristic matching (labels, placeholders, previous sibling text).
* **Robust File Upload Handling**: Automatically detects if an input expects a document or a profile picture, fetches a mock file from your `uploads/` cache, and uploads it.
* **Custom Dropdown Interaction**: Can click custom-styled dropdown buttons, wait for their animations, and select options seamlessly.
* **React/Vue State Friendly**: Uses Playwright's `press_sequentially` to ensure inputs trigger change handlers, custom validations, and frameworks correctly.
* **Constraint Awareness**: Respects field limitations like `minLength` and `maxLength` (e.g., scaling paragraph lengths so validators don't complain).

---

## Getting Started

### Prerequisites
Ensure you have **Python 3.8+** installed on your system.

### Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd FormAutomatorTester
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers:**
   NEXORA uses Playwright to drive the browser. Run this command to install the required browser binaries:
   ```bash
   playwright install chromium
   ```

### Running NEXORA

Simply run the application:
```bash
python app.py
```

**Step-by-Step CLI Walkthrough:**
1. Enter the URL of the page you want to test.
2. The Chromium browser will open.
3. Perform any manual setup in the browser if needed (e.g., log in, navigate, or open a pop-up modal).
4. Go back to your terminal and **press Enter**.
5. Watch NEXORA scan, classify, generate data, and autofill the entire screen in real-time.
6. The browser will close, and your report/screenshots will be generated inside the `reports/` folder.

---

## Configuration (`config/settings.py`)

You can customize NEXORA's behavior by editing the `config/settings.py` file:

* **`HEADLESS`**: Set to `True` if you want NEXORA to run silently in the background without opening a visible browser window (perfect for CI/CD pipelines).
* **`BROWSER_TIMEOUT`**: Set the maximum wait time for web elements to render.
* **`DUMMY_FILES`**: Customize the map of file uploads to point to your specific testing PDFs, text documents, or images.

---

## Project Structure

```bash
├── app.py                     # Main application entrypoint
├── requirements.txt           # Python dependencies
├── config/
│   └── settings.py            # Global settings & constants
├── scanner/
│   └── form_scanner.py        # DOM scanning scripts & element discovery
├── classifier/
│   └── field_classifier.py    # Heuristics & RegEx matching rules
├── generators/
│   └── data_generator.py      # Faker integration & constraint processing
├── filler/
│   └── form_filler.py         # Human-like interaction (clicks, typing, uploads)
└── uploads/                   # Storage folder for files to upload during tests
```

## Contributing

Contributions are welcome! If you have suggestions for improvements, new features, or bug fixes, feel free to open an issue or submit a pull request to help make NEXORA even better.

---

*Made with love to save hours of manual form testing.*
