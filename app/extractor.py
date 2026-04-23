from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class ExtractedItem(BaseModel):
    """
    This is the individual 'row' of data. 
    It's universal because we store the data in a dictionary called 'fields'.
    """
    fields: Dict[str, Any] = Field(
        description="The key-value pairs of the data found (e.g., {'name': 'iPhone', 'price': '999'})"
    )
    source_info: str = Field(
        description="The URL and chunk ID where this data was found for grounding."
    )

class ExtractionResult(BaseModel):
    """
    This is the 'folder' that holds all the rows found on a single page.
    """
    items: List[ExtractedItem] = Field(default_factory=list)
    reasoning: str = Field(
        description="The AI's explanation of why it extracted this data or why it skipped the page."
    )