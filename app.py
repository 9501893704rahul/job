"""
.NET Developer Job Scraper Web Application
Real-time continuous scraper that never stops searching
"""

from flask import Flask, render_template, jsonify, request, send_file, Response
from flask_cors import CORS
import json
import csv
import io
from datetime import datetime
from typing import List, Optional, Dict
import re
import threading
import time
import requests
from bs4 import BeautifulSoup
import random
from queue import Queue
import hashlib

app = Flask(__name__)
CORS(app)

# Global storage for scraped contacts
SCRAPED_CONTACTS = []
SCRAPER_STATUS = {
    'running': False,
    'total_scraped': 0,
    'last_update': None,
    'current_source': None,
    'errors': 0
}
CONTACTS_LOCK = threading.Lock()
NEW_CONTACTS_QUEUE = Queue()

# Real-time scraper class
class RealTimeJobScraper:
    """Continuous real-time job scraper that never stops"""
    
    def __init__(self):
        self.running = False
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        self.email_pattern = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
        self.phone_pattern = re.compile(r'(?:\+91[-\s]?)?[6-9]\d{9}')
        self.seen_contacts = set()
        
        # Search queries for different job boards
        self.search_queries = [
            # Naukri
            "https://www.naukri.com/dot-net-developer-jobs",
            "https://www.naukri.com/asp-dot-net-developer-jobs",
            "https://www.naukri.com/dotnet-core-jobs",
            "https://www.naukri.com/c-sharp-developer-jobs",
            # Indeed
            "https://in.indeed.com/jobs?q=.net+developer",
            "https://in.indeed.com/jobs?q=asp.net+developer",
            # LinkedIn (public pages)
            "https://in.linkedin.com/jobs/dot-net-developer-jobs",
            # Glassdoor
            "https://www.glassdoor.co.in/Job/india-net-developer-jobs",
            # Shine
            "https://www.shine.com/job-search/dot-net-developer-jobs",
            # Monster
            "https://www.monsterindia.com/srp/results?query=.net+developer",
            # TimesJobs
            "https://www.timesjobs.com/candidate/job-search.html?searchType=personal498&from=submit&txtKeywords=.net+developer",
            # Freshersworld
            "https://www.freshersworld.com/jobs/jobsearch/.net-developer-jobs",
            # Cutshort
            "https://cutshort.io/jobs/asp-net-jobs",
            # Instahyre
            "https://www.instahyre.com/search-jobs/?job_type=&location=&skills=.net",
        ]
        
        # Company career pages to scrape
        self.company_pages = [
            "https://careers.infosys.com/",
            "https://careers.tcs.com/",
            "https://careers.wipro.com/",
            "https://www.hcltech.com/careers",
            "https://careers.cognizant.com/",
            "https://www.capgemini.com/careers",
            "https://careers.techmahindra.com/",
            "https://www.accenture.com/careers",
            "https://www.ltimindtree.com/india-careers/",
            "https://careers.mphasis.com/",
        ]
    
    def extract_emails(self, text: str) -> List[str]:
        """Extract email addresses from text"""
        emails = self.email_pattern.findall(text)
        filtered = [e for e in emails if not any(x in e.lower() for x in 
            ['example.com', 'test.com', 'domain.com', '.png', '.jpg', '.gif', 'sentry.io', 'schema.org'])]
        return list(set(filtered))
    
    def extract_phones(self, text: str) -> List[str]:
        """Extract Indian phone numbers from text"""
        phones = self.phone_pattern.findall(text)
        cleaned = []
        for phone in phones:
            clean_phone = re.sub(r'[-\s]', '', phone)
            if len(clean_phone) >= 10:
                cleaned.append(clean_phone[-10:])  # Get last 10 digits
        return list(set(cleaned))
    
    def generate_contact_id(self, contact: Dict) -> str:
        """Generate unique ID for a contact"""
        unique_str = f"{contact.get('company', '')}{contact.get('email', '')}{contact.get('phone', '')}"
        return hashlib.md5(unique_str.encode()).hexdigest()[:12]
    
    def scrape_url(self, url: str) -> Dict:
        """Scrape a single URL for contact information"""
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            text = soup.get_text(separator=' ')
            
            emails = self.extract_emails(text)
            phones = self.extract_phones(text)
            title = soup.title.string if soup.title else url
            
            return {
                'emails': emails,
                'phones': phones,
                'title': title,
                'url': url,
                'success': True
            }
        except Exception as e:
            return {
                'emails': [],
                'phones': [],
                'title': '',
                'url': url,
                'success': False,
                'error': str(e)
            }
    
    def search_google(self, query: str) -> List[str]:
        """Search Google for job postings (simulated with predefined URLs)"""
        # In production, you'd use Google Custom Search API or SerpAPI
        # For now, return relevant URLs based on query
        base_urls = [
            f"https://www.naukri.com/{query.replace(' ', '-')}-jobs",
            f"https://in.indeed.com/jobs?q={query.replace(' ', '+')}",
            f"https://www.shine.com/job-search/{query.replace(' ', '-')}-jobs",
        ]
        return base_urls
    
    def process_scraped_data(self, data: Dict, source: str):
        """Process scraped data and add to contacts"""
        global SCRAPED_CONTACTS, SCRAPER_STATUS
        
        for email in data.get('emails', []):
            contact_key = f"email:{email}"
            if contact_key not in self.seen_contacts:
                self.seen_contacts.add(contact_key)
                
                contact = {
                    'id': len(SCRAPED_CONTACTS) + 1000,
                    'company': data.get('title', 'Unknown Company')[:100],
                    'position': '.NET Developer',
                    'location': 'India',
                    'email': email,
                    'phone': None,
                    'whatsapp': None,
                    'website': data.get('url'),
                    'source': source,
                    'experience': 'Not specified',
                    'skills': '.NET, C#, ASP.NET',
                    'scraped_at': datetime.now().isoformat(),
                    'is_new': True
                }
                
                with CONTACTS_LOCK:
                    SCRAPED_CONTACTS.append(contact)
                    SCRAPER_STATUS['total_scraped'] += 1
                    NEW_CONTACTS_QUEUE.put(contact)
        
        for phone in data.get('phones', []):
            contact_key = f"phone:{phone}"
            if contact_key not in self.seen_contacts:
                self.seen_contacts.add(contact_key)
                
                contact = {
                    'id': len(SCRAPED_CONTACTS) + 1000,
                    'company': data.get('title', 'Unknown Company')[:100],
                    'position': '.NET Developer',
                    'location': 'India',
                    'email': None,
                    'phone': phone,
                    'whatsapp': phone,
                    'website': data.get('url'),
                    'source': source,
                    'experience': 'Not specified',
                    'skills': '.NET, C#, ASP.NET',
                    'scraped_at': datetime.now().isoformat(),
                    'is_new': True
                }
                
                with CONTACTS_LOCK:
                    SCRAPED_CONTACTS.append(contact)
                    SCRAPER_STATUS['total_scraped'] += 1
                    NEW_CONTACTS_QUEUE.put(contact)
    
    def run_continuous(self):
        """Run the scraper continuously"""
        global SCRAPER_STATUS
        
        self.running = True
        SCRAPER_STATUS['running'] = True
        
        while self.running:
            try:
                # Scrape job board URLs
                for url in self.search_queries:
                    if not self.running:
                        break
                    
                    SCRAPER_STATUS['current_source'] = url
                    SCRAPER_STATUS['last_update'] = datetime.now().isoformat()
                    
                    data = self.scrape_url(url)
                    if data['success']:
                        self.process_scraped_data(data, f"Job Board: {url[:50]}")
                    else:
                        SCRAPER_STATUS['errors'] += 1
                    
                    # Random delay to avoid rate limiting
                    time.sleep(random.uniform(5, 15))
                
                # Scrape company career pages
                for url in self.company_pages:
                    if not self.running:
                        break
                    
                    SCRAPER_STATUS['current_source'] = url
                    SCRAPER_STATUS['last_update'] = datetime.now().isoformat()
                    
                    data = self.scrape_url(url)
                    if data['success']:
                        self.process_scraped_data(data, f"Company: {url[:50]}")
                    else:
                        SCRAPER_STATUS['errors'] += 1
                    
                    time.sleep(random.uniform(5, 15))
                
                # Wait before next cycle
                time.sleep(60)  # Wait 1 minute before starting next cycle
                
            except Exception as e:
                SCRAPER_STATUS['errors'] += 1
                time.sleep(30)
    
    def stop(self):
        """Stop the scraper"""
        global SCRAPER_STATUS
        self.running = False
        SCRAPER_STATUS['running'] = False


# Initialize scraper
scraper = RealTimeJobScraper()
scraper_thread = None

# Job contacts data (initial seed data)
JOB_CONTACTS = [
    {
        "id": 1,
        "company": "Nihal Anand (Recruiter)",
        "position": ".NET Developer",
        "location": "Sector 63, Noida",
        "email": None,
        "phone": "8013446044",
        "whatsapp": "8013446044",
        "website": "https://linkedin.com/company/dotnet-openings",
        "source": "LinkedIn - DotNet Openings",
        "experience": "1+ years",
        "skills": ".NET Framework, ASP.NET, jQuery, SQL Server"
    },
    {
        "id": 2,
        "company": "Chetu India Pvt. Ltd.",
        "position": ".NET Developer / Sr. Software Engineer",
        "location": "A-186/187, Sec-63, Noida-201301",
        "email": None,
        "phone": "0120-4843777",
        "whatsapp": None,
        "website": "https://www.chetu.com/chetu-job/dotnetjob.php",
        "source": "Chetu Careers",
        "experience": "2-4 years",
        "skills": "ASP.NET, C#, MS-SQL Server, JavaScript, LINQ"
    },
    {
        "id": 3,
        "company": "ManekTech",
        "position": ".NET Developer",
        "location": "India",
        "email": "info@manektech.com",
        "phone": "+91 8511428441",
        "whatsapp": "+91 8511428441",
        "website": "https://www.manektech.com/hire-asp-net-developers",
        "source": "ManekTech Website",
        "experience": "2+ years",
        "skills": "ASP.NET, C#, .NET Core, SQL Server"
    },
    {
        "id": 4,
        "company": "Alphonic Network Solutions",
        "position": "ASP.NET Developer",
        "location": "Jaipur",
        "email": "info@alphonic.in",
        "phone": "+91 9887133338",
        "whatsapp": "+91 9887133338",
        "website": "https://www.alphonic.in/hire-dot-net-developer",
        "source": "Alphonic Website",
        "experience": "2+ years",
        "skills": "ASP.NET, C#, MVC, Web API"
    },
    {
        "id": 5,
        "company": "Omnist Techhub Solutions",
        "position": "ASP.NET Developer",
        "location": "India",
        "email": None,
        "phone": "+91-9711611791",
        "whatsapp": "+91-9711611791",
        "website": "https://omnisttechhub.com/hire-asp-dot-net-developers",
        "source": "Omnist Techhub Website",
        "experience": "3+ years",
        "skills": "ASP.NET Core, .NET Framework, SQL Server"
    },
    {
        "id": 6,
        "company": "Techcronus",
        "position": ".NET Developer",
        "location": "Ahmedabad",
        "email": "business@techcronus.com",
        "phone": "+91 8780928142",
        "whatsapp": "+91 87809 28142",
        "website": "https://www.techcronus.com/hire-dot-net-developer",
        "source": "Techcronus Website",
        "experience": "2-5 years",
        "skills": ".NET, C#, Azure, Microsoft Dynamics"
    },
    {
        "id": 7,
        "company": "World India",
        "position": ".NET Developer",
        "location": "Mumbai",
        "email": "sales@worldindia.com",
        "phone": "+91-22-408 11111",
        "whatsapp": None,
        "website": "https://www.worldindia.com/hire-Dot-net-developer-india.html",
        "source": "World India Website",
        "experience": "2+ years",
        "skills": "ASP.NET, C#, SQL Server, MVC"
    },
    {
        "id": 8,
        "company": "Classic Informatics",
        "position": "ASP.NET Developer",
        "location": "Gurugram/Chandigarh",
        "email": "hello@classicinformatics.com",
        "phone": "+91 74 2829 0271",
        "whatsapp": None,
        "website": "https://www.classicinformatics.com/hire-asp-net-developers/",
        "source": "Classic Informatics Website",
        "experience": "3+ years",
        "skills": "ASP.NET Core, Microservices, Azure"
    },
    {
        "id": 9,
        "company": "Destiny HR Group",
        "position": "IT Recruitment - .NET Jobs",
        "location": "Bangalore",
        "email": "Pankaj@destinyhrgroup.com",
        "phone": "+91 7503866196",
        "whatsapp": "+91 7503866196",
        "website": "https://www.destinyhrgroup.com/it-recruitment-agency-in-bangalore",
        "source": "Destiny HR Group Website",
        "experience": "All levels",
        "skills": "PHP, .NET, Java, Python, Angular, NodeJS"
    },
    {
        "id": 10,
        "company": "Briskstar Technologies",
        "position": ".NET Developer",
        "location": "Ahmedabad",
        "email": "sales@briskstar.com",
        "phone": "+91 79 4039 5353",
        "whatsapp": None,
        "website": "https://www.briskstar.com/hire-asp-net-developers",
        "source": "Briskstar Website",
        "experience": "2-6 years",
        "skills": "ASP.NET, C#, MVC, Web API, Azure"
    },
    {
        "id": 11,
        "company": "Delta Infosoft",
        "position": ".NET Developer",
        "location": "India",
        "email": "hr@deltainfosoft.com",
        "phone": None,
        "whatsapp": None,
        "website": None,
        "source": "LinkedIn",
        "experience": "2+ years",
        "skills": "ASP.NET, C#, SQL Server, Three-Tier Architecture"
    },
    {
        "id": 12,
        "company": "Coditas",
        "position": ".NET Developer",
        "location": "Viman Nagar, Pune",
        "email": "arya.asolkar@coditas.com",
        "phone": None,
        "whatsapp": None,
        "website": "https://www.coditas.com/careers",
        "source": "LinkedIn",
        "experience": "3-5 years",
        "skills": "C#, .NET Core, MVC, AWS"
    },
    {
        "id": 13,
        "company": "Gainwell Technologies",
        "position": "Sr. Web Developer (ASP.NET/C#)",
        "location": "Remote, USA",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://jobs.gainwelltechnologies.com/job/Any-city-Sr_-Web-Developer-%28ASP_NETC%29-ME-99999/1357158700/",
        "source": "Gainwell Careers",
        "experience": "5+ years",
        "skills": "ASP.NET, C#, Healthcare Technology"
    },
    {
        "id": 14,
        "company": "Boeing India",
        "position": "Associate Software Engineer (.NET Full Stack)",
        "location": "Chennai, Tamil Nadu",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://jobs.boeing.com/job/chennai/associate-software-engineer-net-full-stack/185/90755007344",
        "source": "Boeing Careers",
        "experience": "5+ years",
        "skills": ".NET Full Stack, C#, ASP.NET"
    },
    {
        "id": 15,
        "company": "Johnson Controls",
        "position": "Senior .NET Developer",
        "location": "Pune/Bangalore, India",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://jobs.johnsoncontrols.com/job/WD30260228",
        "source": "Johnson Controls Careers",
        "experience": "6+ years",
        "skills": ".NET, C#, Cross-functional development"
    },
    {
        "id": 16,
        "company": "Virtusa",
        "position": ".NET Developer [Bill Pay]",
        "location": "Chennai, India",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://www.virtusa.com/careers/in/chennai/core-tech-net/net-developer-bill-pay/creq243763",
        "source": "Virtusa Careers",
        "experience": "5-8 years",
        "skills": "C#.Net, VB.Net, ASP.NET MVC, SQL Server, .NET Core, AWS"
    },
    {
        "id": 17,
        "company": "Mphasis",
        "position": ".NET Developer/Architect",
        "location": "India",
        "email": "accomodationrequest@mphasis.com",
        "phone": None,
        "whatsapp": None,
        "website": "https://careers.mphasis.com/home/hot-jobs/skill-search/dotnet-jobs.html",
        "source": "Mphasis Careers",
        "experience": "5+ years",
        "skills": "C#, ASP.NET MVC, Web API, Angular, TDD"
    },
    {
        "id": 18,
        "company": "Infosys",
        "position": ".NET Developer",
        "location": "Hyderabad, Chennai, Bengaluru (Hybrid)",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://www.naukri.com/dot-net-developer-jobs-in-india",
        "source": "Naukri.com",
        "experience": "3-8 years",
        "skills": ".NET, C#, ASP.NET Core"
    },
    {
        "id": 19,
        "company": "CGI",
        "position": ".NET Developer",
        "location": "Bengaluru (Hybrid)",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://www.naukri.com/dot-net-developer-jobs-in-india",
        "source": "Naukri.com",
        "experience": "3-6 years",
        "skills": ".NET, C#, SQL Server"
    },
    {
        "id": 20,
        "company": "Capgemini",
        "position": ".NET Developer",
        "location": "Noida, Gurugram",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://www.naukri.com/dot-net-developer-jobs-in-india",
        "source": "Naukri.com",
        "experience": "3-7 years",
        "skills": ".NET, C#, Azure"
    },
    {
        "id": 21,
        "company": "LTIMindtree",
        "position": "Dot Net Developer",
        "location": "Delhi, Bangalore, Chennai, Hyderabad, Gurugram, Kolkata, Pune, Mumbai",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://www.ltimindtree.com/india-careers/",
        "source": "LTIMindtree Careers",
        "experience": "3+ years",
        "skills": ".NET, C#, Full Stack"
    },
    {
        "id": 22,
        "company": "CODEPOINT Softwares",
        "position": ".NET Core Developer",
        "location": "Kochi, Kerala",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://www.instagram.com/reel/DTsS2I5jnuT/",
        "source": "Instagram",
        "experience": "1-2 years",
        "skills": ".NET Core, C#"
    },
    {
        "id": 23,
        "company": "Insight Global",
        "position": ".NET Developer",
        "location": "San Diego, CA, USA",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://jobs.insightglobal.com/find_a_job/?miles=False&remote=False&srch=.NET+developer",
        "source": "Insight Global",
        "experience": "3+ years",
        "skills": ".NET, C#, SQL Server"
    },
    {
        "id": 24,
        "company": "Dev.Pro",
        "position": "Senior Software Engineer – .NET",
        "location": "Brazil (Remote)",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://www.remoterocketship.com/jobs/asp-net/",
        "source": "Remote Rocketship",
        "experience": "5+ years",
        "skills": "Angular, ASP.NET, Azure, Cloud, Redis, SQL, TypeScript"
    },
    {
        "id": 25,
        "company": "Datavail",
        "position": "Technical Specialist – .NET",
        "location": "India (Remote)",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://www.remoterocketship.com/jobs/asp-net/",
        "source": "Remote Rocketship",
        "experience": "5+ years",
        "skills": "ASP.NET, Azure, Docker, Microservices, React, SQL"
    },
    {
        "id": 26,
        "company": "Tietoevry",
        "position": "Senior Full Stack .NET Developer – Architect",
        "location": "Ukraine (Remote)",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://www.remoterocketship.com/jobs/asp-net/",
        "source": "Remote Rocketship",
        "experience": "6+ years",
        "skills": "ASP.NET, Azure, Entity Framework, JavaScript, React, Microservices"
    },
    {
        "id": 27,
        "company": "Fiserv",
        "position": "Senior .NET Software Developer",
        "location": "USA",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://careers.fiserv.com/us/en/job/R-10373971/Senior-Net-Software-Developer",
        "source": "Fiserv Careers",
        "experience": "6+ years",
        "skills": ".NET Core, .NET Framework, ASP.NET"
    },
    {
        "id": 28,
        "company": "Luxoft",
        "position": "Senior .NET Developer",
        "location": "Bengaluru, India",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://career.luxoft.com/jobs/senior-net-developer-12576",
        "source": "Luxoft Careers",
        "experience": "5+ years",
        "skills": "C#, VB.NET, .NET Core"
    },
    {
        "id": 29,
        "company": "Qualcomm",
        "position": ".NET Developer",
        "location": "Hyderabad, Telangana, India",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://careers.qualcomm.com/careers/job/446704850137--net-developer-hyderabad-telangana-india",
        "source": "Qualcomm Careers",
        "experience": "3+ years",
        "skills": ".NET, C#, Software Engineering"
    },
    {
        "id": 30,
        "company": "Bhawna Soni (Recruiter)",
        "position": ".NET Developer",
        "location": "Gurugram",
        "email": None,
        "phone": None,
        "whatsapp": None,
        "website": "https://linkedin.com/company/dotnet-openings",
        "source": "LinkedIn",
        "experience": "2-9 years",
        "skills": ".NET, C#, ASP.Net, SQL, .Net Core"
    },
]


@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')


@app.route('/api/contacts')
def get_contacts():
    """Get all contacts with optional filtering"""
    location = request.args.get('location', '').lower()
    has_email = request.args.get('has_email', '').lower() == 'true'
    has_phone = request.args.get('has_phone', '').lower() == 'true'
    search = request.args.get('search', '').lower()
    
    filtered = JOB_CONTACTS.copy()
    
    if location:
        filtered = [c for c in filtered if location in c['location'].lower()]
    
    if has_email:
        filtered = [c for c in filtered if c['email']]
    
    if has_phone:
        filtered = [c for c in filtered if c['phone']]
    
    if search:
        filtered = [c for c in filtered if 
                   search in c['company'].lower() or 
                   search in c['position'].lower() or
                   search in c['location'].lower() or
                   search in (c['skills'] or '').lower()]
    
    return jsonify({
        'contacts': filtered,
        'total': len(filtered),
        'with_email': len([c for c in filtered if c['email']]),
        'with_phone': len([c for c in filtered if c['phone']]),
        'with_whatsapp': len([c for c in filtered if c['whatsapp']])
    })


@app.route('/api/contacts/<int:contact_id>')
def get_contact(contact_id):
    """Get a single contact by ID"""
    contact = next((c for c in JOB_CONTACTS if c['id'] == contact_id), None)
    if contact:
        return jsonify(contact)
    return jsonify({'error': 'Contact not found'}), 404


@app.route('/api/export/csv')
def export_csv():
    """Export contacts to CSV"""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=JOB_CONTACTS[0].keys())
    writer.writeheader()
    writer.writerows(JOB_CONTACTS)
    
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'job_contacts_{datetime.now().strftime("%Y%m%d")}.csv'
    )


@app.route('/api/export/json')
def export_json():
    """Export contacts to JSON"""
    return send_file(
        io.BytesIO(json.dumps(JOB_CONTACTS, indent=2).encode('utf-8')),
        mimetype='application/json',
        as_attachment=True,
        download_name=f'job_contacts_{datetime.now().strftime("%Y%m%d")}.json'
    )


@app.route('/api/stats')
def get_stats():
    """Get statistics about contacts"""
    all_contacts = JOB_CONTACTS + SCRAPED_CONTACTS
    locations = {}
    for contact in all_contacts:
        loc = contact['location'].split(',')[0].strip()
        locations[loc] = locations.get(loc, 0) + 1
    
    return jsonify({
        'total_contacts': len(all_contacts),
        'with_email': len([c for c in all_contacts if c['email']]),
        'with_phone': len([c for c in all_contacts if c['phone']]),
        'with_whatsapp': len([c for c in all_contacts if c['whatsapp']]),
        'locations': locations,
        'scraped_count': len(SCRAPED_CONTACTS)
    })


@app.route('/api/scraper/start', methods=['POST'])
def start_scraper():
    """Start the real-time scraper"""
    global scraper, scraper_thread
    
    if SCRAPER_STATUS['running']:
        return jsonify({'status': 'already_running', 'message': 'Scraper is already running'})
    
    scraper = RealTimeJobScraper()
    scraper_thread = threading.Thread(target=scraper.run_continuous, daemon=True)
    scraper_thread.start()
    
    return jsonify({'status': 'started', 'message': 'Real-time scraper started'})


@app.route('/api/scraper/stop', methods=['POST'])
def stop_scraper():
    """Stop the real-time scraper"""
    global scraper
    
    if not SCRAPER_STATUS['running']:
        return jsonify({'status': 'not_running', 'message': 'Scraper is not running'})
    
    scraper.stop()
    return jsonify({'status': 'stopped', 'message': 'Scraper stopped'})


@app.route('/api/scraper/status')
def scraper_status():
    """Get scraper status"""
    return jsonify(SCRAPER_STATUS)


@app.route('/api/scraper/stream')
def scraper_stream():
    """Server-Sent Events stream for real-time updates"""
    def generate():
        while True:
            # Send status update
            status_data = json.dumps({
                'type': 'status',
                'data': SCRAPER_STATUS
            })
            yield f"data: {status_data}\n\n"
            
            # Send new contacts if available
            while not NEW_CONTACTS_QUEUE.empty():
                try:
                    contact = NEW_CONTACTS_QUEUE.get_nowait()
                    contact_data = json.dumps({
                        'type': 'new_contact',
                        'data': contact
                    })
                    yield f"data: {contact_data}\n\n"
                except:
                    break
            
            time.sleep(2)
    
    return Response(generate(), mimetype='text/event-stream')


@app.route('/api/contacts/all')
def get_all_contacts():
    """Get all contacts including scraped ones"""
    all_contacts = JOB_CONTACTS + SCRAPED_CONTACTS
    
    location = request.args.get('location', '').lower()
    has_email = request.args.get('has_email', '').lower() == 'true'
    has_phone = request.args.get('has_phone', '').lower() == 'true'
    search = request.args.get('search', '').lower()
    
    filtered = all_contacts.copy()
    
    if location:
        filtered = [c for c in filtered if location in c['location'].lower()]
    
    if has_email:
        filtered = [c for c in filtered if c['email']]
    
    if has_phone:
        filtered = [c for c in filtered if c['phone']]
    
    if search:
        filtered = [c for c in filtered if 
                   search in c['company'].lower() or 
                   search in c['position'].lower() or
                   search in c['location'].lower() or
                   search in (c.get('skills') or '').lower()]
    
    return jsonify({
        'contacts': filtered,
        'total': len(filtered),
        'with_email': len([c for c in filtered if c['email']]),
        'with_phone': len([c for c in filtered if c['phone']]),
        'with_whatsapp': len([c for c in filtered if c['whatsapp']]),
        'scraped_count': len(SCRAPED_CONTACTS),
        'scraper_running': SCRAPER_STATUS['running']
    })


@app.route('/api/scraper/add-url', methods=['POST'])
def add_scraper_url():
    """Add a custom URL to scrape"""
    global scraper
    
    data = request.get_json()
    url = data.get('url')
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    scraper.search_queries.append(url)
    return jsonify({'status': 'added', 'message': f'URL added: {url}'})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=12000, debug=True, threaded=True)
