import json, re, time, urllib.request, datetime
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
print('now', datetime.datetime.now(datetime.timezone.utc))
def g(name, url, h=None, enc='utf-8', n=700, show=True):
    hd={'User-Agent':UA,'Accept':'*/*'}; hd.update(h or {})
    t=time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers=hd),timeout=20) as r:
            b=r.read(); s=b.decode(enc,'replace')
            print(f'\n### {name} {r.status} {r.geturl()} len={len(b)} {time.time()-t:.1f}s ct={r.headers.get("content-type")}')
            if show: print(s[:n])
            return s
    except Exception as e:
        print(f'\n### {name} FAIL {time.time()-t:.1f}s {e!r}')
for s in ('%5EKS11','005930.KS','000660.KS'):
    x=g('yahoo '+s, f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=10d&interval=1d',show=False)
    if x:
        r=json.loads(x)['chart']['result'][0]; m=r['meta']; q=r['indicators']['quote'][0]
        off=m['gmtoffset']
        for i,t in enumerate(r['timestamp']): print(datetime.datetime.fromtimestamp(t+off,datetime.timezone.utc), q['close'][i], q['volume'][i])
        print({k:m.get(k) for k in ('regularMarketPrice','regularMarketTime','chartPreviousClose','previousClose')}, datetime.datetime.fromtimestamp(m['regularMarketTime']+off,datetime.timezone.utc))
    x=g('yahoo1d '+s, f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=1d&interval=1d',show=False)
    if x:
        m=json.loads(x)['chart']['result'][0]['meta']; print({k:m.get(k) for k in ('regularMarketPrice','chartPreviousClose','previousClose')})
dh={'Referer':'https://finance.daum.net/quotes/A005930','Accept':'application/json'}
g('daum investor','https://finance.daum.net/api/investor/days?symbolCode=A005930&page=1&perPage=100&pagination=true',dh)
g('daum kospi','https://finance.daum.net/api/market_index/days?market=KOSPI&page=1&perPage=100&pagination=true',{'Referer':'https://finance.daum.net/domestic/kospi','Accept':'application/json'})
x=g('naver frgn','https://finance.naver.com/item/frgn.naver?code=005930&page=1',{'Referer':'https://finance.naver.com/'},'euc-kr',300)
if x:
    print('tr', len(re.findall('<tr',x)), 'onMouseOver', len(re.findall('onMouseOver',x)), 'onmouseover', len(re.findall('onmouseover',x)), 'dates', re.findall(r'\d{4}\.\d{2}\.\d{2}',x)[:5])
    print('title', re.findall(r'<title>(.*?)</title>',x,re.S)[:1])
    i=x.find('2026.12.2'); print(x[max(0,i-600):i+1500] if i>0 else x[300:2500])
nh={'Referer':'https://m.stock.naver.com/'}
g('naver m trend','https://m.stock.naver.com/api/stock/005930/trend?pageSize=60',nh)
g('naver m index price','https://m.stock.naver.com/api/index/KOSPI/price?pageSize=60&page=1',nh)
g('naver siseJson KOSPI','https://api.finance.naver.com/siseJson.naver?symbol=KOSPI&requestType=1&startTime=20261201&endTime=20261231&timeframe=day',{'Referer':'https://finance.naver.com/'})
g('naver siseJson 005930','https://api.finance.naver.com/siseJson.naver?symbol=005930&requestType=1&startTime=20261201&endTime=20261231&timeframe=day',{'Referer':'https://finance.naver.com/'})
g('naver fchart KOSPI','https://fchart.stock.naver.com/sise.nhn?symbol=KOSPI&timeframe=day&count=10&requestType=0',{'Referer':'https://finance.naver.com/'},'euc-kr')
