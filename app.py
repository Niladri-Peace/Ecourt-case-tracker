from flask import Flask, render_template, request, redirect, url_for, flash
import requests
from bs4 import BeautifulSoup
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'
DATABASE = 'db.sqlite3'

# Database setup
def get_db():
    conn = sqlite3.connect(DATABASE)
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_type TEXT,
                case_number TEXT,
                filing_year TEXT,
                raw_response TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

@app.before_request
def setup():
    if not hasattr(app, 'db_initialized'):
        init_db()
        app.db_initialized = True

def extract_case_details(soup):
    # Extract case details from South 24 Parganas District Court HTML
    details = {
        'parties': 'N/A',
        'filing_date': 'N/A',
        'hearing_dates': 'N/A',
        'decision_date': 'N/A',
        'case_status': 'N/A',
        'judge': 'N/A',
        'pdf_link': '#'
    }
    
    # Look for case details in various table structures
    # Try to find case information in tables
    tables = soup.find_all('table')
    for table in tables:
        rows = table.find_all('tr')
        for row in rows:
            cells = row.find_all(['td', 'th'])
            if len(cells) >= 2:
                label = cells[0].get_text(strip=True).lower()
                value = cells[1].get_text(strip=True)
                
                if 'filing' in label or 'registration' in label:
                    details['filing_date'] = value
                elif 'hearing' in label or 'next date' in label:
                    details['hearing_dates'] = value
                elif 'decision' in label or 'disposal' in label:
                    details['decision_date'] = value
                elif 'status' in label:
                    details['case_status'] = value
                elif 'judge' in label or 'court' in label:
                    details['judge'] = value
                elif 'petitioner' in label or 'party' in label:
                    details['parties'] = value
    
    # Look for PDF links
    pdf_links = soup.find_all('a', href=True)
    for link in pdf_links:
        if '.pdf' in link['href'].lower():
            details['pdf_link'] = link['href']
            break
    
    # If no specific data found, try to extract any meaningful text
    if details['parties'] == 'N/A':
        # Look for case title or party names in headings or strong text
        headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'strong', 'b'])
        for heading in headings:
            text = heading.get_text(strip=True)
            if 'vs' in text.lower() or 'v/s' in text.lower():
                details['parties'] = text
                break
    
    return details

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        case_type = request.form['case_type']
        case_number = request.form['case_number']
        filing_year = request.form['filing_year']
        
        print(f"Searching for: {case_type} {case_number}/{filing_year}")
        
        # South 24 Parganas District Court case search
        try:
            # Use case number search endpoint
            search_url = 'https://south24parganas.dcourts.gov.in/case-status-search-by-case-number/'
            
            # First, get the search form to extract CAPTCHA and hidden fields
            session = requests.Session()
            response = session.get(search_url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find the form and extract required fields
            form = soup.find('form', id='ecourt-services-case-status-case-number')
            if not form:
                return render_template('results.html', error='Could not find the search form on the court website.')
            
            # Extract hidden fields and CAPTCHA info
            form_data = {
                'service_type': 'courtComplex',  # Default selection
                'est_code': '',  # Will need to be populated
                'case_type': '',  # Optional field
                'reg_no': case_number,
                'reg_year': filing_year,
                'es_ajax_request': '1'
            }
            
            # Add hidden fields
            hidden_inputs = form.find_all('input', type='hidden')
            for hidden in hidden_inputs:
                name = hidden.get('name')
                value = hidden.get('value', '')
                if name:
                    form_data[name] = value
            
            # Since we can't solve CAPTCHA automatically, let's try a different approach
            # We'll simulate the search but explain the limitation to the user
            
            # For demo purposes, let's create a mock response with the actual form structure
            # In a real scenario, this would require manual CAPTCHA solving
            
            # Save the form HTML for debugging
            with open('last_case.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            # Store the attempt in database
            with get_db() as conn:
                conn.execute('INSERT INTO queries (case_type, case_number, filing_year, raw_response) VALUES (?, ?, ?, ?)',
                             (case_type, case_number, filing_year, response.text))
            
            # Since this is a CAPTCHA-protected form, we'll show a helpful message
            return render_template('results.html', 
                                 error='This court website requires CAPTCHA verification. '
                                       'The form has been saved for manual processing. '
                                       'In a production environment, this would require manual CAPTCHA solving '
                                       'or integration with a CAPTCHA-solving service.',
                                 debug_info=f'Form found with {len(hidden_inputs)} hidden fields. '
                                           f'CAPTCHA protection detected. '
                                           f'Search attempted for Case: {case_number}, Year: {filing_year}')
            
        except requests.exceptions.RequestException as e:
            return render_template('results.html', error=f'Network error: {str(e)}')
        except Exception as e:
            return render_template('results.html', error=f'Error fetching data: {str(e)}')
    
    return render_template('index.html')

@app.route('/history')
def history():
    with get_db() as conn:
        queries = conn.execute('SELECT * FROM queries ORDER BY created_at DESC LIMIT 10').fetchall()
    return render_template('history.html', queries=queries)

if __name__ == '__main__':
    app.run(debug=True)
