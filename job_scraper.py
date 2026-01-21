"""
.NET Developer Job Scraper
Scrapes job postings to find HR emails and phone numbers for job applications
"""

import re
import json
import csv
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Optional
import requests
from bs4 import BeautifulSoup
import time
import random


@dataclass
class JobContact:
    """Data class to store job contact information"""
    company: str
    position: str
    location: str
    email: Optional[str]
    phone: Optional[str]
    whatsapp: Optional[str]
    website: Optional[str]
    source: str
    scraped_at: str


class JobScraper:
    """Scraper to find .NET developer job contacts"""
    
    def __init__(self):
        self.contacts: List[JobContact] = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        
        # Regex patterns for extracting contact info
        self.email_pattern = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
        self.phone_pattern = re.compile(r'(?:\+91[-\s]?)?(?:\d{10}|\d{5}[-\s]?\d{5}|\d{4}[-\s]?\d{3}[-\s]?\d{3})')
        self.indian_phone_pattern = re.compile(r'(?:\+91[-\s]?)?[6-9]\d{9}')
    
    def extract_emails(self, text: str) -> List[str]:
        """Extract email addresses from text"""
        emails = self.email_pattern.findall(text)
        # Filter out common non-HR emails
        filtered = [e for e in emails if not any(x in e.lower() for x in ['example.com', 'test.com', 'domain.com', '.png', '.jpg', '.gif'])]
        return list(set(filtered))
    
    def extract_phones(self, text: str) -> List[str]:
        """Extract phone numbers from text"""
        phones = self.indian_phone_pattern.findall(text)
        # Clean and format phone numbers
        cleaned = []
        for phone in phones:
            clean_phone = re.sub(r'[-\s]', '', phone)
            if len(clean_phone) >= 10:
                cleaned.append(clean_phone)
        return list(set(cleaned))
    
    def scrape_url(self, url: str) -> dict:
        """Scrape a single URL for contact information"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Get all text content
            text = soup.get_text(separator=' ')
            
            # Extract contacts
            emails = self.extract_emails(text)
            phones = self.extract_phones(text)
            
            return {
                'emails': emails,
                'phones': phones,
                'title': soup.title.string if soup.title else '',
                'success': True
            }
        except Exception as e:
            return {
                'emails': [],
                'phones': [],
                'title': '',
                'success': False,
                'error': str(e)
            }
    
    def add_manual_contacts(self):
        """Add manually curated contacts from research"""
        manual_contacts = [
            JobContact(
                company="Nihal Anand (Recruiter)",
                position=".NET Developer",
                location="Sector 63, Noida",
                email=None,
                phone="8013446044",
                whatsapp="8013446044",
                website="https://linkedin.com/company/dotnet-openings",
                source="LinkedIn - DotNet Openings",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Chetu India Pvt. Ltd.",
                position=".NET Developer / Sr. Software Engineer",
                location="A-186/187, Sec-63, Noida-201301",
                email=None,
                phone="0120-4843777",
                whatsapp=None,
                website="https://www.chetu.com/chetu-job/dotnetjob.php",
                source="Chetu Careers",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="ManekTech",
                position=".NET Developer",
                location="India",
                email="info@manektech.com",
                phone="+91 8511428441",
                whatsapp="+91 8511428441",
                website="https://www.manektech.com/hire-asp-net-developers",
                source="ManekTech Website",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Alphonic Network Solutions",
                position="ASP.NET Developer",
                location="Jaipur",
                email="info@alphonic.in",
                phone="+91 9887133338",
                whatsapp="+91 9887133338",
                website="https://www.alphonic.in/hire-dot-net-developer",
                source="Alphonic Website",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Omnist Techhub Solutions",
                position="ASP.NET Developer",
                location="India",
                email=None,
                phone="+91-9711611791",
                whatsapp="+91-9711611791",
                website="https://omnisttechhub.com/hire-asp-dot-net-developers",
                source="Omnist Techhub Website",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Techcronus",
                position=".NET Developer",
                location="Ahmedabad",
                email="business@techcronus.com",
                phone="+91 8780928142",
                whatsapp="+91 87809 28142",
                website="https://www.techcronus.com/hire-dot-net-developer",
                source="Techcronus Website",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="World India",
                position=".NET Developer",
                location="Mumbai",
                email="sales@worldindia.com",
                phone="+91-22-408 11111",
                whatsapp=None,
                website="https://www.worldindia.com/hire-Dot-net-developer-india.html",
                source="World India Website",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Classic Informatics",
                position="ASP.NET Developer",
                location="Gurugram/Chandigarh",
                email="hello@classicinformatics.com",
                phone="+91 74 2829 0271",
                whatsapp=None,
                website="https://www.classicinformatics.com/hire-asp-net-developers/",
                source="Classic Informatics Website",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Destiny HR Group",
                position="IT Recruitment - .NET Jobs",
                location="Bangalore",
                email="Pankaj@destinyhrgroup.com",
                phone="+91 7503866196",
                whatsapp="+91 7503866196",
                website="https://www.destinyhrgroup.com/it-recruitment-agency-in-bangalore",
                source="Destiny HR Group Website",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Briskstar Technologies",
                position=".NET Developer",
                location="Ahmedabad",
                email="sales@briskstar.com",
                phone="+91 79 4039 5353",
                whatsapp=None,
                website="https://www.briskstar.com/hire-asp-net-developers",
                source="Briskstar Website",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Delta Infosoft",
                position=".NET Developer",
                location="India",
                email="hr@deltainfosoft.com",
                phone=None,
                whatsapp=None,
                website=None,
                source="LinkedIn",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Coditas",
                position=".NET Developer",
                location="Viman Nagar, Pune",
                email="arya.asolkar@coditas.com",
                phone=None,
                whatsapp=None,
                website="https://www.coditas.com/careers",
                source="LinkedIn",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Gainwell Technologies",
                position="Sr. Web Developer (ASP.NET/C#)",
                location="Remote, USA",
                email=None,
                phone=None,
                whatsapp=None,
                website="https://jobs.gainwelltechnologies.com/job/Any-city-Sr_-Web-Developer-%28ASP_NETC%29-ME-99999/1357158700/",
                source="Gainwell Careers",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Boeing India",
                position="Associate Software Engineer (.NET Full Stack)",
                location="Chennai, Tamil Nadu",
                email=None,
                phone=None,
                whatsapp=None,
                website="https://jobs.boeing.com/job/chennai/associate-software-engineer-net-full-stack/185/90755007344",
                source="Boeing Careers",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Johnson Controls",
                position="Senior .NET Developer",
                location="Pune/Bangalore, India",
                email=None,
                phone=None,
                whatsapp=None,
                website="https://jobs.johnsoncontrols.com/job/WD30260228",
                source="Johnson Controls Careers",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Virtusa",
                position=".NET Developer [Bill Pay]",
                location="Chennai, India",
                email=None,
                phone=None,
                whatsapp=None,
                website="https://www.virtusa.com/careers/in/chennai/core-tech-net/net-developer-bill-pay/creq243763",
                source="Virtusa Careers",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Mphasis",
                position=".NET Developer/Architect",
                location="India",
                email="accomodationrequest@mphasis.com",
                phone=None,
                whatsapp=None,
                website="https://careers.mphasis.com/home/hot-jobs/skill-search/dotnet-jobs.html",
                source="Mphasis Careers",
                scraped_at=datetime.now().isoformat()
            ),
            JobContact(
                company="Quickway Infosystems",
                position=".NET Core Developer",
                location="India",
                email=None,
                phone=None,
                whatsapp=None,
                website="https://www.quickwayinfosystems.com/hire-dot-net-core-developers/",
                source="Quickway Website",
                scraped_at=datetime.now().isoformat()
            ),
        ]
        
        self.contacts.extend(manual_contacts)
    
    def export_to_csv(self, filename: str = "job_contacts.csv"):
        """Export contacts to CSV file"""
        if not self.contacts:
            print("No contacts to export!")
            return
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=asdict(self.contacts[0]).keys())
            writer.writeheader()
            for contact in self.contacts:
                writer.writerow(asdict(contact))
        
        print(f"✅ Exported {len(self.contacts)} contacts to {filename}")
    
    def export_to_json(self, filename: str = "job_contacts.json"):
        """Export contacts to JSON file"""
        if not self.contacts:
            print("No contacts to export!")
            return
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump([asdict(c) for c in self.contacts], f, indent=2, ensure_ascii=False)
        
        print(f"✅ Exported {len(self.contacts)} contacts to {filename}")
    
    def display_contacts(self):
        """Display all contacts in a formatted way"""
        print("\n" + "="*80)
        print("📋 .NET DEVELOPER JOB CONTACTS")
        print("="*80)
        
        for i, contact in enumerate(self.contacts, 1):
            print(f"\n{i}. {contact.company}")
            print(f"   📌 Position: {contact.position}")
            print(f"   📍 Location: {contact.location}")
            if contact.email:
                print(f"   📧 Email: {contact.email}")
            if contact.phone:
                print(f"   📞 Phone: {contact.phone}")
            if contact.whatsapp:
                print(f"   💬 WhatsApp: {contact.whatsapp}")
            if contact.website:
                print(f"   🔗 Website: {contact.website}")
            print(f"   📰 Source: {contact.source}")
        
        print("\n" + "="*80)
        print(f"Total Contacts: {len(self.contacts)}")
        print("="*80)
    
    def get_contacts_with_email(self) -> List[JobContact]:
        """Get only contacts that have email addresses"""
        return [c for c in self.contacts if c.email]
    
    def get_contacts_with_phone(self) -> List[JobContact]:
        """Get only contacts that have phone numbers"""
        return [c for c in self.contacts if c.phone]
    
    def run(self):
        """Run the scraper"""
        print("🔍 Starting .NET Developer Job Contact Scraper...")
        print("-" * 50)
        
        # Add manually curated contacts
        print("📥 Loading curated job contacts...")
        self.add_manual_contacts()
        
        print(f"✅ Loaded {len(self.contacts)} contacts")
        
        # Display contacts
        self.display_contacts()
        
        # Export to files
        self.export_to_csv()
        self.export_to_json()
        
        # Summary
        email_contacts = self.get_contacts_with_email()
        phone_contacts = self.get_contacts_with_phone()
        
        print("\n📊 SUMMARY")
        print("-" * 30)
        print(f"Total Contacts: {len(self.contacts)}")
        print(f"Contacts with Email: {len(email_contacts)}")
        print(f"Contacts with Phone: {len(phone_contacts)}")


if __name__ == "__main__":
    scraper = JobScraper()
    scraper.run()
