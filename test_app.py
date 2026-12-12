"""Run: python test_app.py"""
import app
import config

client = app.app.test_client()

# Every township in the dropdown finds its own trustee
for county in sorted({t['County'] for t in app.trustee_data_cache}):
    for choice in client.get('/townships', query_string={'county': county}).get_json()['townships']:
        reply = client.get('/trustee-lookup', query_string={'county': county, 'township': choice}).get_json()
        found = app.normalize(reply.get('trustee', {}).get('Name', ''))
        wanted = {app.normalize(choice), app.normalize(choice + ' Township Trustee')}
        assert found in wanted, (county, choice, reply)

# Every township on the map has a trustee (skipping Lake Michigan and Camp Atterbury)
for county, township in app.township_names:
    if township.lower().endswith(' township'):
        assert app.find_trustee_by_location(county, township), (county, township)

assert app.find_trustee_by_location('Johnson', 'Franklin township')['Name'] == 'Franklin Township Trustee'
assert client.get('/trustee-lookup', query_string={'county': 'Allen', 'township': '!'}).status_code == 404
assert client.get('/reverse-geocode', query_string={'lat': 39.77, 'lon': -86.15}).get_json()['trustee']
assert not config.TOWNSHIP_GEO_FILE.startswith('static/')
# Saved ZIPs answer without OpenStreetMap; out-of-state ZIPs are rejected right away
assert client.get('/geocode', query_string={'zip': '46204'}).get_json()['county'] == 'Marion'
assert client.get('/geocode', query_string={'zip': '10001'}).status_code == 404
assert client.get('/geocode', query_string={'zip': '46204-1234'}).get_json()['county'] == 'Marion'
assert client.get('/geocode', query_string={'zip': '47932'}).get_json()['county'] == 'Fountain'  # Covington, a border-town ZIP
missing = [z for z, p in app.zip_points.items() if not app.get_township(*p)[0]]
assert not missing, missing
print('ok')
