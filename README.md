# Ops Campaign Automation Script (web agent)

This repository contains a Python script built with Playwright to automate repetitive tasks within digital advertising platforms, specifically for updating campaign properties and adding third-party measurement vendors.

**Disclaimer:** This script is provided as-is for educational purposes and personal use. It interacts with web interfaces, which are subject to change. 

## Features

* **Session Persistence:** Saves and loads browser session state (`auth.json`) to avoid repeated manual logins.

* **Autonomous Decision Making:** The agent checks the current state of "Exposure Logs" and only interacts if an update is required, reducing bot-detection risk.

* **Bulk Campaign Updates:** Iterates through a list of campaign IDs to:
    * Enable a specific tracking feature (e.g., "Data Logging").
    * Add multiple third-party measurement vendors.
* **Robust UI Interaction:** Utilizes Playwright's modern selectors (e.g., `get_by_role`, `filter(has_text=...)`) for better resilience against minor UI changes.
* **Execution Summary:** Provides a clear report of successful and failed campaign updates.

## Getting Started

### Prerequisites

* Python 3.8+
* `pip` (Python package installer)

### Installation

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/your-username/adops-playwright-automation.git](https://github.com/your-username/adops-playwright-automation.git)
    cd adops-playwright-automation
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate # On Windows: `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Install Playwright browser binaries:**
    ```bash
    playwright install
    ```

### Configuration

Before running the script, you need to configure `config.py`.

1.  **Open `config.py`** and update the following variables:
    * `BASE_URL`: The base URL of the advertising platform you are automating (e.g., `https://example-dsp.com/app/dashboard`).
    * `USER_IDENTIFIER`: A unique text string that appears in your user/account menu after logging in (e.g., your username, account name, or a specific part of the header text). This helps the script identify your user context.

2.  **Adjust Selectors (if necessary):** The script contains selectors like `page.locator("div.row, .form-group").filter(has_text="Enable Data Logs").last` or `page.get_by_role("textbox", name="Select Vendor (Max 5)")`. You may need to inspect the HTML of your target platform using your browser's developer tools and adjust these selectors to match your specific UI.

### How to Run

1.  **Ensure your virtual environment is active.**
2.  **Run the script:**
    ```bash
    python automation_script.py
    ```

3.  **Follow the prompts:**
    * Enter the target account name/ID.
    * Enter campaign IDs (comma-separated).
    * Enter vendors to add (comma-separated, or press Enter to skip).

4.  **Initial Login:** The first time you run the script, or if your session expires, a browser window will open. You will need to manually log in and complete any MFA/SSO steps. The script will wait for you to do so. Once logged in, it will save your session to `auth.json` (which is in `.gitignore`).

5.  **Monitor the Process:** The script will print its progress to the console, detailing each campaign's status.

6.  **Review Summary:** After all campaigns are processed, an execution summary will be displayed.

## Customization

* **Adding new automation tasks:** You can extend the `process_campaign` function or add new functions to perform other actions (e.g., modifying budgets, setting targeting options).
* **Error Logging:** Consider integrating a proper logging library (like Python's `logging` module) to save detailed success/failure reports to a file.
* **Parallel Processing:** For very large numbers of campaigns, Playwright contexts could be used to run multiple browser instances in parallel (advanced).

## Contributing

Feel free to fork this repository, adapt it to your specific needs, and contribute improvements!
