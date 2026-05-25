#!/usr/bin/env python3
"""
Example 1: Full Pipeline
Demonstrates end-to-end processing from URL to qualified lead.
"""

import sys
sys.path.insert(0, '..')

from src.pipeline import InformationBrokerPipeline
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')


def main():
    print("=" * 80)
    print("INFORMATION BROKER ENGINE - EXAMPLE 1: Full Pipeline")
    print("=" * 80)
    print()
    
    # Initialize pipeline
    pipeline = InformationBrokerPipeline()
    
    # Example company websites to process
    # Note: Replace with actual B2B websites you want to scrape
    urls = [
        "https://www.techcorp.example.com",  # Mock URL
        "https://www.dataflow.example.com",  # Mock URL
    ]
    
    print(f"📋 Processing {len(urls)} websites...")
    print()
    
    # Process URLs
    results = pipeline.process_urls(urls)
    
    # Print results summary
    print("\n" + "=" * 80)
    print("RESULTS SUMMARY")
    print("=" * 80)
    
    for i, result in enumerate(results, 1):
        if "error" not in result:
            print(f"\n{i}. {result.get('company_name', 'Unknown')}")
            print(f"   Industry: {result.get('industry', 'Unknown')}")
            print(f"   Lead Score: {result.get('lead_score', 'N/A')}/100")
            print(f"   Tier: {result.get('tier', 'Unknown').upper() if result.get('tier') else 'Unknown'}")
            print(f"   Next Action: {result.get('next_action', 'Unknown')}")
            print(f"   Contact: {result.get('contact_email', 'Not found')}")
        else:
            print(f"\n{i}. Error: {result['error']}")
    
    # Get report
    print("\n" + "=" * 80)
    print("PIPELINE REPORT")
    print("=" * 80)
    report = pipeline.get_report()
    print(json.dumps(report, indent=2))
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
