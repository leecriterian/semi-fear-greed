import json, re, time, urllib.request, datetime
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
def g(url,h):
    hd={'User-Agent':UA,'Accept':'application/json'}; hd.update(h)
    with urllib.request.urlopen(urllib.request.Request(url,headers=hd),timeout=20) as r: return json.loads(r.read())
num=lambda s: float(str(s).replace(',','').replace('+',''))
nh={'Referer':'https://m.stock.naver.com/'}
print('now', datetime.datetime.now(datetime.timezone.utc))
for ps in (60,100,200):
    try:
        x=g(f'https://m.stock.naver.com/api/stock/005930/trend?pageSize={ps}',nh); print('pageSize',ps,len(x),x[0]['bizdate'],x[-1]['bizdate'])
    except Exception as e: print('pageSize',ps,e)
# bizdate paging
NV={}; b=None; t=time.time()
for p in range(25):
    try: x=g('https://m.stock.naver.com/api/stock/005930/trend?pageSize=60'+(f'&bizdate={b}' if b else ''),nh)
    except Exception as e: print('page',p,b,e); break
    if not x: print('empty',p,b); break
    print('page',p,'req',b,len(x),x[0]['bizdate'],x[-1]['bizdate'])
    new=[r for r in x if r['bizdate'] not in NV]
    for r in x: NV[r['bizdate']]=(num(r['foreignerPureBuyQuant']),num(r['closePrice']),num(r['accumulatedTradingVolume']),num(r['compareToPreviousClosePrice']))
    if not new: break
    b=x[-1]['bizdate']
print('naver rows',len(NV),f'{time.time()-t:.1f}s')
DM={}
for p in range(1,13):
    j=g(f'https://finance.daum.net/api/investor/days?symbolCode=A005930&page={p}&perPage=100&pagination=true',{'Referer':'https://finance.daum.net/quotes/A005930'})['data']
    for r in j: DM[r['date'][:10].replace('-','')]=(r['foreignStraightPurchaseVolume'],r['tradePrice'],r['accTradeVolume'],r['changePrice']*(1 if r['change'] in('RISE','UPPER_LIMIT') else -1 if r['change'] in('FALL','LOWER_LIMIT') else 0))
    if len(j)<100: break
print('daum rows',len(DM))
j=json.loads(urllib.request.urlopen(urllib.request.Request('https://query1.finance.yahoo.com/v8/finance/chart/005930.KS?range=5y&interval=1d',headers={'User-Agent':UA}),timeout=30).read())['chart']['result'][0]
off=j['meta']['gmtoffset']; q=j['indicators']['quote'][0]
YH={datetime.datetime.fromtimestamp(t+off,datetime.timezone.utc).strftime('%Y%m%d'):c for t,c in zip(j['timestamp'],q['close']) if c}
ds=sorted(DM)
same=diff=0; ex=[]; eq2=ne2=0
for a,b in zip(ds,ds[1:]):
    if a not in YH: continue
    off_close=DM[b][1]-DM[b][3]
    if abs(off_close-YH[a])<1: same+=1
    else: diff+=1; ex.append((a,YH[a],off_close,DM[a][1]))
    if abs(DM[a][1]-YH[a])<1: eq2+=1
    else: ne2+=1
print('야후 종가 = 다음날 기준가:',same,'불일치',diff,ex[-5:]); print('야후 종가 = 다음 tradePrice:',eq2,'불일치',ne2)
fst=[a for a in ds if a in YH and abs(DM[a][1]-YH[a])>=1]; print('tradePrice 불일치 처음/끝',fst[:3],fst[-3:])
c=sorted(set(DM)&set(NV)); print('daum/naver 공통',len(c),'외국인 수량 같음',sum(DM[d][0]==NV[d][0] for d in c)); print([(d,DM[d][0],NV[d][0]) for d in c[-5:]])
for p in (1,2,10):
    j=g(f'https://finance.daum.net/api/market_index/days?market=KOSPI&page={p}&perPage=100&pagination=true',{'Referer':'https://finance.daum.net/domestic/kospi'})['data']; print('daum kospi p',p,len(j),j[0]['date'],j[-1]['date'])
x=g('https://m.stock.naver.com/api/index/KOSPI/price?pageSize=60&page=2',nh); print('naver kospi p2',len(x),x[0]['localTradedAt'],x[-1]['localTradedAt'])
