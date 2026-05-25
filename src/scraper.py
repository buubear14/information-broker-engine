#!/usr/bin/env python3
"""
Web Scraper Module
Collects company information from websites.
"""

import requests
from bs4 import BeautifulSoup
import logging
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse

logger = logging.getLogger(__name__)


class WebScraper:
    """Scrapes company websites for B2B lead data"""
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_website(self, url: str) -> Optional[Dict[str, str]]:
        """
        Scrape a website for company information.
        
        Args:
            url: Website URL to scrape
        
        Returns:
            Dictionary with extracted data or None if failed
        """
        try:
            if not url.startswith('http'):
                url = f'https://{url}'
            
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            data = {
                'url': url,
                'title': self._extract_title(soup),
                'description': self._extract_meta_description(soup),
                'headings': self._extract_headings(soup),
                'contact_info': self._extract_contact(soup),
                'links': self._extract_links(soup, url),
                'text_content': self._extract_main_text(soup)
            }
            
            logger.info(f"✓ Scraped: {url}")
            return data
        
        except requests.RequestException as e:
            logger.error(f"✗ Failed to scrape {url}: {str(e)}")
            return None
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('title')
        return title_tag.get_text().strip() if title_tag else "N/A"
    
    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description"""
        meta = soup.find('meta', attrs={'name': 'description'})
        if meta and meta.get('content'):
            return meta['content'].strip()
        return "N/A"
    
    def _extract_headings(self, soup: BeautifulSoup) -> List[str]:
        """Extract main headings"""
        headings = []
        for h in soup.find_all(['h1', 'h2'], limit=5):
            text = h.get_text().strip()
            if text and len(text) < 200:
                headings.append(text)
        return headings
    
    def _extract_contact(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract contact information"""
        emails = []
        phones = []
        
        # Find email links
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            if href.startswith('mailto:'):
                emails.append(href.replace('mailto:', ''))
            elif href.startswith('tel:'):
                phones.append(href.replace('tel:', ''))
        
        # Search for email patterns in text
        import re
        text_content = soup.get_text()
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        found_emails = re.findall(email_pattern, text_content)
        emails.extend(found_emails)
        
        return {
            'emails': list(set(emails[:5])),  # Limit to 5, remove duplicates
            'phones': list(set(phones[:3]))
        }
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract relevant links"""
        links = []
        for link in soup.find_all('a', href=True, limit=10):
            href = link.get('href', '')
            if href.startswith('http') or href.startswith('/'):
                full_url = urljoin(base_url, href)
                links.append(full_url)
        return links
    
    def _extract_main_text(self, soup: BeautifulSoup) -> str:
        """Extract main text content"""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text[:500] if text else "N/A"


class MultiSiteScraperexecutor:
    """Scrapes multiple websites"""
    
    def __init__(self):
        self.scraper = WebScraper()
        self.results: List[Dict] = []
    
    def scrape_urls(self, urls: List[str]) -> List[Dict]:
        """Scrape multiple URLs"""
        self.results = []
        
        for url in urls:
            data = self.scraper.scrape_website(url)
            if data:
                self.results.append(data)
        
        return self.results
    
    def get_results(self) -> List[Dict]:
        """Get all scraped results"""
        return self.results
