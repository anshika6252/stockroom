import json,csv,random,sys
from urllib.request import urlopen

def catalog(data):
    rng=random.Random(42)
    for item in data['products']:
        v=item['variants'][0]
        yield ['AB'+str(item['id']),item['title'],float(v['price']),rng.randrange(85),rng.randrange(1,120),item['images'][0]['src'] if item['images'] else '']

if __name__=='__main__':
    source=sys.argv[1]
    data=json.load(urlopen(source.rstrip('/')+'/products.json?limit=100',timeout=20) if source.startswith('https://') else open(source))
    with open('sample-data/catalog.csv','w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow('sku name price stock sold image'.split())
        w.writerows(catalog(data))
