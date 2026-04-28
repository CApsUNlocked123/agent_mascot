import json
from openai import OpenAI, beta
from dotenv import load_dotenv
import os
from bs4 import BeautifulSoup
import requests
import re
import time
from typing import Dict, List, Union, Any
from pydantic import BaseModel, create_model



# Key Fetch

load_dotenv()

apikey = os.getenv("OPEN_AI_KEY")


# Declare the tools
TOOLS_DECLARE = [
    {
        "name": "Fetch Stock Price",
        "id":"001",
        "description": "Fetch stock price of multiple companies using API",
        "input": "list of Company Names",
        "input datatype": "List[str]",
        "output": "Json map of company name, Stock Price",
        "type": "API",
        "function_name": "fetch_stock_price",
        "example": "fetch_stock_price(['AAPL', 'GOOGLE']), output is {'AAPL': 123.45, 'GOOGLE': 678.90}"
    },
        {
        "name": "Fetch User Portfolio",
        "id":"002",
        "description": "Fetch user's portfolio using zerodha API",
        "input": "USER_ID, API_KEY",
        "input datatype": "[str, str]",
        "output": "List of [Name, Price, Quantity]",
        "type": "API",
        "function_name": "fetch_user_portfolio",
        "example": "fetch_user_portfolio(['BG0643', 'API_KEY']), output is {[Name: 'AAPL', Price: 123.45, Quantity: 10], [Name: 'GOOGLE', Price: 678.90, Quantity: 20]}"
    },
    {
        "name": "Filter the stocks",
        "id":"003",
        "description": "Filter the stocks based on the given industry",
        "input": "industry",
        "input datatype": "str",
        "output": "List of [Name, Price]",
        "type": "API",
        "function_name": "filter_stocks_industry",
        "example": "filter_stocks_industry('banking'), output is {[Name: 'SBIN', Price: 123.4], [Name: 'HDFC', Price: 678.90],  [Name: 'AXISBANK', Price: 522.90]}"
    },
    {
        "name": "Technical Analysis",
        "id":"004",
        "description": "Take the stock name and return the technical analysis of the stock like 50EMA, 100EMA, RSI etc",
        "input": "Stock Name",
        "input datatype": "str",
        "output": "Json map of KPIs like 50EMA, 100 EMA, RSI etc",
        "type": "API",
        "function_name": "technical_analysis",
        "example": "technical_analysis('SBIN'), output is {'50EMA': 640.34, '100EMA': 645.67, 'RSI': 56.78}"
    },
    {
        "name": "Fundamental Analysis",
        "id":"005",
        "description": "Take the stock name and return the fundamental analysis of the stock like P/E ratio, EPS, ROE etc",
        "input": "Stock Name",
        "input datatype": "str",
        "output": "Json map of P/E ratio, EPS, etc",
        "type": "API",
        "function_name": "fundamental_analysis",
        "example": "fundamental_analysis('SBIN'), output is {'P/E ratio': 8.34, 'EPS': 70.67, 'ROCE': 6.78%}"
    },
        {
        "name": "Compare Stocks",
        "id":"006",
        "description": "Take the stock information of two companies and compare them, to retun the best stock",
        "input": "List of [Stock Name, Price, P/E ratio, EPS, ROCE]",
        "input datatype": "List[str]",
        "output": "Stock Name",
        "type": "API",
        "function_name": "stock_comaparison",
        "example": "stock_comaparison([{'name':'SBIN','P/E ratio': 8.34, 'EPS': 70.67, 'ROCE': 6.78%}, {'name':''AXISBANK,'P/E ratio': 6.34, 'EPS': 54.67, 'ROCE': 8.78%},]), output is SBIN "
    },
    {
        "name": "Sentiment Analysis",
        "id":"007",
        "description": "Take the stock names return the best stock based on sentiment analysis",
        "input": "[{Stock Name: sentiment}]",
        "input datatype": "Dict[str, str]",
        "output": "[Stock Name]",
        "type": "API",
        "function_name": "sentiment_filter",
        "example": "sentiment_filter({'SBIN': 'Negative', 'AXISBANK': 'Positive', 'RELIANCE': 'Negative'}), output is AXISBANK"
    }
]



# Define function for fetching stock prices
def fetch_stock_price(stock_names):
    returnlist = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"
    }
    for s in stock_names:
        url = f"https://www.screener.in/company/{s}/"
        try:
            response = requests.get(url, headers=headers)
            if response.status_code != 200:
                print(f"Failed to fetch data for {s} (Status Code: {response.status_code})")
                continue  
            soup = BeautifulSoup(response.content, 'html.parser')
            price_text = soup.find(string=lambda text: text and '₹' in text)
            if price_text:
                match = re.search(r'₹\s?([\d,]+\.?\d*)', price_text)
                if match:
                    stock_price = match.group(1)
                    stock_price = float(stock_price.replace(',', ''))  
                    returnlist.append({s: stock_price})
            time.sleep(1)  
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data for {s}: {e}")
    return returnlist


def calculate_sentiments(x):
    sentiments = {}
    for ticker in x:
        url = f'https://finviz.com/quote.ashx?t={ticker}&p=d'
   ret = requests.get(
       url,
       headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/111.0.0.0 Safari/537.36'},
   )
    
   html = BeautifulSoup(ret.content, "html.parser")
    
        try:
            df = pd.read_html(
                str(html),
                attrs={'class': 'fullview-news-outer'}
            )[0]
        except:
            print(f"{ticker} No news found")
            continue

   df.columns = ['Date', 'Headline']


    
def sentiment_filter(x):
    client1 = OpenAI(api_key=apikey)
    #sentiments = {'SBIN': 'Negative', 'AXISBANK': 'Positive', 'RELIANCE': 'Negative', 'HDFC': 'Highly Positive', 'Mamata': 'Neutral'}, 
    sentiments = calculate_sentiments(x)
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






# Defining the TOOL_JSON Here

TOOLS_JSON={
    "001": fetch_stock_price,
    "007": sentiment_filter,
}


class model_001(BaseModel):
    data: List[str]

class model_002(BaseModel):
    data: List[str]

class model_003(BaseModel):
    data: str

class model_004(BaseModel):
    data: str

class model_005(BaseModel):
    data: str

class model_006(BaseModel):
    data: List[str]

class model_007(BaseModel):
    data:str