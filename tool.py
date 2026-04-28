import json
from pydantic import BaseModel
from typing import List, Callable
from openai import OpenAI
from dotenv import load_dotenv
import os
from bs4 import BeautifulSoup
import requests
import time
import re
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()
apikey = os.getenv("OPEN_AI_KEY")

# Tool class definition

# Define function for fetching stock prices from a website
def fetch_stock_price(stock_names: list[str]) -> list[dict]:
    """
    Fetches the stock price of given stock names from an online source.

    Parameters:
    stock_names (list): A list of stock ticker symbols to fetch prices for.

    Returns:
    list: A list of dictionaries containing stock names and their respective prices.
    """
    return_list = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
    }
    
    for stock in stock_names:
        url = f"https://www.screener.in/company/{stock}/"
        try:
            response = requests.get(url, headers=headers)
            if response.status_code != 200:
                print(f"Failed to fetch data for {stock} (Status Code: {response.status_code})")
                continue  
            
            soup = BeautifulSoup(response.content, 'html.parser')
            price_text = soup.find(string=lambda text: text and '₹' in text)
            
            if price_text:
                match = re.search(r'₹\s?([\d,]+\.?\d*)', price_text)
                if match:
                    stock_price = match.group(1)
                    stock_price = float(stock_price.replace(',', ''))  # Remove commas and convert to float
                    return_list.append({stock: stock_price})
            time.sleep(1)  # To avoid hitting the server too frequently
        
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data for {stock}: {e}")
    
    return return_list



# Function to filter stocks based on sentiment analysis and return the best stock recommendation
def sentiment_filter(x):
    client1 = OpenAI(api_key=apikey)
    sentiments = {'SBIN': 'Negative', 'AXISBANK': 'Positive', 'RELIANCE': 'Negative', 'HDFC': 'Highly Positive', 'Mamata': 'Neutral'}, 
    #sentiments = calculate_sentiments(x)
    prompt = """Based on the given stock sentiments, suggest the best stock to invest in. 
    Sentiments: {}
    Provide a single best stock recommendation with reasoning.""".format(sentiments)
    
    response = client1.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are a financial expert providing stock recommendations. You will only return the stock name. Example: Reliance"},
            {"role": "user", "content": prompt}
        ]
    )
    
    return response.choices[0].message.content

def deal_sentiments(x):
    tode = datetime.today().strftime("%d-%m-%Y")
    yesterde = (datetime.today()-timedelta(days=1)).strftime("%d-%m-%Y")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
    }
    url = f"https://www.nseindia.com/api/historical/bulk-deals?from={yesterde}&to={tode}"
    print(url)
    response = requests.get(url, headers=headers)

    sysprompt = "Based on the stock deals shared by user, you would identify sentiments of the stocks. You would only return the stock name & sentiment. Example: {'SBIN': 'Positive'}"
    client2 = OpenAI(api_key=apikey)
    response = client2.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": sysprompt},
            {"role": "user", "content": "Identify the stock sentiments based on deals. The deals page html is {}".format(response.text)},
        ]
    )
    print(response.choices[0].message.content)
    return response.choices[0].message.content

def fetch_user_portfolio():
    pass

def filter_stocks_industry():
    pass
def technical_analysis():
    pass

def fundamental_analysis():
    pass
def stock_comparison():
    pass




class Tool:
    def __init__(self, name: str, tool_id: str, description: str, input_data: str, output_data: str, tool_type: str, function:Callable, function_name: str, example: str):
        self.name = name
        self.tool_id = tool_id
        self.description = description
        self.input_data = input_data
        self.output_data = output_data
        self.tool_type = tool_type
        self.function = function
        self.function_name = function_name
        self.example = example

    def to_dict(self):
        return {
            "name": self.name,
            "id": self.tool_id,
            "description": self.description,
            "input": self.input_data,
            "output": self.output_data,
            "type": self.tool_type,
            "function_name": self.function_name,
            "example": self.example
        }

    def to_json(self):
        return json.dumps(self.to_dict())

    def __str__(self):
        return json.dumps(self.to_dict(), indent=4) 

    def execute(self, *args, **kwargs):
        return self.function(*args, **kwargs) 

# Define tools as instances of the Tool class
TOOLS_DECLARE = [
    Tool(
        name="Fetch Stock Price",
        tool_id="001",
        description="Fetch stock price of multiple companies using API",
        input_data="list of Company Names",
        output_data="Json map of company name, Stock Price",
        tool_type="API",
        function=fetch_stock_price,
        function_name="fetch_stock_price",
        example="fetch_stock_price(['AAPL', 'GOOGLE']), output is {'AAPL': 123.45, 'GOOGLE': 678.90}"
    ),
    Tool(
        name="Fetch User Portfolio",
        tool_id="002",
        description="Fetch user's portfolio using Zerodha API",
        input_data="USER_ID, API_KEY",
        output_data="List of [Name, Price, Quantity]",
        tool_type="API",
        function=fetch_user_portfolio,
        function_name="fetch_user_portfolio",
        example="fetch_user_portfolio(['BG0643', 'API_KEY']), output is {[Name: 'AAPL', Price: 123.45, Quantity: 10], [Name: 'GOOGLE', Price: 678.90, Quantity: 20]}"
    ),
    Tool(
        name="Filter the stocks",
        tool_id="003",
        description="Filter the stocks based on the given industry",
        input_data="industry",
        output_data="List of [Name, Price]",
        tool_type="API",
        function = filter_stocks_industry,
        function_name="filter_stocks_industry",
        example="filter_stocks_industry('banking'), output is {[Name: 'SBIN', Price: 123.4], [Name: 'HDFC', Price: 678.90], [Name: 'AXISBANK', Price: 522.90]}"
    ),
    Tool(
        name="Technical Analysis",
        tool_id="004",
        description="Take the stock name and return the technical analysis of the stock like 50EMA, 100EMA, RSI etc",
        input_data="Stock Name",
        output_data="Json map of KPIs like 50EMA, 100EMA, RSI etc",
        tool_type="API",
        function=technical_analysis,
        function_name="technical_analysis",
        example="technical_analysis('SBIN'), output is {'50EMA': 640.34, '100EMA': 645.67, 'RSI': 56.78}"
    ),
    Tool(
        name="Fundamental Analysis",
        tool_id="005",
        description="Take the stock name and return the fundamental analysis of the stock like P/E ratio, EPS, ROE etc",
        input_data="Stock Name",
        output_data="Json map of P/E ratio, EPS, etc",
        tool_type="API",
        function=fundamental_analysis,
        function_name="fundamental_analysis",
        example="fundamental_analysis('SBIN'), output is {'P/E ratio': 8.34, 'EPS': 70.67, 'ROCE': 6.78%}"
    ),
    Tool(
        name="Compare Stocks",
        tool_id="006",
        description="Take the stock information of two companies and compare them, to return the best stock",
        input_data="List of [Stock Name, Price, P/E ratio, EPS, ROCE]",
        output_data="Stock Name",
        tool_type="API",
        function=stock_comparison,
        function_name="stock_comparison",
        example="stock_comparison([{'name':'SBIN','P/E ratio': 8.34, 'EPS': 70.67, 'ROCE': 6.78%}, {'name':'AXISBANK','P/E ratio': 6.34, 'EPS': 54.67, 'ROCE': 8.78%}], output is SBIN)"
    ),
    Tool(
        name="Sentiment Analysis",
        tool_id="007",
        description="Take the stock names and return the best stock based on sentiment analysis",
        input_data="[{Stock Name: sentiment}]",
        output_data="[Stock Name]",
        tool_type="API",
        function= sentiment_filter,
        function_name="sentiment_filter",
        example="sentiment_filter({'SBIN': 'Negative', 'AXISBANK': 'Positive', 'RELIANCE': 'Negative'}), output is AXISBANK"
    ),
    Tool(
        name="Deal Sentiments",
        tool_id="008",
        description="Take the list of deals & returns the sentiments for the stocks involved in the deal as per the user's query. Use this tool only if user explicitely asks for deal sentiments.",
        input_data="json data of deals",
        output_data="[{Stock Name: sentiment}]",
        tool_type="AI",
        function= deal_sentiments,
        function_name="deal_sentiments",
        example="deal_sentiments(deals), output is {'SBIN': 'Negative', 'AXISBANK': 'Positive', 'RELIANCE': 'Negative'}"
    )
]


TOOLS_JSON = {tool.tool_id: tool.function for tool in TOOLS_DECLARE}

# Example of how to use the Tool class
# for tool in TOOLS_DECLARE:
#     print(tool)
#     print("As JSON:", tool.to_json())

