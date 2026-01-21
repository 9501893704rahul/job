# .NET Developer Job Scraper 🔍

A real-time web scraper that continuously finds HR emails and phone numbers for .NET developer job applications in India.

## Features ✨

- **Real-Time Scraping**: Continuously scrapes job boards for new contacts
- **30+ Pre-loaded Contacts**: Curated list of HR contacts with emails and phone numbers
- **Live Updates**: Server-Sent Events for real-time notifications
- **Export Options**: Download contacts as CSV or JSON
- **Search & Filter**: Filter by location, email availability, phone availability
- **One-Click Actions**: Send email, call, or WhatsApp directly from the app
- **Custom URL Support**: Add your own URLs to scrape

## Screenshots 📸

The application features a modern dark theme with:
- Real-time scraper control panel
- Contact cards with action buttons
- Statistics dashboard
- Search and filter options

## Tech Stack 🛠️

- **Backend**: Python, Flask
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Scraping**: BeautifulSoup4, Requests
- **Real-time**: Server-Sent Events (SSE)

## Installation 🚀

1. Clone the repository:
```bash
git clone https://github.com/9501893704rahul/job.git
cd job
```

2. Install dependencies:
```bash
pip install flask flask-cors requests beautifulsoup4
```

3. Run the application:
```bash
python app.py
```

4. Open your browser and navigate to:
```
http://localhost:12000
```

## API Endpoints 📡

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main web interface |
| `/api/contacts/all` | GET | Get all contacts with filtering |
| `/api/scraper/start` | POST | Start real-time scraper |
| `/api/scraper/stop` | POST | Stop scraper |
| `/api/scraper/status` | GET | Get scraper status |
| `/api/scraper/stream` | GET | SSE stream for real-time updates |
| `/api/export/csv` | GET | Export contacts as CSV |
| `/api/export/json` | GET | Export contacts as JSON |

## Usage 💡

### Start Scraping
1. Click the "Start Scraping" button
2. Watch as new contacts are found in real-time
3. New contacts appear with a green highlight

### Filter Contacts
- Use the search box to find specific companies or skills
- Filter by location (e.g., "Bangalore", "Pune")
- Check "Has Email" or "Has Phone" to filter contacts

### Export Contacts
- Click "Export CSV" or "Export JSON" to download all contacts
- Use "Copy All Emails" or "Copy All Phones" for quick copying

### Add Custom URLs
- Enter a company career page URL
- Click "Add URL" to include it in the scraping queue

## Pre-loaded Contacts 📋

The app comes with 30+ verified contacts including:
- **Recruiters**: Nihal Anand, Bhawna Soni
- **Companies**: Chetu, ManekTech, Alphonic, Techcronus, etc.
- **MNCs**: Infosys, TCS, Wipro, Boeing, Johnson Controls, etc.

## Job Boards Scraped 🌐

- Naukri.com
- Indeed India
- LinkedIn Jobs
- Glassdoor India
- Shine.com
- Monster India
- TimesJobs
- Cutshort
- Instahyre

## Contributing 🤝

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License 📄

This project is open source and available under the MIT License.

## Disclaimer ⚠️

This tool is for educational purposes only. Please respect website terms of service and rate limits when scraping. Always verify contact information before reaching out.

## Author 👨‍💻

Created by Rahul

---

⭐ Star this repo if you find it helpful!
