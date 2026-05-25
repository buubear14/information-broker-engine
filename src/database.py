#!/usr/bin/env python3
"""
Database/Storage Module
Stores processed lead data to local files or database.
"""

import json
import logging
from typing import Dict, List, Any
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class LocalStorage:
    """Store leads in local JSON files"""
    
    def __init__(self, storage_dir: str = "./data"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    def save_lead(self, lead: Dict[str, Any]) -> bool:
        """Save a single lead"""
        try:
            company_name = lead.get('company_name', 'unknown').replace(' ', '_')
            filename = self.storage_dir / f"{company_name}_{datetime.now().timestamp()}.json"
            
            with open(filename, 'w') as f:
                json.dump(lead, f, indent=2, default=str)
            
            logger.info(f"✓ Saved: {filename}")
            return True
        except Exception as e:
            logger.error(f"Failed to save lead: {str(e)}")
            return False
    
    def save_leads_batch(self, leads: List[Dict[str, Any]]) -> int:
        """Save multiple leads"""
        saved_count = 0
        for lead in leads:
            if self.save_lead(lead):
                saved_count += 1
        return saved_count
    
    def get_leads_by_tier(self, tier: str) -> List[Dict[str, Any]]:
        """Retrieve leads by tier"""
        leads = []
        
        for file in self.storage_dir.glob("*.json"):
            try:
                with open(file, 'r') as f:
                    lead = json.load(f)
                    if lead.get('tier') == tier:
                        leads.append(lead)
            except Exception as e:
                logger.error(f"Error reading {file}: {str(e)}")
        
        return leads
    
    def export_all(self) -> List[Dict[str, Any]]:
        """Export all leads"""
        leads = []
        
        for file in self.storage_dir.glob("*.json"):
            try:
                with open(file, 'r') as f:
                    leads.append(json.load(f))
            except Exception as e:
                logger.error(f"Error reading {file}: {str(e)}")
        
        logger.info(f"Exported {len(leads)} leads")
        return leads
    
    def export_to_csv(self, filename: str = "leads.csv") -> bool:
        """Export leads to CSV"""
        try:
            import csv
            leads = self.export_all()
            
            if not leads:
                logger.warning("No leads to export")
                return False
            
            # Get all unique keys
            keys = set()
            for lead in leads:
                keys.update(lead.keys())
            
            filepath = self.storage_dir / filename
            with open(filepath, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=sorted(keys))
                writer.writeheader()
                writer.writerows(leads)
            
            logger.info(f"✓ Exported to CSV: {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to export CSV: {str(e)}")
            return False


class LeadsDatabase:
    """Higher-level interface for lead storage"""
    
    def __init__(self, storage_dir: str = "./data"):
        self.storage = LocalStorage(storage_dir)
    
    def add_lead(self, lead: Dict[str, Any]) -> bool:
        """Add a lead"""
        return self.storage.save_lead(lead)
    
    def add_leads(self, leads: List[Dict[str, Any]]) -> int:
        """Add multiple leads"""
        return self.storage.save_leads_batch(leads)
    
    def get_hot_leads(self) -> List[Dict[str, Any]]:
        """Get hot leads"""
        return self.storage.get_leads_by_tier('hot')
    
    def get_warm_leads(self) -> List[Dict[str, Any]]:
        """Get warm leads"""
        return self.storage.get_leads_by_tier('warm')
    
    def get_cold_leads(self) -> List[Dict[str, Any]]:
        """Get cold leads"""
        return self.storage.get_leads_by_tier('cold')
    
    def get_all(self) -> List[Dict[str, Any]]:
        """Get all leads"""
        return self.storage.export_all()
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate leads report"""
        leads = self.get_all()
        
        report = {
            "total_leads": len(leads),
            "by_tier": {
                "hot": len(self.get_hot_leads()),
                "warm": len(self.get_warm_leads()),
                "cold": len(self.get_cold_leads())
            },
            "by_industry": {},
            "average_score": 0
        }
        
        # Count by industry
        for lead in leads:
            industry = lead.get('industry', 'unknown')
            report["by_industry"][industry] = report["by_industry"].get(industry, 0) + 1
        
        # Calculate average score
        if leads:
            total_score = sum(lead.get('lead_score', 0) for lead in leads)
            report["average_score"] = round(total_score / len(leads), 1)
        
        logger.info(f"Generated report: {report}")
        return report
