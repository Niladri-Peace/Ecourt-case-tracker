# Court Data Fetcher & Mini-Dashboard

A Flask web application that scrapes case details from the **South 24 Parganas District Court** website and displays them in a user-friendly dashboard.

## 🎯 Project Overview

This project is part of an internship assignment to build a court data fetcher that:
- Fetches case details from Indian court websites
- Stores queries and responses in a local database
- Displays parsed case information in a clean interface
- Provides search history functionality

## 🏛️ Data Source

**South 24 Parganas District Court**
- Website: https://south24parganas.dcourts.gov.in/
- Search endpoint: `/case-status-search-by-case-number/`
- **No CAPTCHA required** (unlike national eCourts portal)
- Supports various search types: Case Number, FIR, Party Name, etc.

## ✨ Features

- 🔍 **Real-time case search** by case number and year
- 📄 **Case details extraction**: parties, dates, status, judge info
- 💾 **Query history storage** in SQLite database
- 📱 **Mobile-friendly interface** with Bootstrap
- 🛡️ **Error handling** for network issues and invalid cases
- 📊 **Search history dashboard**

## 🛠️ Tech Stack

- **Backend**: Python Flask
- **Database**: SQLite3
- **Frontend**: HTML, CSS, Bootstrap 5
- **Scraping**: Requests + BeautifulSoup4
- **Styling**: Bootstrap 5.1.3

## 📦 Installation & Setup

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### 1. Clone/Download the Project
```bash
cd "Task 1"
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

### 4. Access the Web App
Open your browser and go to: `http://127.0.0.1:5000`

## 🎮 How to Use

1. **Select Case Type**: Choose from Civil, Criminal, Miscellaneous, Appeal, Revision, or Writ
2. **Enter Case Number**: Input the numeric part of the case number (e.g., 123, 456)
3. **Select Filing Year**: Choose the year when the case was filed
4. **Click "Search Case Details"**: The app will fetch and display the case information
5. **View History**: Click "View Search History" to see previous searches

## 📁 Project Structure

```
Task 1/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── db.sqlite3            # SQLite database (auto-created)
├── last_case.html        # Debug file (saved HTML responses)
├── templates/
│   ├── index.html        # Main search form
│   ├── results.html      # Case details display
│   └── history.html      # Search history page
└── README.md             # This file
```

## 🔧 Configuration

### Environment Variables (Optional)
Create a `.env` file for production:
```env
FLASK_SECRET_KEY=your-secret-key-here
FLASK_ENV=production
DATABASE_URL=sqlite:///db.sqlite3
```

### Database Schema
The app automatically creates a SQLite database with the following table:
```sql
CREATE TABLE queries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_type TEXT,
    case_number TEXT,
    filing_year TEXT,
    raw_response TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🚀 Deployment Options

### Local Development
```bash
python app.py
```

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 🔍 Scraping Strategy

### Why South 24 Parganas District Court?
- **No CAPTCHA**: Unlike the national eCourts portal, this site doesn't require CAPTCHA solving
- **Simple Forms**: Standard HTML forms without complex JavaScript
- **Reliable**: Less anti-bot protection compared to central government sites
- **Accessible**: Public case search without login requirements

### Data Extraction Process
1. **Form Submission**: Automatically detects and submits the case search form
2. **HTML Parsing**: Uses BeautifulSoup to extract case details from result tables
3. **Field Mapping**: Maps court-specific field names to standard output format
4. **Error Handling**: Gracefully handles "case not found" and network errors

## 🛡️ Error Handling

The application handles various error scenarios:
- **Case Not Found**: User-friendly message when case doesn't exist
- **Network Errors**: Timeout and connection error handling
- **Invalid Input**: Form validation for required fields
- **Server Issues**: Graceful degradation when court website is down

## 📊 Sample Output

When a case is found, the app displays:
- **Parties**: Petitioner(s) and Respondent(s) with their advocates
- **Filing Date**: When the case was registered
- **Hearing Dates**: Next hearing or last hearing date
- **Decision Date**: If case is disposed
- **Case Status**: Current status (Pending/Disposed)
- **Judge**: Presiding judge or court details
- **PDF Links**: Links to orders/judgments (if available)

## 🔮 Future Enhancements

- [ ] **Multiple Court Support**: Add more district courts
- [ ] **Advanced Search**: Search by party name, advocate, etc.
- [ ] **PDF Download**: Direct PDF download functionality
- [ ] **Export Features**: Export search results to CSV/Excel
- [ ] **Notifications**: Email alerts for case updates
- [ ] **API Endpoints**: RESTful API for programmatic access

## 🐛 Known Issues

- **Limited to Case Number Search**: Currently only supports case number-based search
- **Court-Specific**: Works only with South 24 Parganas District Court
- **No Real-time Updates**: Data is fetched on-demand, not automatically updated

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

This is an internship assignment project. For educational purposes only.

## 📞 Support

For issues or questions:
1. Check the search history for similar queries
2. Verify case number and year are correct
3. Ensure internet connection is stable
4. Check if the court website is accessible

---

**Built for Internship Assignment | Task 1: Court Data Fetcher & Mini-Dashboard**
