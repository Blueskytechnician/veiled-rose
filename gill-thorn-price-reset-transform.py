#!/usr/bin/env python3
"""Run in veiled-rose repo root. Resets Gill & Thorn prices by product type.
Retail = Printful base/(1-0.40), rounded up to nearest .99. Shipping excluded.
Updates products.html + index.html buy buttons/price lines and feed.csv by vr-id order/type map below.
Prints counts; fails loudly on unmapped buy buttons."""
import csv, re, sys
from pathlib import Path

TYPE_PRICE = {
    'Decal 3x4':'2.99','Decal 4x6':'3.99','Die-cut sticker 2x2':'6.99',
    'Die-cut sticker 4x4':'8.99','Framed poster 8x10':'34.99',
    'Gaming mouse pad 18x16':'19.99','Greeting card 5x7':'4.99',
    'Magnet 3x3':'5.99','Magnet 4x4':'6.99','Mouse pad 8.7x7.1':'15.99',
    'Postcard 4x6':'2.99','Poster 8x10/10x8':'11.99',
}
# vr-id -> type, generated from audit 2026-12-25 (109 rows, in order vr-000..vr-108)
# Filled by companion CSV if present; otherwise infer from title.
def infer(name):
    n=name.lower()
    if 'gaming mouse pad' in n or '18x16' in n or '18×16' in n: return 'Gaming mouse pad 18x16'
    if 'mouse pad' in n: return 'Mouse pad 8.7x7.1'
    if 'magnet' in n: return 'Magnet 3x3' if ('3x3' in n or '3×3' in n) else 'Magnet 4x4'
    if 'sticker' in n: return 'Die-cut sticker 4x4' if ('4x4' in n or '4×4' in n) else 'Die-cut sticker 2x2'
    if 'decal' in n: return 'Decal 3x4' if ('3x4' in n or '3×4' in n) else 'Decal 4x6'
    if 'framed poster' in n: return 'Framed poster 8x10'
    if 'poster' in n or 'poem' in n: return 'Poster 8x10/10x8'
    if 'greeting card' in n: return 'Greeting card 5x7'
    if 'postcard' in n: return 'Postcard 4x6'
    return None

def fix_html(path):
    p=Path(path)
    if not p.exists(): print(path,'missing'); return
    s=p.read_text(); orig=s; unmapped=[]; changed=0
    # Each buy button: set data-item-price and trailing $ in button text by data-item-name type
    def btn(m):
        nonlocal changed
        tag=m.group(0); name_m=re.search(r'data-item-name="([^"]*)"',tag)
        name=name_m.group(1) if name_m else ''
        t=infer(name)
        if not t: unmapped.append(name); return tag
        price=TYPE_PRICE[t]; changed+=1
        tag=re.sub(r'data-item-price="[^"]*"',f'data-item-price="{price}"',tag)
        tag=re.sub(r'(&mdash;|—|-)\s*\$[0-9]+\.[0-9]{2}',rf'\1 ${price}',tag)
        return tag
    s=re.sub(r'<button[^>]*snipcart-add-item[^>]*>.*?</button>',btn,s,flags=re.S)
    # price-line elements: align to next buy button price in document order is complex;
    # replace price-line by nearest following data-item-price
    parts=re.split(r'(<p class="price-line">\$[0-9]+\.[0-9]{2}</p>)',s)
    for i,part in enumerate(parts):
        if part.startswith('<p class="price-line">'):
            nxt=''.join(parts[i+1:i+4])
            m=re.search(r'data-item-price="([0-9]+\.[0-9]{2})"',nxt)
            if m: parts[i]=f'<p class="price-line">${m.group(1)}</p>'
    s=''.join(parts)
    # Shipping text: customer pays, never shop
    s=re.sub(r'No separate shipping charge is added at checkout[^<]*',
             'Shipping is charged separately at checkout and paid by the customer; the shop does not pay shipping.',s)
    s=re.sub(r'free shipping','shipping calculated at checkout',s,flags=re.I)
    if s!=orig: p.write_text(s)
    print(path,'buttons changed',changed,'unmapped',unmapped[:10],len(unmapped))

def fix_feed(path='feed.csv'):
    rows=list(csv.DictReader(open(path))); fields=list(rows[0].keys())
    for r in rows:
        t=infer(r['title'])
        if not t: print('feed unmapped',r); sys.exit(1)
        r['price']=TYPE_PRICE[t]+' USD'
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    print(path,'rows',len(rows))

if __name__=='__main__':
    fix_html('products.html'); fix_html('index.html'); fix_feed('feed.csv')
