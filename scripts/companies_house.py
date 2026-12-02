"""Optional: look a business up on Companies House (status, incorporation date, registered office).
Needs a free API key in the COMPANIES_HOUSE_API_KEY environment variable. Without one it exits
politely, and the rest of the workflow does not depend on it.

Many sole traders and partnerships are not registered, so "no match" proves nothing.

Usage:
  python scripts/companies_house.py "Business Name"
"""
import base64, json, os, sys, urllib.parse, urllib.request

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    key = os.environ.get('COMPANIES_HOUSE_API_KEY')
    if not key: sys.exit('COMPANIES_HOUSE_API_KEY is not set: skipping (this check is optional).')
    url = 'https://api.company-information.service.gov.uk/search/companies?items_per_page=5&q=' + urllib.parse.quote(sys.argv[1])
    req = urllib.request.Request(url, headers={'Authorization': 'Basic ' + base64.b64encode((key + ':').encode()).decode()})
    for c in json.load(urllib.request.urlopen(req, timeout=20)).get('items', []):
        print(json.dumps({'name': c.get('title'), 'number': c.get('company_number'), 'status': c.get('company_status'),
                          'incorporated': c.get('date_of_creation'), 'address': c.get('address_snippet'),
                          'source_url': 'https://find-and-update.company-information.service.gov.uk/company/' + str(c.get('company_number'))}))
