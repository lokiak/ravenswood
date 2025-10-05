"""
Base AI Agent class.
Provides common functionality for all AI agents.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import openai


class BaseAIAgent(ABC):
    """
    Abstract base class for AI agents.

    All AI agents should inherit from this class and implement
    the required abstract methods.
    """

    def __init__(self, api_key: str, model: str = "gpt-4"):
        """
        Initialize AI agent.

        Args:
            api_key: OpenAI API key
            model: Model to use (default: gpt-4)
        """
        self.api_key = api_key
        self.model = model
        self.client = openai.OpenAI(api_key=api_key)

    def _chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Get chat completion from OpenAI.

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate

        Returns:
            Response content
        """
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

        return response.choices[0].message.content

    def _create_system_prompt(self, context: str) -> str:
        """
        Create system prompt with context.

        Args:
            context: Additional context for the agent

        Returns:
            System prompt string
        """
        base_prompt = self.get_base_system_prompt()
        return f"{base_prompt}\n\n{context}"

    @abstractmethod
    def get_base_system_prompt(self) -> str:
        """
        Get the base system prompt for this agent.

        Returns:
            System prompt string
        """
        pass

    @abstractmethod
    def process(self, input_data: Any) -> Dict[str, Any]:
        """
        Process input and return results.

        Args:
            input_data: Input data to process

        Returns:
            Processing results
        """
        pass

    def extract_code_block(self, text: str, language: str = "sql") -> Optional[str]:
        """
        Extract code block from markdown text.

        Args:
            text: Text containing markdown code blocks
            language: Language identifier (sql, python, etc.)

        Returns:
            Extracted code or None
        """
        import re

        # Try to find code block with language identifier
        pattern = f"```{language}\\s*\\n(.*?)\\n```"
        match = re.search(pattern, text, re.DOTALL)

        if match:
            return match.group(1).strip()

        # Try generic code block
        pattern = "```\\s*\\n(.*?)\\n```"
        match = re.search(pattern, text, re.DOTALL)

        if match:
            return match.group(1).strip()

        return None

    def parse_json_response(self, text: str) -> Optional[Dict]:
        """
        Parse JSON from response text.

        Args:
            text: Text containing JSON

        Returns:
            Parsed JSON dict or None
        """
        import json
        import re

        # Try to extract JSON from code block
        json_match = re.search(r"```json\s*\n(.*?)\n```", text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass

        # Try to parse entire response as JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try to find JSON object in text
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass

        return None
