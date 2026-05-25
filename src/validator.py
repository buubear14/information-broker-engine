#!/usr/bin/env python3
"""
Data Validator Module
Validates extracted data against schema.
"""

import logging
from typing import Dict, Any, List, Tuple

logger = logging.getLogger(__name__)


class DataValidator:
    """Validates extracted lead data"""
    
    @staticmethod
    def validate_lead(lead_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate lead data against schema.
        
        Returns:
            (is_valid, list_of_errors)
        """
        errors = []
        
        # Required fields
        required_fields = ['company_name', 'industry', 'lead_score', 'tier']
        for field in required_fields:
            if field not in lead_data or not lead_data[field]:
                errors.append(f"Missing required field: {field}")
        
        # Validate types
        if 'lead_score' in lead_data:
            score = lead_data['lead_score']
            if not isinstance(score, int) or not (0 <= score <= 100):
                errors.append(f"Invalid lead_score: {score} (must be 0-100)")
        
        # Validate tier
        if 'tier' in lead_data:
            tier = lead_data['tier']
            if tier not in ['hot', 'warm', 'cold']:
                errors.append(f"Invalid tier: {tier} (must be hot/warm/cold)")
        
        # Validate email format if present
        if 'contact_email' in lead_data and lead_data['contact_email']:
            email = lead_data['contact_email']
            if '@' not in email or '.' not in email:
                errors.append(f"Invalid email format: {email}")
        
        # Log validation results
        if errors:
            logger.warning(f"Validation failed for {lead_data.get('company_name', 'Unknown')}: {errors}")
        else:
            logger.info(f"✓ Validated: {lead_data.get('company_name', 'Unknown')}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_batch(leads: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate batch of leads"""
        results = {
            "total": len(leads),
            "valid": 0,
            "invalid": 0,
            "errors": {}
        }
        
        for i, lead in enumerate(leads):
            is_valid, errors = DataValidator.validate_lead(lead)
            if is_valid:
                results["valid"] += 1
            else:
                results["invalid"] += 1
                results["errors"][i] = errors
        
        logger.info(f"Batch validation: {results['valid']}/{results['total']} valid")
        return results


class DataCleaner:
    """Cleans and normalizes data"""
    
    @staticmethod
    def clean_lead(lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and normalize lead data"""
        cleaned = lead_data.copy()
        
        # Normalize strings
        if 'company_name' in cleaned and isinstance(cleaned['company_name'], str):
            cleaned['company_name'] = cleaned['company_name'].strip().title()
        
        if 'industry' in cleaned and isinstance(cleaned['industry'], str):
            cleaned['industry'] = cleaned['industry'].strip().lower()
        
        if 'contact_email' in cleaned:
            if cleaned['contact_email']:
                cleaned['contact_email'] = cleaned['contact_email'].strip().lower()
            else:
                cleaned['contact_email'] = None
        
        # Normalize tier to lowercase
        if 'tier' in cleaned and isinstance(cleaned['tier'], str):
            cleaned['tier'] = cleaned['tier'].strip().lower()
        
        # Ensure score is integer
        if 'lead_score' in cleaned:
            try:
                cleaned['lead_score'] = int(cleaned['lead_score'])
            except (ValueError, TypeError):
                cleaned['lead_score'] = 0
        
        # Clean technology list
        if 'technologies' in cleaned and isinstance(cleaned['technologies'], list):
            cleaned['technologies'] = [t.strip() for t in cleaned['technologies'] if t]
        
        logger.debug(f"Cleaned: {lead_data.get('company_name', 'Unknown')}")
        return cleaned
    
    @staticmethod
    def clean_batch(leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Clean batch of leads"""
        return [DataCleaner.clean_lead(lead) for lead in leads]
