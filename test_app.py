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
        assert reply['area'], (county, choice)  # every choice outlines its township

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
# Border towns land in their own county; multi-township ZIPs list the rest
assert client.get('/geocode', query_string={'zip': '46763'}).get_json()['county'] == 'Noble'  # Laotto
assert client.get('/geocode', query_string={'zip': '47613'}).get_json()['county'] == 'Warrick'  # Elberfeld
reply = client.get('/geocode', query_string={'zip': '46383'}).get_json()
assert reply['area'] and ['Porter', 'Washington township'] in reply['other_townships'], reply
for county, township in reply['other_townships']:
    assert client.get('/trustee-lookup', query_string={'county': county, 'township': township}).get_json()['area']

# Every trustee pin is inside its own county, and no township is listed twice
for t in app.trustee_data_cache:
    if t['Latitude'] != '':
        assert app.get_township(t['Latitude'], t['Longitude'])[0] == t['County'], t['Name']
names = [(t['County'], t['Name']) for t in app.trustee_data_cache]
assert len(names) == len(set(names)), [n for n in names if names.count(n) > 1]
print('ok')
