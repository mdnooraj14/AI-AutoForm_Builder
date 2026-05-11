import logging
import json
import requests
from typing import Optional, Tuple
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class OllamaService:
    """Service for interacting with Ollama LLM"""

    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None):
        self.base_url = base_url or settings.ollama_base_url
        self.model = model or settings.ollama_model
        self._verify_connection()

    def _verify_connection(self) -> bool:
        """Verify connection to Ollama"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()
            logger.info(f"Connected to Ollama at {self.base_url}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Ollama: {e}")
            raise

    def extract_structured_data(
        self,
        text: str,
        prompt_template: Optional[str] = None,
        expected_fields: Optional[list] = None,
    ) -> Tuple[dict, float, str]:
        """
        Extract structured JSON from text using Ollama

        Args:
            text: OCR extracted text
            prompt_template: Custom prompt template
            expected_fields: List of expected fields

        Returns:
            Tuple of (extracted_data, confidence_score, raw_response)
        """
        try:
            # Build prompt
            if not prompt_template:
                prompt_template = self._build_default_prompt(expected_fields)

            full_prompt = f"{prompt_template}\n\nText to extract from:\n{text}"

            logger.info(f"Sending extraction request to Ollama model: {self.model}")

            # Call Ollama API
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "temperature": 0.1,  # Lower temperature for deterministic output
                },
                timeout=120,
            )

            response.raise_for_status()
            result = response.json()

            raw_response = result.get("response", "")
            logger.info(f"Ollama response received: {len(raw_response)} chars")

            # Extract JSON from response
            extracted_data = self._parse_json_from_response(raw_response)
            confidence_score = self._calculate_confidence(extracted_data, raw_response)

            return extracted_data, confidence_score, raw_response

        except requests.RequestException as e:
            logger.error(f"Ollama API request failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Data extraction failed: {e}")
            raise

    def _build_default_prompt(self, expected_fields: Optional[list] = None) -> str:
        """Build default extraction prompt"""
        prompt = """You are a data extraction assistant. Extract structured data from the given text.
Return ONLY a valid JSON object. Do not include any markdown, code blocks, or explanations.
Start directly with { and end with }."""

        if expected_fields:
            fields_str = ", ".join(expected_fields)
            prompt += f"\n\nExpected fields to extract: {fields_str}"

        prompt += """\n\nFor each field:
- If the information is present in the text, extract it
- If the information is not present, set the value to null
- Do not make up or infer information not present in the text

Return only the JSON object."""

        return prompt

    def _parse_json_from_response(self, response: str) -> dict:
        """Extract JSON from LLM response"""
        try:
            # Try to find JSON in the response
            start_idx = response.find("{")
            end_idx = response.rfind("}")

            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx : end_idx + 1]
                extracted_json = json.loads(json_str)
                logger.info("Successfully parsed JSON from response")
                return extracted_json
            else:
                logger.warning("No JSON found in response")
                return {}

        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            return {}

    def _calculate_confidence(self, extracted_data: dict, raw_response: str) -> float:
        """
        Calculate confidence score for extraction

        Simple heuristic:
        - 1.0 if data extracted successfully
        - 0.8 if some fields are null
        - 0.5 if extraction was difficult
        """
        if not extracted_data:
            return 0.0

        total_fields = len(extracted_data)
        null_fields = sum(1 for v in extracted_data.values() if v is None)

        if null_fields == 0:
            confidence = 1.0
        elif null_fields / total_fields > 0.5:
            confidence = 0.5
        else:
            confidence = 0.8

        return confidence

    def generate_prompt(
        self,
        instruction: str,
        context: Optional[str] = None,
        examples: Optional[list] = None,
    ) -> str:
        """Generate a custom prompt"""
        prompt = instruction

        if context:
            prompt += f"\n\nContext:\n{context}"

        if examples:
            prompt += "\n\nExamples:"
            for i, example in enumerate(examples, 1):
                prompt += f"\n{i}. {example}"

        return prompt

    def validate_json(self, json_data: dict, schema: Optional[dict] = None) -> Tuple[bool, list]:
        """
        Validate extracted JSON against schema

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        if not json_data:
            errors.append("No data to validate")
            return False, errors

        if schema:
            required_fields = schema.get("required", [])
            for field in required_fields:
                if field not in json_data or json_data[field] is None:
                    errors.append(f"Missing required field: {field}")

        return len(errors) == 0, errors
