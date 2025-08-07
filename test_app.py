"""
Unit Tests for Court Data Fetcher Application
"""
import unittest
import tempfile
import os
from app import app, init_db, get_db

class CourtDataFetcherTestCase(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.db_fd, app.config['DATABASE'] = tempfile.mkstemp()
        app.config['TESTING'] = True
        self.app = app.test_client()
        
        with app.app_context():
            init_db()
    
    def tearDown(self):
        """Clean up after each test method."""
        os.close(self.db_fd)
        os.unlink(app.config['DATABASE'])
    
    def test_homepage_loads(self):
        """Test that the homepage loads successfully."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Court Data Fetcher', response.data)
        self.assertIn(b'South 24 Parganas District Court', response.data)
    
    def test_search_form_submission(self):
        """Test form submission with valid data."""
        response = self.app.post('/', data={
            'case_type': 'CIVIL',
            'case_number': '123',
            'filing_year': '2024'
        })
        self.assertEqual(response.status_code, 200)
        # Should show CAPTCHA protection message
        self.assertIn(b'CAPTCHA Protection Detected', response.data)
    
    def test_search_form_validation(self):
        """Test form validation with missing data."""
        response = self.app.post('/', data={
            'case_type': '',
            'case_number': '',
            'filing_year': ''
        })
        # Should still return 200 but with validation errors
        self.assertEqual(response.status_code, 200)
    
    def test_history_page(self):
        """Test that the history page loads."""
        response = self.app.get('/history')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Search History', response.data)
    
    def test_database_storage(self):
        """Test that searches are stored in database."""
        # Submit a search
        self.app.post('/', data={
            'case_type': 'CIVIL',
            'case_number': '456',
            'filing_year': '2023'
        })
        
        # Check if it's stored in database
        with app.app_context():
            with get_db() as conn:
                queries = conn.execute('SELECT * FROM queries').fetchall()
                self.assertGreater(len(queries), 0)
                # Check if our test data is there
                found = any('456' in str(query) for query in queries)
                self.assertTrue(found)
    
    def test_extract_case_details_empty(self):
        """Test case details extraction with empty HTML."""
        from bs4 import BeautifulSoup
        from app import extract_case_details
        
        empty_soup = BeautifulSoup('<html></html>', 'html.parser')
        details = extract_case_details(empty_soup)
        
        # Should return default N/A values
        self.assertEqual(details['parties'], 'N/A')
        self.assertEqual(details['filing_date'], 'N/A')
        self.assertEqual(details['case_status'], 'N/A')
    
    def test_extract_case_details_with_data(self):
        """Test case details extraction with sample HTML."""
        from bs4 import BeautifulSoup
        from app import extract_case_details
        
        sample_html = '''
        <html>
            <body>
                <table>
                    <tr><td>Filing Date</td><td>01/01/2024</td></tr>
                    <tr><td>Case Status</td><td>Pending</td></tr>
                </table>
                <h3>John Doe vs Jane Smith</h3>
                <a href="sample.pdf">Download PDF</a>
            </body>
        </html>
        '''
        
        soup = BeautifulSoup(sample_html, 'html.parser')
        details = extract_case_details(soup)
        
        # Should extract the data
        self.assertEqual(details['filing_date'], '01/01/2024')
        self.assertEqual(details['case_status'], 'Pending')
        self.assertIn('John Doe vs Jane Smith', details['parties'])
        self.assertEqual(details['pdf_link'], 'sample.pdf')

if __name__ == '__main__':
    unittest.main()
