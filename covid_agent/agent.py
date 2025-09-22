import datetime
import pandas as pd
from zoneinfo import ZoneInfo
from google.adk.agents import Agent

_country_data_cache = None 
_historical_cache = {}  

def load_countries_data() -> pd.DataFrame:
    
    global _country_data_cache
    if _country_data_cache is not None:
        return _country_data_cache
    try:
        df = pd.read_csv('covid_agent/sample_data.csv')
        df['Country'] = df['Country'].str.lower()
        countries = df['Country'].unique()

        country_df = pd.DataFrame({
            'location': countries,
            'iso_code': '',
            'population': 10000000 
        })
        _country_data_cache = country_df
        return country_df
    except Exception as e:
        print(f"Error loading countries: {e}")
        _country_data_cache = pd.DataFrame(columns=['location', 'iso_code', 'population'])
        return _country_data_cache

def fetch_current_covid_data(country: str) -> dict:

    try:
        df = pd.read_csv('covid_agent/sample_data.csv')
        df['Date_reported'] = pd.to_datetime(df['Date_reported'])
        
        country_data = df[df['Country'].str.lower() == country.lower()]
        if country_data.empty:
            return None
        
        latest_data = country_data.sort_values(by='Date_reported', ascending=False).iloc[0]
        
        return {
            'location': latest_data['Country'],
            'iso_code': '',
            'population': 10000000, # Placeholder
            'total_cases': int(latest_data['Cumulative_cases']),
            'active_cases': 0, # Not available in sample data
            'total_deaths': int(latest_data['Cumulative_deaths']),
            'total_recovered': 0, # Not available in sample data
            'last_updated': latest_data['Date_reported'].strftime('%Y-%m-%d'),
            'cases_per_capita': (latest_data['Cumulative_cases'] / 10000000 * 100000)
        }
    except Exception as e:
        print(f"Error fetching current data for {country}: {e}")
        return None

def fetch_historical_data(country: str, days: int = 35) -> list:

    cache_key = f"{country}_{days}"
    if cache_key in _historical_cache:
        return _historical_cache[cache_key]
    try:
        df = pd.read_csv('covid_agent/sample_data.csv')
        df['Date_reported'] = pd.to_datetime(df['Date_reported'])
        
        country_data = df[df['Country'].str.lower() == country.lower()].sort_values(by='Date_reported')
        
        historical = []
        for _, row in country_data.tail(days).iterrows():
            historical.append({
                'date': row['Date_reported'].strftime('%Y-%m-%d'),
                'total_cases': int(row['Cumulative_cases']),
                'new_cases': int(row['New_cases'])
            })
        
        _historical_cache[cache_key] = historical
        return historical
    except Exception as e:
        print(f"Error fetching historical data for {country}: {e}")
        return []

def fetch_vaccination_data(country: str) -> dict:
    return {'vaccination_rate': 0, 'total_vaccinated_rate': 0, 'last_updated': ''}

def fetch_covid_data_from_api(query: str) -> dict:
    try:
        countries_df = load_countries_data()
        
        query_lower = query.lower().strip()
        match_row = countries_df[countries_df['location'].str.lower() == query_lower]
        if match_row.empty:
            aliases = {
                'usa': 'united states of america',
                'us': 'united states of america',
                'uk': 'united kingdom',
                'england': 'united kingdom'
            }
            query_lower = aliases.get(query_lower, query_lower)
            match_row = countries_df[countries_df['location'].str.lower() == query_lower]
        if match_row.empty:
            return None
        
        country = match_row.iloc[0]['location']
        
        current_data = fetch_current_covid_data(country)
        if not current_data:
            return None
        
        vac_data = fetch_vaccination_data(country)
        
        historical = fetch_historical_data(country, days=35)
        weekly_cases = []
        if historical:
            for i in range(0, len(historical), 7):
                week_cases = sum([h.get('new_cases', 0) for h in historical[i:i+7]])
                weekly_cases.append(week_cases)
            weekly_cases = weekly_cases[:5]
        
        return {
            "total_cases": current_data['total_cases'],
            "active_cases": current_data['active_cases'],
            "total_deaths": current_data['total_deaths'],
            "vaccination_rate": vac_data['vaccination_rate'],
            "booster_rate": vac_data['total_vaccinated_rate'] - vac_data['vaccination_rate'],
            "last_updated": current_data['last_updated'],
            "weekly_cases": weekly_cases or [0] * 5,
            "population": current_data['population'],
            "cases_per_capita": current_data['cases_per_capita']
        }
    except Exception as e:
        print(f"Error in fetch_covid_data_from_api: {e}")
        return None

def get_covid_data(query: str) -> dict:
    data = fetch_covid_data_from_api(query)
    if data:
        return {
            "status": "success",
            "report": (
                f"COVID-19 data for {query.title()} "
                f"(Population: {data['population']:,}; Source: Local CSV, last updated {data['last_updated']}): "
                f"Total cases: {data['total_cases']:,} ({data['cases_per_capita']:.1f} per 100k), "
                f"Total deaths: {data['total_deaths']:,}."
            ),
        }
    else:
        return {
            "status": "error",
            "error_message": f"COVID-19 data for '{query}' is not available. Try 'United States of America', 'India', 'Brazil', or 'United Kingdom'.",
        }

def get_covid_trend(query: str) -> dict:
    """Retrieves the trend of COVID-19 cases over the last 5 weeks for a specified country."""
    data = fetch_covid_data_from_api(query)
    if data:
        weeks = [f"Week {i+1}" for i in range(len(data['weekly_cases']))]
        chart = {
            "type": "line",
            "data": {
                "labels": weeks,
                "datasets": [{
                    "label": f"Weekly Cases in {query.title()}",
                    "data": data["weekly_cases"],
                    "borderColor": "#007bff",
                    "backgroundColor": "rgba(0, 123, 255, 0.1)",
                    "fill": True
                }]
            },
            "options": {
                "responsive": True,
                "scales": {
                    "y": {"beginAtZero": True, "title": {"display": True, "text": "Cases"}},
                    "x": {"title": {"display": True, "text": "Weeks"}}
                }
            }
        }
        trend = "increasing" if data["weekly_cases"] and data["weekly_cases"][-1] > data["weekly_cases"][0] else "decreasing"
        return {
            "status": "success",
            "report": f"The trend in {query.title()} shows {trend} cases over the last 5 weeks (Source: Local CSV).",
            "chart": chart
        }
    else:
        return {
            "status": "error",
            "error_message": f"COVID-19 trend data for '{query}' is not available.",
        }

def compare_covid_data(query1: str, query2: str) -> dict:
    """Compares COVID-19 data between two countries."""
    data1 = fetch_covid_data_from_api(query1)
    data2 = fetch_covid_data_from_api(query2)
    if data1 and data2:
        chart = {
            "type": "bar",
            "data": {
                "labels": ["Total Cases", "Total Deaths", "Cases per 100k"],
                "datasets": [
                    {
                        "label": query1.title(),
                        "data": [data1["total_cases"], data1["total_deaths"], data1["cases_per_capita"]],
                        "backgroundColor": "rgba(0, 123, 255, 0.5)"
                    },
                    {
                        "label": query2.title(),
                        "data": [data2["total_cases"], data2["total_deaths"], data2["cases_per_capita"]],
                        "backgroundColor": "rgba(255, 99, 132, 0.5)"
                    }
                ]
            },
            "options": {
                "responsive": True,
                "scales": {
                    "y": {"beginAtZero": True, "title": {"display": True, "text": "Value"}}
                }
            }
        }
        return {
            "status": "success",
            "report": (
                f"Comparison between {query1.title()} and {query2.title()} (Source: Local CSV):\n"
                f"{query1.title()}: {data1['total_cases']:,} total cases ({data1['cases_per_capita']:.1f} per 100k).\n"
                f"{query2.title()}: {data2['total_cases']:,} total cases ({data2['cases_per_capita']:.1f} per 100k)."
            ),
            "chart": chart
        }
    else:
        return {
            "status": "error",
            "error_message": f"Data not available for one or both countries: '{query1}', '{query2}'.",
        }

def get_last_updated(query: str) -> dict:
    """Returns the last updated date for COVID-19 data in a specified country."""
    data = fetch_covid_data_from_api(query)
    if data:
        report = (
            f"The COVID-19 data for {query.title()} was last updated on "
            f"{data['last_updated']} (Source: Local CSV)"
        )
        return {"status": "success", "report": report}
    else:
        return {
            "status": "error",
            "error_message": f"Sorry, I don't have data for {query}.",
        }

root_agent = Agent(
    name="covid_global_analytics_agent",
    model="gemini-2.0-flash",
    description=(
        "Agent to provide detailed insights and analytics on global COVID-19 data for all countries, "
        "including trends, comparisons between countries, and vaccination progress using public datasets."
    ),
    instruction=(
        "You are a helpful agent who answers complex user questions about global COVID-19 data for countries, "
        "including trends, comparisons between regions, and vaccination progress. "
        "Fetch data from the local CSV file. Provide clear, concise responses "
        "with key metrics (including per capita), mention data sources and limitations. "
        "Encourage queries like 'United States of America', 'India', or 'Brazil'. "
        "Offer to generate charts for trends and comparisons when appropriate."
    ),
    tools=[
        get_covid_data, 
        get_covid_trend, 
        compare_covid_data, 
        get_last_updated
    ],
)
