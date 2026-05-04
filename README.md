# West Bengal Election Scraper

A Python script to scrape the 2026 West Bengal Assembly Election results from the Election Commission of India (ECI) website. 

It fetches the top 5 candidates for all 294 constituencies and generates:
1. `wb_top5_parties_constituency_wise.csv`: A raw data file containing the constituency-wise results.
2. `election_results.html`: A beautiful, standalone HTML report with a state-wide summary, constituency data tables, and interactive pie charts.

## Prerequisites

- Python 3.8+
- [Playwright](https://playwright.dev/python/)
- [BeautifulSoup4](https://pypi.org/project/beautifulsoup4/)

## Setup Instructions

1. **Clone the repository** (if you haven't already):
   ```bash
   git clone https://github.com/kabirulhassan/wb-election-scraper.git
   cd wb-election-scraper
   ```

2. **Create a virtual environment**:
   ```bash
   python3 -m venv venv
   ```

3. **Activate the virtual environment**:
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```

4. **Install the required packages**:
   ```bash
   pip install playwright beautifulsoup4
   ```

5. **Install Playwright browsers**:
   ```bash
   playwright install chromium
   ```

## How to Run

With your virtual environment activated, simply run the Python script:

```bash
python scraper.py
```

The script will launch a browser window (Chromium) to bypass anti-scraping measures and sequentially fetch data for all 294 constituencies. Please be patient as the process takes a few minutes to complete. 

Once finished, you will find `wb_top5_parties_constituency_wise.csv` and `election_results.html` in your directory. 

You can double-click `election_results.html` to open it in any web browser and view the data!
