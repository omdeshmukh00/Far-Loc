import json
from groq import Groq
from config import Config

class FunctionalityExtractor:
    """Uses LLM (Groq/Llama) to extract failing functionality from stack traces and test code."""
    def __init__(self, api_key=Config.GROQ_API_KEY, model=Config.LLM_MODEL): 
        self.client = Groq(api_key=api_key)
        self.model = model
        self.prompt_template = """You are a code assistant helping to identify faulty program behavior. One or more unit tests have failed due to the same underlying functionality issue.
Given the following test failure information (including multiple test codes, and stack traces), extract **only** the underlying functional logic that failed.
Your output should be a clean, concise description of the shared functionality that failed to be implemented correctly.

Requirements:
- Focus on what functionality failed, not how the tests failed.
- Include any relevant objects, inputs, and expected behavior if available.
- The description should be precise and suitable for use as a semantic query to retrieve code (in natural language).
- Avoid unrelated details.

Test name: {test_name}
Test code: {test_code}
Stack trace: {stack_trace}"""

    def extract(self, test_name, test_code, stack_trace):
        """Extract functionality using Groq Llama models."""
        prompt = self.prompt_template.format(
            test_name=test_name,
            test_code=test_code,
            stack_trace=stack_trace
        )
        
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"Error connecting to Groq: {str(e)}"
