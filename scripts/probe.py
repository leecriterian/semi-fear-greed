"""고친 코드 시험: 실제 자료를 한 번 받아 두고, 실패했던 상황을 재현해 결과를 비교한다."""
import base64, datetime, gzip, importlib.util, json, os, shutil, sys, tempfile, time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p,n):
    sp=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
new=load(os.path.join(R,'scripts/build.py'),'bnew'); old=load(os.path.join(R,'t/build_old.py'),'bold')
raw=new.get; cache={}
def cached(url,headers=None,tries=4):
    if url not in cache:
        try: cache[url]=raw(url,headers,2)
        except Exception as e: cache[url]=e
    if isinstance(cache[url],Exception): raise RuntimeError(str(cache[url]))
    return cache[url]
KR=('005930.KS','000660.KS','%5EKS11')
def scen(null_syms=(),drop_days=(),block=()):
    def g(url,headers=None,tries=4):
        if any(b in url for b in block): raise RuntimeError('차단 재현')
        b=cached(url,headers,tries)
        s=next((k for k in null_syms if '/chart/'+k+'?' in url),None)
        if s:
            j=json.loads(b); r=j['chart']['result'][0]; q=r['indicators']['quote'][0]; off=r['meta']['gmtoffset']
            for i,t in enumerate(r['timestamp']):
                if datetime.datetime.fromtimestamp(t+off,datetime.timezone.utc).date().isoformat() in drop_days: q['close'][i]=None
            b=json.dumps(j).encode()
        return b
    return g
def run(mod,g,seed):
    tmp=tempfile.mkdtemp(); shutil.copy(seed,os.path.join(tmp,'data.json'))
    mod.OUT=tmp; mod.ROOT=R; mod.get=g; mod.time=type('T',(),{'sleep':staticmethod(lambda s:None),'time':time.time})
    logs=[]; mod.log=lambda *a: logs.append(' '.join(map(str,a)))
    try: mod.main()
    except SystemExit as e: logs.append(f'중단: {e}')
    for l in logs:
        if any(k in l for k in ('채움','채우지','실패','유지','중단','완료','제외','다르','달라','부족')): print('   ',l[:300])
    return json.load(open(os.path.join(tmp,'data.json'),encoding='utf-8'))
seed=os.path.join(R,'site/data.json')
idx=lambda r:sum(r[4:])/len(r[4:])
def brief(d): r=d['kr'][-1]; print('  →',d['asof'],'한국 행',len(d['kr']),r,'지수',round(idx(r),2),'최신값',d['latest']['kr'],d['flow_source'],d['failed'])
def cmp(a,b,n):
    A={r[0]:r for r in a['kr']}; B={r[0]:r for r in b['kr']}; c=sorted(set(A)&set(B))
    dd=[abs(idx(A[d])-idx(B[d])) for d in c]; print(f'  비교({n}): 공통 {len(c)}일, 한쪽만 {len(set(A)^set(B))}일, 지수 차이 최대 {max(dd):.2f} 평균 {sum(dd)/len(dd):.3f}, 다른 날 {sum(x>0 for x in dd)}')
print('now',datetime.datetime.now(datetime.timezone.utc))
print('[1] 고친 코드, 지금 상태'); a=run(new,scen(),seed); brief(a)
last=a['asof']['kr']
print('[2] 옛 코드, 지금 상태'); o=run(old,scen(),seed); brief(o)
print('[3] 자정 이후 재현: 세 종목 모두',last,'일봉 없음 / 옛 코드'); brief(run(old,scen(KR,(last,)),seed))
print('[4] 같은 상황 / 고친 코드'); b=run(new,scen(KR,(last,)),seed); brief(b); cmp(a,b,'정상 대비')
print('[5] Daum 전체 차단 / 옛 코드'); brief(run(old,scen(block=('daum.net',)),seed))
print('[6] Daum 전체 차단 / 고친 코드'); c=run(new,scen(block=('daum.net',)),seed); brief(c); cmp(a,c,'네이버 대 Daum')
print('[7] Daum·네이버 모두 차단 / 고친 코드'); brief(run(new,scen(block=('daum.net','naver.com')),seed))
print('[8] 중간 날짜(12-17) 코스피만 비어 있음 / 옛 코드·고친 코드')
x=run(old,scen(('%5EKS11',),('2026-12-17',)),seed); print('   옛: 12-17 있음?', any(r[0]=='2026-12-17' for r in x['kr']), len(x['kr']))
x=run(new,scen(('%5EKS11',),('2026-12-17',)),seed); print('   새: 12-17 있음?', any(r[0]=='2026-12-17' for r in x['kr']), len(x['kr'])); cmp(a,x,'정상 대비')
S=json.load(open(seed,encoding='utf-8')); cmp(a,S,'지금 공개본 대비')
U={r[0]:r for r in S['us']}; print('  미국 공통일 불일치', sum(U[r[0]][3:]!=r[3:] for r in a['us'] if r[0] in U), a['asof']['us'])
print('B64',base64.b64encode(gzip.compress(json.dumps(a,ensure_ascii=False).encode())).decode())
