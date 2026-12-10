"""Save every township trustee in Indiana's DLGF Officials Database as JSON.

Run from anywhere: python utilities/dlgf_trustee_snapshot.py   (takes ~20 minutes)
It overwrites utilities/data/dlgf_township_trustees.json, which is not committed.
"""
import html
import json
import re
import time
from pathlib import Path

import requests

URL = 'https://officials.dlgf.in.gov/dlgf-officials-1.3.1/dlgf_officials'
OUT = Path(__file__).parent / 'data' / 'dlgf_township_trustees.json'
DELAY = 1  # seconds between requests, to go easy on the state's server
session = requests.Session()


def post(**form):
    for attempt in range(4):
        time.sleep(DELAY * 5 ** attempt)
        try:
            response = session.post(URL, data=form, timeout=60)
            response.raise_for_status()
            return response.text
        except requests.RequestException:
            if attempt == 3:
                raise


def clean(text):
    text = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', text)).split())
    return '' if text.lower() in ('n/a', 'na') else text


def search(county):
    page = post(_from='PROMPT', JOBTITLE='Township Trustee', COUNTY=county, _action='Search')
    expected = int(re.search(r'returned (\d+) match', page).group(1))
    rows = re.findall(
        r'<td>\s*<b>([^<]*)</b>\s*</td>\s*<td>([^<]*)<input[^>]*name="?encodedName"?\s+value="([^"]*)"[^>]*>\s*</td>\s*<td>([^<]*)</td>',
        page, re.I)
    assert len(rows) == expected, f'page says {expected} trustees but {len(rows)} were parsed'
    return rows


def details(encoded_name):
    page = post(_from='LIST', RECSERIES='Township Trustee', _action='Get the Record', encodedName=encoded_name)
    fields, label = {}, ''
    for key, value in re.findall(r'<td[^>]*>([^<]*)</td>\s*<td[^>]*>\s*<b>(.*?)</b>', page, re.I | re.S):
        label = clean(key).rstrip(':') or label  # an unlabelled row continues the one above
        fields[label] = ' '.join(filter(None, [fields.get(label, ''), clean(value)]))
    return fields


def main():
    rows = search('All')
    assert len(rows) > 900, f'only {len(rows)} trustees found; expected about 1,008'
    records, unconfirmed = [], []
    for i, (township, name, encoded_name, county) in enumerate(rows, 1):
        township, name, county = clean(township), clean(name), clean(county)
        record = {'County': county, 'Township': township, 'Trustee': name,
                  'Address': '', 'CityStateZip': '', 'Phone': ''}
        if name != 'TBA':
            found = details(encoded_name)
            # The site looks people up by name only, so two trustees can share a name
            if (found.get('County'), found.get('Township')) == (county, township):
                record.update(Address=found.get('Address', ''), Phone=found.get('Phone', ''),
                              CityStateZip=found.get('City, State, Zip', ''))
            else:
                unconfirmed.append((county, township, name, found))
        records.append(record)
        if i % 100 == 0:
            print(f'{i}/{len(rows)}', flush=True)

    print('No contact details saved (record was for someone else):', unconfirmed)
    assert len(unconfirmed) < 20, 'too many mismatches; the site may have changed, so nothing was saved'
    records.sort(key=lambda r: (r['County'], r['Township']))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(records, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Saved {len(records)} trustees to {OUT}')


if __name__ == '__main__':
    main()
