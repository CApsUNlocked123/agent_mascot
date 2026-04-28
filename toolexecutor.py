import json
import re
import os
import logging
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict, Any
from pydantic import BaseModel
from tool import TOOLS_DECLARE, TOOLS_JSON, Tool
from models import  select_model_class, select_tool

# Load environment variables
load_dotenv()
apikey = os.getenv("OPEN_AI_KEY")

# Set up logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Define the pydantic model for the response
class OpenAIResponse(BaseModel):
    tool_ids: List[str]

# Define the class to manage the tool execution
class MasterAgent:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        

    def transformation_layer(self, tool_id: str, user_query: str) -> Dict[str, Any]:
        tool = select_tool(tool_id)
        tool_model = select_model_class(tool_id)  # Generates Pydantic model dynamically
        print("Tool Model Schema:", tool_model)

        system_prompt = (
            "You are a programming expert in Python that reads the user's query "
            "and tool information & returns the arguments that need to be passed to the tool function."
        )

        user_prompt = f"{tool.name} is the tool that you need to execute. User query is '{user_query}'. Return the arguments that need to be passed to the tool function. you would strictly follow the input format of the tool {tool_model}"

        try:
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
            arguments = rc.data
            logger.debug(f"Parsed Arguments: {arguments}")
        
        except Exception as e:
            logger.error(f"Error in transformation layer: {e}")
            raise
        
        
        
        return arguments
    
    
    def execute_tools(self, tool_ids: List[str]):
        logger.info("Starting tool execution sequence")
        #import pdb;pdb.set_trace()
        # Loop through the tool sequence and execute
        # for tool_id in tool_ids:
        #     tool = select_tool(tool_id)
        #     tool_name = tool.name
        #     function_name = tool.function_name
        #     logger.info(f"Executing tool: {tool_name} ({function_name})")

        #     # Get arguments to pass to the tool using the transformation layer
        #     try:
        #         args = self.transformation_layer(tool.tool_id, user_query)
        #         logger.info(f"Arguments for tool {tool_name}: {args}")
        #     except Exception as e:
        #         logger.error(f"Error while transforming arguments for {tool_name}: {e}")
        #         continue

        #     try:
        #         function_results = TOOLS_JSON[tool_id](args)  # Execute the tool function using the arguments
        #         logger.info(f"Results for tool {tool_name}: {function_results}")
        #     except Exception as e:
        #         logger.error(f"Error while executing tool {tool_name}: {e}")
        #         continue
        
        for tool_id in tool_ids:
            tool = select_tool(tool_id)
            tool_name = tool.name
            function_name = tool.function_name
            
            logger.info(f"Executing tool: {tool_name} ({function_name})")
            if tool_id == tool_ids[0]:
                args = self.transformation_layer(tool_id, user_query)
            else:
                args = self.transformation_layer(tool_id, next_input)
            
            logger.info(f"Arguments: {args}")
            
            function_results = TOOLS_JSON[tool_id](args)
            
            logger.info(f"Results: {function_results}")
            
            if tool.tool_type == "AI":
                next_input = user_query + function_results
            else:
                next_input = function_results
            

        logger.info("Tool execution sequence completed.")



    def get_tool_execution_sequence(self, master_prompt:str, user_query:str) -> List[str]:
        
        # Call OpenAI to determine tool execution sequence
        guidance_prompt = (
        "You would understand the user's problem and provide the sequence of tool ids for solving the problem using the available tools. "
        "For example, User asks for oversold stock from banking industry. You would output [003, 004, 006]."
        "You would always follow this output format strictly.")

        logger.info("Calling OpenAI to determine tool execution sequence")
        try:
            completion = self.client.beta.chat.completions.parse(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": master_prompt + " " + guidance_prompt + " " + str([tool.to_json() for tool in TOOLS_DECLARE])},
                    {"role": "user", "content": user_query}
                ],
                response_format=OpenAIResponse
            )
        except Exception as e:
            logger.error(f"Error while calling OpenAI API to determine tool sequence: {e}")
            raise

        response_content = completion.choices[0].message.parsed  # Get the raw response
        logger.debug(f"Raw Response Content: {response_content}")
        return response_content.tool_ids


# Instantiate the class and execute
if __name__ == "__main__":
    # User query
    user_query = "Go through recent deals and suggest me stocks only with positive sentiments, along with their prices. if stock doesn't have positive sentiments, don't return the price."

    # Create MasterAgent instance
    executor = MasterAgent(api_key=apikey)
    
    
    master_prompt = (
        "You are the financial advisor who is expert in solving the given financial problem. "
        "You only work exclusively in Indian stock market."
    )

    
    # Get the sequence of tools to execute
    try:
        tool_sequence = executor.get_tool_execution_sequence(master_prompt, user_query)

        # Execute the sequence of tools
        executor.execute_tools(tool_sequence)
    except Exception as e:
        logger.error(f"An error occurred: {e}")
