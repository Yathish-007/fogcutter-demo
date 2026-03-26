import asyncio
import os
from typing import Dict, Any, List
from openai import AsyncOpenAI
from google import genai
from google.genai import types

async def query_openai(model: str, question: str, n: int) -> Dict[str, Any]:
    """Queries OpenAI models asynchronously using AsyncOpenAI client."""
    tier = "primary" if model == "gpt-4.1" else "basic"
    result = {
        "provider": "openai",
        "tier": tier,
        "responses": [],
        "error": None
    }
    
    try:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is missing or invalid.")
            
        client = AsyncOpenAI(api_key=api_key)
        
        async def fetch_one():
            response = await client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": question}],
                temperature=0.7,
            )
            return response.choices[0].message.content
            
        tasks = [fetch_one() for _ in range(n)]
        responses = await asyncio.wait_for(asyncio.gather(*tasks), timeout=30.0)
        result["responses"] = list(responses)
        
    except Exception as e:
        result["error"] = str(e)
        result["responses"] = []
        
    return result

async def query_gemini(model: str, question: str, n: int) -> Dict[str, Any]:
    """Queries Google Gemini models asynchronously using google-genai client."""
    tier = "primary" if model == "gemini-3-flash-preview" else "basic"
    result = {
        "provider": "gemini",
        "tier": tier,
        "responses": [],
        "error": None
    }
    
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing or invalid.")
            
        # google-genai SDK
        client = genai.Client(api_key=api_key)
        
        async def fetch_one():
            response = await client.aio.models.generate_content(
                model=model,
                contents=question,
                config=types.GenerateContentConfig(temperature=0.7)
            )
            return response.text
            
        tasks = [fetch_one() for _ in range(n)]
        responses = await asyncio.wait_for(asyncio.gather(*tasks), timeout=30.0)
        result["responses"] = list(responses)
        
    except Exception as e:
        result["error"] = str(e)
        result["responses"] = []
        
    return result

async def query_all_models(question: str, selected_models: List[str], n: int = 5) -> Dict[str, Dict[str, Any]]:
    """Runs all model queries concurrently using asyncio.gather."""
    tasks = []
    models_run = []
    
    for model in selected_models:
        if "gpt" in model:
            tasks.append(query_openai(model, question, n))
            models_run.append(model)
        elif "gemini" in model:
            tasks.append(query_gemini(model, question, n))
            models_run.append(model)
            
    results_list = await asyncio.gather(*tasks, return_exceptions=True)
    
    final_results = {}
    for model, res in zip(models_run, results_list):
        if isinstance(res, Exception):
            # Fallback if the whole task itself errored unpredictably outside of the try-catch checks
            tier = "primary" if "-pro" in model or "4.1" in model else "basic"
            provider = "openai" if "gpt" in model else "gemini"
            final_results[model] = {
                "provider": provider,
                "tier": tier,
                "responses": [],
                "error": str(res)
            }
        else:
            final_results[model] = res
            
    return final_results
