#!/usr/bin/env python3
"""
Information Broker Pipeline
End-to-end pipeline for B2B lead generation and categorization.
"""

import logging
from typing import List, Dict, Any

from .scraper import WebScraper
from .parser import LLMParser
from .validator import DataValidator, DataCleaner
from .database import LeadsDatabase

logger = logging.getLogger(__name__)


class InformationBrokerPipeline:
    """
    End-to-end pipeline:
    Website URLs → Scrape → Parse → Validate → Clean → Store
    """
    
    def __init__(self, storage_dir: str = "./data"):
        self.scraper = WebScraper()
        self.parser = LLMParser()
        self.validator = DataValidator()
        self.cleaner = DataCleaner()
        self.database = LeadsDatabase(storage_dir)
    
    def process_url(self, url: str) -> Dict[str, Any]:
        """Process a single URL through the pipeline"""
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing: {url}")
        logger.info(f"{'='*60}")
        
        # Step 1: Scrape
        logger.info("Step 1: Scraping website...")
        scraped_data = self.scraper.scrape_website(url)
        
        if not scraped_data:
            logger.error("Failed to scrape website")
            return {"error": "scraping_failed"}
        
        logger.info(f"✓ Scraped {len(scraped_data)} fields")
        
        # Step 2: Parse with LLM
        logger.info("Step 2: Parsing with LLM...")
        company_data = self.parser.parse_company_data(scraped_data)
        
        if not company_data:
            logger.error("Failed to parse data")
            return {"error": "parsing_failed"}
        
        logger.info(f"✓ Extracted: {company_data.get('company_name', 'Unknown')}")
        
        # Step 3: Extract lead qualification
        logger.info("Step 3: Extracting lead qualification...")
        lead_data = self.parser.extract_leads(company_data)
        
        if lead_data:
            company_data.update(lead_data)
        
        logger.info(f"✓ Lead score: {company_data.get('lead_score', 'N/A')}")
        
        # Step 4: Validate
        logger.info("Step 4: Validating data...")
        is_valid, errors = self.validator.validate_lead(company_data)
        
        if not is_valid:
            logger.warning(f"Validation errors: {errors}")
        else:
            logger.info("✓ Data valid")
        
        # Step 5: Clean
        logger.info("Step 5: Cleaning data...")
        cleaned_lead = self.cleaner.clean_lead(company_data)
        logger.info("✓ Data cleaned")
        
        # Step 6: Store
        logger.info("Step 6: Storing lead...")
        if self.database.add_lead(cleaned_lead):
            logger.info("✓ Lead stored")
        else:
            logger.error("Failed to store lead")
        
        return cleaned_lead
    
    def process_urls(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Process multiple URLs"""
        results = []
        
        for i, url in enumerate(urls, 1):
            logger.info(f"\n[{i}/{len(urls)}] Processing URL...")
            result = self.process_url(url)
            results.append(result)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Pipeline complete: {len(results)} leads processed")
        logger.info(f"{'='*60}\n")
        
        return results
    
    def get_report(self) -> Dict[str, Any]:
        """Get pipeline report"""
        return self.database.generate_report()
