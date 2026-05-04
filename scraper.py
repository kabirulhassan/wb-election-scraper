import asyncio
import csv
import json
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

PARTY_COLORS = {
    "All India Trinamool Congress": "#20C646",
    "Bharatiya Janata Party": "#FF9933",
    "Indian National Congress": "#19AAED",
    "Communist Party of India (Marxist)": "#DE0000",
    "Communist Party of India": "#DE0000",
    "Revolutionary Socialist Party": "#DE0000",
    "All India Forward Bloc": "#DE0000",
    "Independent": "#808080"
}

def get_color(party):
    for p, color in PARTY_COLORS.items():
        if p.lower() in party.lower():
            return color
    return "#CCCCCC"

def generate_html_report(all_data, filename="election_results.html"):
    seats_won = {}
    for d in all_data:
        if d["top_5"]:
            winner_party = d["top_5"][0]["Party"]
            seats_won[winner_party] = seats_won.get(winner_party, 0) + 1
            
    seats_won = dict(sorted(seats_won.items(), key=lambda item: item[1], reverse=True))

    summary_html = ""
    for party, seats in seats_won.items():
        color = get_color(party)
        summary_html += f'''
        <div class="summary-card" style="background-color: {color};">
            <h3>{party}</h3>
            <h2>{seats} Seats</h2>
        </div>
        '''

    cards_html = ""
    chart_data_list = []

    for idx, d in enumerate(all_data):
        const_name = d["const_name"]
        const_code = d["const_code"]
        top_5 = d["top_5"]
        
        table_rows = ""
        labels = []
        values = []
        colors = []
        
        total_top_5_percent = 0.0
        
        for c in top_5:
            table_rows += f'''
            <tr>
                <td>{c["Candidate"]}</td>
                <td>{c["Party"]}</td>
                <td>{c["Total Votes"]}</td>
                <td>{c["% of Votes"]}%</td>
            </tr>
            '''
            labels.append(c["Party"])
            values.append(c["% of Votes"])
            colors.append(get_color(c["Party"]))
            total_top_5_percent += float(c["% of Votes"])
            
        others_percent = max(0, 100.0 - total_top_5_percent)
        if others_percent > 0:
            labels.append("Others")
            values.append(round(others_percent, 2))
            colors.append("#EEEEEE")
            
        chart_id = f"const_{idx}"
        chart_data_list.append({
            "id": chart_id,
            "labels": labels,
            "values": values,
            "colors": colors
        })
        
        cards_html += f'''
        <div class="card">
            <div style="width: 100%; margin-bottom: 10px;">
                <h3 class="constituency-title">{const_name} ({const_code})</h3>
            </div>
            <div style="display: flex; width: 100%;">
                <div class="chart-container">
                    <canvas id="chart-{chart_id}"></canvas>
                </div>
                <div class="table-container">
                    <table>
                        <tr>
                            <th>Candidate</th>
                            <th>Party</th>
                            <th>Votes</th>
                            <th>%</th>
                        </tr>
                        {table_rows}
                    </table>
                </div>
            </div>
        </div>
        '''

    html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>West Bengal Election Results</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Inter', sans-serif;
            background-color: #f4f7f6;
            margin: 0;
            padding: 20px;
            color: #333;
        }}
        h1, h2 {{
            text-align: center;
            color: #2c3e50;
        }}
        .summary-container {{
            max-width: 1000px;
            margin: 0 auto 30px auto;
            background: #fff;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 15px;
        }}
        .summary-card {{
            text-align: center;
            padding: 20px;
            border-radius: 8px;
            color: white;
            min-width: 150px;
            flex: 1 1 auto;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }}
        .summary-card h3 {{ margin: 0 0 10px 0; font-size: 16px; }}
        .summary-card h2 {{ margin: 0; font-size: 28px; color: white; }}
        
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(600px, 1fr));
            gap: 20px;
            max-width: 1400px;
            margin: 0 auto;
        }}
        .card {{
            background: #fff;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            padding: 20px;
            display: flex;
            flex-direction: column;
        }}
        .chart-container {{
            width: 40%;
            padding-right: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .table-container {{
            width: 60%;
            display: flex;
            align-items: center;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }}
        th, td {{
            text-align: left;
            padding: 10px 8px;
            border-bottom: 1px solid #eee;
        }}
        th {{
            background-color: #f8f9fa;
            color: #555;
            font-weight: 600;
        }}
        .constituency-title {{
            margin-top: 0;
            margin-bottom: 15px;
            color: #2c3e50;
            font-size: 1.3em;
            border-bottom: 2px solid #eee;
            padding-bottom: 10px;
        }}
        
        @media print {{
            body {{
                background: white;
            }}
            .summary-container, .card {{
                box-shadow: none;
                border: 1px solid #ddd;
            }}
            .card {{
                break-inside: avoid;
            }}
            .grid {{
                display: block;
            }}
            .card {{
                margin-bottom: 20px;
            }}
        }}
    </style>
</head>
<body>

<h1>West Bengal Election Results</h1>

<div class="summary-container">
    {summary_html}
</div>

<h2>Constituency Wise Results</h2>

<div class="grid">
    {cards_html}
</div>

<script>
    const chartData = {json.dumps(chart_data_list)};
    
    window.onload = function() {{
        chartData.forEach(data => {{
            const ctx = document.getElementById('chart-' + data.id).getContext('2d');
            new Chart(ctx, {{
                type: 'pie',
                data: {{
                    labels: data.labels,
                    datasets: [{{
                        data: data.values,
                        backgroundColor: data.colors,
                        borderWidth: 1
                    }}]
                }},
                options: {{
                    responsive: true,
                    plugins: {{
                        legend: {{
                            position: 'bottom',
                            labels: {{
                                boxWidth: 12,
                                font: {{
                                    size: 10
                                }}
                            }}
                        }}
                    }}
                }}
            }});
        }});
    }};
</script>
</body>
</html>'''

    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"HTML report generated at {{filename}}")


async def fetch_constituency(page, context, const_code, const_name, writer):
    url = f"https://results.eci.gov.in/ResultAcGenMay2026/Constituencywise{const_code}.htm"
    # We create a new page for each request to allow concurrency, or use the passed page if sequential
    # For stability, we'll do sequential here to avoid Akamai rate limits
    await page.goto(url, wait_until="networkidle")
    html = await page.content()
    soup = BeautifulSoup(html, "html.parser")
    
    table = soup.find("table")
    if not table:
        print(f"No table found for {const_name}")
        return
    
    rows = table.find_all("tr")
    candidates = []
    
    # Skip header
    for row in rows[1:]:
        cols = row.find_all(["td", "th"])
        if len(cols) >= 7 and cols[0].name == "td":
            # S.N., Candidate, Party, EVM, Postal, Total, %
            try:
                candidate = cols[1].text.strip()
                party = cols[2].text.strip()
                total_votes = int(cols[5].text.strip())
                percent_votes = float(cols[6].text.strip())
                
                if party.lower() != "none of the above" and candidate.lower() != "nota":
                    candidates.append({
                        "Candidate": candidate,
                        "Party": party,
                        "Total Votes": total_votes,
                        "% of Votes": percent_votes
                    })
            except ValueError:
                continue

    # Sort candidates by total votes descending
    candidates.sort(key=lambda x: x["Total Votes"], reverse=True)
    
    # Get top 5
    top_5 = candidates[:5]
    for i, c in enumerate(top_5):
        writer.writerow([
            const_name,
            const_code,
            i + 1,
            c["Party"],
            c["Candidate"],
            c["Total Votes"],
            c["% of Votes"]
        ])
    print(f"Scraped {const_name} ({const_code})")
    return {
        "const_name": const_name,
        "const_code": const_code,
        "top_5": top_5
    }


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        page = await context.new_page()
        
        # Go to main page to get constituencies
        await page.goto("https://results.eci.gov.in/ResultAcGenMay2026/partywiseresult-S25.htm", wait_until="networkidle")
        html = await page.content()
        soup = BeautifulSoup(html, "html.parser")
        
        select = soup.find("select", {"name": "state"})
        if not select:
            print("Could not find constituency select dropdown!")
            await browser.close()
            return
            
        options = select.find_all("option")
        constituencies = []
        for opt in options:
            val = opt.get("value")
            name = opt.text.strip()
            if val and name and name != "Select Constituency":
                constituencies.append((val, name))
                
        print(f"Found {len(constituencies)} constituencies. Starting scraping...")
        
        all_data = []
        with open("wb_top5_parties_constituency_wise.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Constituency", "Constituency Code", "Rank", "Party", "Candidate", "Total Votes", "% of Votes"])
            
            for code, name in constituencies:
                try:
                    data = await fetch_constituency(page, context, code, name, writer)
                    if data:
                        all_data.append(data)
                except Exception as e:
                    print(f"Error scraping {name} ({code}): {e}")
                    
        await browser.close()
        print("Scraping completed! Generating HTML report...")
        generate_html_report(all_data)
        print("Done!")

if __name__ == "__main__":
    asyncio.run(main())
