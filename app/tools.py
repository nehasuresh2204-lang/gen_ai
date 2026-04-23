import asyncio
from crawl4ai import AsyncWebCrawler
from langchain_text_splitters import RecursiveCharacterTextSplitter

async def get_web_content(url: str):
    """
    The Researcher goes to the URL and brings back clean Markdown.
    """
    async with AsyncWebCrawler(verbose=True) as crawler:
        result = await crawler.arun(url=url)
        return result.markdown

def chunk_markdown(content: str):
    """
    The Scissors: Cuts the text into chunks with 500-character overlap.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=6000, 
        chunk_overlap=500,
        separators=["\n\n", "\n", " ", ""]
    )
    return splitter.split_text(content)