import os
from typing import List, Dict
from langchain_groq import ChatGroq
from .extractor import ExtractionResult
from .tools import get_web_content, chunk_markdown
from .prompt import EXTRACTION_PROMPT

class UniversalManager:
    def __init__(self, user_goal: str, max_hops: int = 5):
        self.goal = user_goal
        self.max_hops = max_hops
        # The Brain
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile", 
            api_key=os.getenv("GROQ_API_KEY")
        )
        # Force the LLM to use our Secretary's Form
        self.structured_llm = self.llm.with_structured_output(ExtractionResult)

    async def run_step(self, url: str):
        # 1. RESEARCH: Get content and cut into overlapping chunks
        content = await get_web_content(url)
        chunks = chunk_markdown(content)
        
        all_found_items = []
        
        # 2. THINK: Evaluate each chunk
        for i, chunk in enumerate(chunks):
            result = await self.structured_llm.ainvoke(
                EXTRACTION_PROMPT.format(
                    user_goal=self.goal, 
                    current_url=url, 
                    chunk=chunk
                )
            )
            # Add metadata for grounding
            for item in result.items:
                item.source_info = f"{url} (Chunk {i})"
                all_found_items.append(item)
                
        return all_found_items, content

    def validate_data(self, items: List):
        """
        THE VALIDATION GATE: 
        Checks if we found actual data or just empty categories.
        """
        if not items:
            return False, "No items found."
        
        # Validation Rule: At least 50% of the fields must be filled
        # This prevents 'Ghost Data' (empty rows)
        valid_count = 0
        for item in items:
            filled_fields = [v for v in item.fields.values() if v]
            if len(filled_fields) >= 2: # Name and Price, for example
                valid_count += 1
                
        if valid_count >= 1:
            return True, f"Found {valid_count} valid items."
        return False, "Items found were incomplete or generic."
    
    async def get_next_link(self, markdown: str, current_url: str):
        """
        Ask the Brain to pick the best link to follow.
        """
        nav_prompt = f"""
        GOAL: {self.goal}
        CURRENT_URL: {current_url}
        
        I have not found the data yet. Look at the Markdown below and pick the ONE URL 
        most likely to lead to the specific data requested.
        Return ONLY the absolute URL.
        
        CONTENT:
        {markdown[:8000]} # Give the Brain the first 8000 chars of the page
        """
        response = await self.llm.ainvoke(nav_prompt)
        return response.content.strip()