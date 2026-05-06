import torch
import torch.nn as nn
from transformers import AutoModel, AutoTokenizer
import json
from groq import Groq
from config import Config

class FaultReRanker:
    """Uses LLM (Groq/Llama) to re-rank suspicious methods identified in the semantic dense retrieval phase."""
    def __init__(self, api_key=Config.GROQ_API_KEY, model=Config.LLM_MODEL): 
        self.client = Groq(api_key=api_key)
        self.model = model
        self.prompt_template = """You are given several suspicious methods retrieved via embedding-based search for a software bug.
Your task is to carefully read each code snippet and determine how likely each method causes the functional failure described.

Failing functionality: {functionality}

Return a JSON list of objects, ordered from MOST LIKELY buggy to LEAST LIKELY.
Format: [ {{"class": "string", "method": "string", "reasoning": "brief description", "probability": "High/Medium/Low"}} ]
"""

    def rerank(self, functionality, candidates):
        """Re-rank candidates using Groq LLM."""
        candidate_p = "CANDIDATE METHODS:\n"
        for i, c in enumerate(candidates):
            candidate_p += f"\n--- Method {i+1} ---\nClass: {c.get('class', 'N/A')}\nMethod: {c.get('name', 'N/A')}\nCode:\n{c.get('code', 'N/A')}\n"
        
        prompt = self.prompt_template.format(functionality=functionality) + candidate_p
        
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.1,
            )
            
            # Groq returns a string inside a json_object usually, but we need to ensure we parse the list
            response_data = json.loads(completion.choices[0].message.content)
            # Most LLMs will wrap the list in a key if asked for json_object
            if isinstance(response_data, dict):
                for key in response_data:
                    if isinstance(response_data[key], list):
                        return response_data[key]
            return response_data if isinstance(response_data, list) else []
            
        except Exception as e:
            print(f"Rerank Error: {e}")
            return [{"class": c.get('class', 'N/A'), "method": c.get('name', 'N/A'), "rank": i+1, "probability": "Unknown"} for i, c in enumerate(candidates)]
