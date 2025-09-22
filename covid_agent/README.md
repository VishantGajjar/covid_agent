# COVID-19 Analytics Agent

This document describes how to set up a development environment to run the COVID-19 Analytics Agent. This agent is built using the Google Agent Development Kit (ADK) and provides insights into global COVID-19 data based on a local CSV file.

## Prerequisites

- Python 3.7+
- Git
- A `sample_data.csv` file located in the `covid_agent/` directory. This file should contain columns like `Country`, `Date_reported`, `Cumulative_cases`, and `Cumulative_deaths`.

## Setup and Installation

Follow these steps to set up a local development environment for the agent.

1.  **Clone the repository:**

    ```bash
    # Replace with your repository's URL
    git clone https://github.com/your-username/your-repo.git
    cd your-repo
    ```

2.  **Create and activate a virtual environment:**

    It's highly recommended to work inside a virtual environment to avoid conflicts with system-wide packages.

    ```bash
    # On Windows
    python -m venv .venv
    .venv\Scripts\activate

    # On macOS/Linux
    python3 -m venv .venv
    source .venv/bin/activate
    ```

3.  **Install dependencies:**

    The agent requires the Google ADK and pandas. You can install them using pip. It's best to create a `requirements.txt` file for this.

    **`requirements.txt`:**

    ```
    google-adk
    pandas
    ```

    Install the packages:

    ```bash
    pip install -r requirements.txt
    ```

## Running the Agent

You can run the agent using the Agent Development Kit's command-line tool. This will start an interactive console where you can chat with the agent.

```bash
adk run covid_agent/agent.py
```

## Example Usage

Once the agent is running, you can ask it questions to get COVID-19 statistics and trends.

### Get Latest Data

**You:** `What is the latest COVID data for India?`

### Get Case Trends

**You:** `Show me the trend for COVID cases in Brazil.`

### Compare Two Countries

**You:** `Compare COVID data between the United States of America and the United Kingdom.`

    ```bash
    > **Note:** The agent's knowledge is limited to the data within the `sample_data.csv` file. Ensure the file is present and correctly formatted.
