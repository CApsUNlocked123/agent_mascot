from fastapi import FastAPI, Query, HTTPException
from openai import OpenAI
import os
import sys
from dotenv import load_dotenv
from pydantic import BaseModel
from models.testmodel import PromptRequest, ToolRequest
import json


# Initalise the env and keys

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")


if not len(OPENAI_API_KEY):
    print("Please set OPENAI_API_KEY environment variable. Exiting.")
    sys.exit(1)


# Initalise the fast api app

app = FastAPI(
    title="Stock Mascot",
)


TOOL_METADATA = [
    {
        "tool_ID":"001",
        "title": "Stock List tool",
        "type":"API",
        "description": "This tool displays the stocks along with their codes & peer list as per the input of industry.",
        "output": "STOCK CODES, PEER LIST",
        "Example": "List the stocks in IT industry. Output is INFY, TCS, Wipro, etc."
        
    },
    {
        "tool_ID":"002",
        "title": "Fetch LTP tool",
        "type":"API",
        "description": "This tool inputs the stock code and fetches the last traded price of the stock.",
        "output": "last traded price of the stock",
        "Example": "Fetch the last traded price of the stock with code INFY. Output is 200.00"
    },
    {
        "tool_ID":"003",
        "title": "Fundamntal profile tool",
        "type":"API",
        "description": "This tool inputs the stock code and fetches the profile of the stock. Then it calculates the fundamental profile score between 0 to 100 by comparing it with peers based on fundamental analysis like P/E ratio, EPS, etc.",
        "output": "fundamental rating of stock",
        "Example": "Generate the fundamental profile score of the stock with code INFY. Output is 97.00"
    },
    {
        "tool_ID":"004",
        "title": "Technical scanner tool",
        "type":"API",
        "description": "This tool inputs the stock code and fetches the last 50 prices of stock. Then it calculates the technical scores like RSI, MACD, 50-EMA, 200-EMA, etc.",
        "output": "Technical value of stock",
        "Example": "Fetch the stocks that are oversold. Output is Infy, TCS, Wipro."
    },
    {
        "tool_ID":"005",
        "title": "Output tool",
        "type":"AI",
        "description": "This tool inputs the two or more stock codes and comapres multiple stocks as per given feed. Feed of data could be either fundamental profile or technical indicator values or any other parameter like results. Then it returns the best stock based on the comparison.",
        "output": "Stock code with best financial results",
        "Example": "Comapre the results of Wipro and INFY. Output is INFY." 
    },

]


# #Declare the functions of the tools 

# def fetchltp(s):
#     return 200.00

# def fundamentalprofile(s):
#     return "abc"


# # This would be the tools list consisting of the above methoda
# TOOL_LIST=[fetchltp, fundamentalprofile]

# for i in [0,1]:
#     TOOL_LIST[i]

# Define the routes

@app.post("/chat/")
async def chat(request: ToolRequest):
    try:
        a="You are a financial problem solver that would output the sequence of tools to solve the problem based on given set of tools. You would list the tools in the sequence by strictly following output format.  \
                            User input Query: Give me the best stock to purchase from IT sector in this quarter as per fundamental analysis. \
                           Output: 001, 003, 005"  
                            
        client = OpenAI(api_key=OPENAI_API_KEY)
        completion = client.chat.completions.create(
        model="gpt-4o",
        store=True,
        messages=[
            {"role": "system", "content": a + json.dumps(TOOL_METADATA)},
            {"role": "user", "content": request.prompt},
        ]
        )
        return {"response": completion.choices[0].message.content.strip()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

    # Find the best stock from banking industry to purchase in this quarter Use only technical analysis and ignore the fundamental analysis.