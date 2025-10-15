import urllib.request, json

try:
    with urllib.request.urlopen('http://127.0.0.1:3000/openapi.json', timeout=5) as r:
        data = json.load(r)
        print('\nRegistered paths:')
        for p in sorted(data.get('paths', {}).keys()):
            print(p)
except Exception as e:
    print('ERROR fetching openapi:', e)
