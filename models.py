from typing import Dict, List, Union, Any
from pydantic import BaseModel, create_model

from pydantic import BaseModel
from typing import List, Dict, Union, Any
from tool import Tool, TOOLS_DECLARE 


# def select_model(model_id):
#     model_mapping = {
#         "001": model_001,
#         "002": model_002,
#         "003": model_003,
#         "004": model_004,
#         "005": model_005,
#         "006": model_006,
#         "007": model_007
#     }

#     return model_mapping.get(model_id, "default_model")



def select_tool(tool_id: str) -> Tool:
    """
    This function selects the appropriate tool based on the provided tool_id.
    It returns the matching Tool instance from the TOOLS_DECLARE list.
    """
    for tool in TOOLS_DECLARE:
        if tool.tool_id == tool_id:
            return tool
    raise ValueError(f"Tool with ID {tool_id} not found")

# Function to select the corresponding Pydantic model class based on tool_id
def select_model_class(tool_id: str):
    """
    This function selects the appropriate Pydantic model class based on the tool_id.
    It returns the matching Pydantic model class.
    """
    tool = select_tool(tool_id)

    # Mapping tool_id to model class
    if tool.tool_id == "001":
        return model_001
    elif tool.tool_id == "002":
        return model_002
    elif tool.tool_id == "003":
        return model_003
    elif tool.tool_id == "004":
        return model_004
    elif tool.tool_id == "005":
        return model_005
    elif tool.tool_id == "006":
        return model_006
    elif tool.tool_id == "007":
        return model_007
    elif tool.tool_id == "008":
        return model_008

    raise NotImplementedError(f"Model class for tool_id {tool_id} is not implemented yet")

# Pydantic model classes
class model_001(BaseModel):
    data: list[str]

class model_002(BaseModel):
    data: list[str]

class model_003(BaseModel):
    data: str

class model_004(BaseModel):
    data: str

class model_005(BaseModel):
    data: str

class model_006(BaseModel):
    data: list[str]

class model_007(BaseModel):
    data: list[str]

class model_008(BaseModel):
    data: list[str,str]