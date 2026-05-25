#!/usr/bin/env python3
"""
LLM Parser Module
Processes scraped data through Ollama for categorization and extraction.
"""

import requests
import json
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class LLMParser:
    """Parse and categorize scraped data using Ollama"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "mistral"):
        self.base_url = base_url
        self.model = model
    
    def parse_company_data(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse scraped company data into structured format.
        
        Args:
            scraped_data: Data from WebScraper
        
        Returns:
            Parsed company information
        """
        
        prompt = f"""Analyze this website data and extract company information.

Website Title: {scraped_data.get('title', 'N/A')}
Description: {scraped_data.get('description', 'N/A')}
Main Content: {scraped_data.get('text_content', 'N/A')[:300]}
Contact Emails: {scraped_data.get('contact_info', {}).get('emails', [])}

Extract and output ONLY this JSON:
{{
  "company_name": "extracted name or N/A",
  "industry": "categorized industry",
  "company_size": "estimated size (startup/small/medium/enterprise)",
  "technologies": ["list of technologies mentioned"],
  "description": "brief company description",
  "contact_email": "primary email or null",
  "website": "{scraped_data.get('url', 'N/A')}",
  "confidence": 0-100,
  "data_quality": "high/medium/low"
}}"""
        
        return self._call_ollama(prompt)
    
    def categorize_industry(self, company_data: Dict[str, Any]) -> str:
        """Categorize company into industry"""
        
        text = f"{company_data.get('title', '')} {company_data.get('description', '')}"
        
        prompt = f"""Categorize this company into ONE industry category.

Company Info: {text[:300]}

Industry categories: SaaS, FinTech, E-Commerce, Analytics, Cloud, AI/ML, Security, Healthcare, Marketing, Other

Respond with ONLY the category name."""
        
        response = self._call_ollama(prompt)
        if response and 'category' in response:
            return response['category']
        return "Other"
    
    def extract_leads(self, company_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract lead qualification data"""
        
        prompt = f"""Analyze this company for B2B lead qualification.

Company: {company_data.get('company_name', 'Unknown')}
Industry: {company_data.get('industry', 'Unknown')}
Size: {company_data.get('company_size', 'Unknown')}
Technologies: {company_data.get('technologies', [])}

Output ONLY this JSON:
{{
  "is_qualified_lead": true/false,
  "lead_score": 0-100,
  "tier": "hot/warm/cold",
  "contact_method": "email/phone/web",
  "next_action": "contact immediately/schedule demo/add to nurture/pass",
  "reasoning": "brief explanation"
}}"""
        
        return self._call_ollama(prompt)
    
    def _call_ollama(self, prompt: str) -> Optional[Dict[str, Any]]:
        """Call Ollama API and parse response"""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "temperature": 0
            }
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            
            output = response.json()['response']
            
            # Extract JSON from response
            json_start = output.find('{')
            json_end = output.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = output[json_start:json_end]
                return json.loads(json_str)
            
            logger.error(f"Could not parse JSON from response: {output[:100]}")
            return None
        
        except Exception as e:
            logger.error(f"Ollama error: {str(e)}")
            return None
