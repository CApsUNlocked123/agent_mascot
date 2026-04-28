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
from tools import TOOLS_DECLARE, TOOLS_JSON
from models import select_model

load_dotenv()

apikey = os.getenv("OPEN_AI_KEY")



# Define the pydantic model for the response
class OpenAIResponse(BaseModel):
    tool_ids: List[str]




# Define the transformation layer here
def transformation_layer(t, u):
    tool_model = select_model(t["id"])  # Generates Pydantic model dynamically
    print("Tool Model Schema:", tool_model)

    system_prompt = (
        "You are a programming expert in Python that reads the user's query "
        "and tool information & returns the arguments that need to be passed to the tool function."
    )

    user_prompt = f"{t['name']} is the tool that you need to execute. User query is '{u}'. Return the arguments that need to be passed to the tool function. you would strictly follow the input format of the tool {tool_model}"

    transformer_client = OpenAI(api_key=apikey)

    rs = transformer_client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        response_format=tool_model 
    )

    rc = rs.choices[0].message.parsed
    print("Raw Response Content:", rc)

    # Parse JSON response
    arguments = rc.data
    
    # Validate with Pydantic
    
    
    return arguments



# Define OpenAI client
client = OpenAI(api_key=apikey)



# Define the system prompts
master_prompt = "You are the financial advisor who is expert in solving the given financial problem. You would understand the user's problem and provide the sequence of tools for solving the problem using the available tools. You only work exclusively in Indian stock market. "
example_prompt = "User asks for oversold stock from banking industry. You would output [003, 004, 006]. You would always follow this output format strictly. "


# Define the user's query
USER_QUERY = "Give me price of SBIN, Reliance, HDFC, Mamata & also suggest me which stock has better sentiments"


# Call OpenAI to determine tool execution sequence
completion = client.beta.chat.completions.parse(
    model="gpt-4o",
    messages=[
        {
            "role": "system",
            "content": master_prompt + " " + example_prompt + " " + str(TOOLS_DECLARE)
        },
        {
            "role": "user",
            "content": USER_QUERY
        },
    ],
    response_format=OpenAIResponse
)

response_content = completion.choices[0].message.parsed # Strip whitespace
print("Raw Response Content:", response_content)
a = response_content.tool_ids
EXECUTE_SEQUENCE = a



   

# Execute the sequence of tools
for tool_id in EXECUTE_SEQUENCE:
    for tool in TOOLS_DECLARE:
        if tool_id == tool["id"]:
            tool_name = tool["name"]
            function_name = tool["function_name"]
            print(f"Executing tool: {tool_name} ({function_name})")
            args = transformation_layer(tool, USER_QUERY)
            print(f"Arguments: {args}")
            function_results = TOOLS_JSON[tool_id](args)
            print(f"Results: {function_results}")
            break