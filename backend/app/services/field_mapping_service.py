import logging
from typing import List, Tuple, Optional
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class FieldMappingService:
    """Service for mapping extracted data fields to form fields"""

    def __init__(self):
        self._load_embeddings_model()

    def _load_embeddings_model(self):
        """Load sentence transformer model for semantic similarity"""
        try:
            from sentence_transformers import SentenceTransformer
            self.embeddings_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Embeddings model loaded successfully")
        except ImportError:
            logger.warning("sentence-transformers not installed. Using fallback similarity")
            self.embeddings_model = None

    def map_fields(
        self,
        extracted_data: dict,
        form_fields: List[dict],
        threshold: float = 0.5,
    ) -> dict:
        """
        Map extracted data to form fields

        Args:
            extracted_data: Extracted JSON data
            form_fields: List of form field definitions
            threshold: Minimum confidence threshold

        Returns:
            Mapped data: {form_field_name: extracted_value, confidence: score}
        """
        mapped_data = {}

        for form_field in form_fields:
            field_name = form_field.get("field_name")
            mapping_key = form_field.get("mapping_key")

            # Try exact matching first
            value, confidence, mapping_type = self._exact_match(
                mapping_key, extracted_data
            )

            if confidence >= threshold:
                mapped_data[field_name] = {
                    "value": value,
                    "confidence": confidence,
                    "mapping_type": mapping_type,
                }
                continue

            # Try synonym matching
            value, confidence, mapping_type = self._synonym_match(
                field_name, extracted_data
            )

            if confidence >= threshold:
                mapped_data[field_name] = {
                    "value": value,
                    "confidence": confidence,
                    "mapping_type": mapping_type,
                }
                continue

            # Try semantic similarity matching
            value, confidence, mapping_type = self._semantic_match(
                field_name, extracted_data
            )

            if confidence >= threshold:
                mapped_data[field_name] = {
                    "value": value,
                    "confidence": confidence,
                    "mapping_type": mapping_type,
                }

        return mapped_data

    def _exact_match(self, mapping_key: str, extracted_data: dict) -> Tuple[any, float, str]:
        """Try exact key matching"""
        if mapping_key and mapping_key in extracted_data:
            return extracted_data[mapping_key], 1.0, "exact"
        return None, 0.0, "exact"

    def _synonym_match(
        self, field_name: str, extracted_data: dict
    ) -> Tuple[any, float, str]:
        """Try synonym matching"""
        synonyms = self._get_field_synonyms(field_name)

        for synonym in synonyms:
            if synonym in extracted_data:
                return extracted_data[synonym], 0.9, "synonym"

        return None, 0.0, "synonym"

    def _semantic_match(
        self, field_name: str, extracted_data: dict
    ) -> Tuple[any, float, str]:
        """Try semantic similarity matching using embeddings"""
        if not self.embeddings_model:
            return None, 0.0, "semantic"

        try:
            # Get embedding for field name
            field_embedding = self.embeddings_model.encode(field_name)

            best_match_key = None
            best_confidence = 0.0

            # Compare with all extracted data keys
            for extracted_key in extracted_data.keys():
                extracted_embedding = self.embeddings_model.encode(extracted_key)

                # Calculate cosine similarity
                similarity = cosine_similarity(
                    [field_embedding], [extracted_embedding]
                )[0][0]

                if similarity > best_confidence:
                    best_confidence = similarity
                    best_match_key = extracted_key

            if best_match_key and best_confidence >= 0.6:
                return extracted_data[best_match_key], best_confidence, "semantic"

            return None, 0.0, "semantic"

        except Exception as e:
            logger.error(f"Semantic matching failed: {e}")
            return None, 0.0, "semantic"

    def _get_field_synonyms(self, field_name: str) -> List[str]:
        """Get common synonyms for field names"""
        synonyms_map = {
            "name": ["full_name", "fullname", "person_name", "customer_name"],
            "email": ["email_address", "electronic_mail", "contact_email"],
            "phone": ["phone_number", "telephone", "mobile", "contact_phone"],
            "address": ["street_address", "full_address", "location"],
            "date": ["date_of_birth", "dob", "birth_date"],
            "city": ["hometown", "municipality"],
            "state": ["province", "region"],
            "country": ["nation", "nationality"],
            "zip": ["postal_code", "zipcode"],
        }

        field_lower = field_name.lower()
        synonyms = [field_lower]

        # Add mapped synonyms
        for key, values in synonyms_map.items():
            if key in field_lower or field_lower in key:
                synonyms.extend(values)

        return synonyms

    def get_mapping_confidence(
        self,
        form_field: dict,
        extracted_data: dict,
    ) -> Tuple[Optional[str], float]:
        """
        Get best matching extracted field and confidence score

        Returns:
            Tuple of (best_match_key, confidence_score)
        """
        mapping_key = form_field.get("mapping_key")
        field_name = form_field.get("field_name")

        # Try exact match
        if mapping_key in extracted_data:
            return mapping_key, 1.0

        # Try synonyms
        for synonym in self._get_field_synonyms(field_name):
            if synonym in extracted_data:
                return synonym, 0.9

        # Try semantic
        if self.embeddings_model:
            field_embedding = self.embeddings_model.encode(field_name)
            best_match = None
            best_score = 0.0

            for key in extracted_data.keys():
                key_embedding = self.embeddings_model.encode(key)
                score = cosine_similarity([field_embedding], [key_embedding])[0][0]

                if score > best_score:
                    best_score = score
                    best_match = key

            if best_match and best_score >= 0.6:
                return best_match, best_score

        return None, 0.0
