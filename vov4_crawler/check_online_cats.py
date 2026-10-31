import requests, re

r = requests.get('https://vov4.vov.vn/mong', timeout=15)
slugs = set(re.findall(r'href="/mong/([^"/?#]+)"', r.text))
print('Categories found:', sorted(slugs))

