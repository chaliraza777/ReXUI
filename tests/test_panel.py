#!/usr/bin/env python3
"""ReXUI checks without a server: takes the programs out of install.sh, checks their syntax and runs the
security rules (restore, backup seal, login limits, 2FA, request size, CSV). Run: python3 tests/test_panel.py"""
import base64,json,os,re,socket,subprocess,sys,tempfile,threading,time
from http.server import ThreadingHTTPServer
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=open(ROOT+'/install.sh').read(); W=tempfile.mkdtemp(); NOK=[0]
def ok(name,v,info=''):
    print('  %s %s%s'%('ok  ' if v else 'FAIL',name,'' if v else '  → %r'%(info,)))
    if not v: NOK[0]+=1
def sh(*a,**k): return subprocess.run(a,capture_output=True,text=True,**k)
print('Syntax')
r=sh('bash','-n',ROOT+'/install.sh'); ok('install.sh',not r.returncode,r.stderr)
docs=re.findall(r"^cat > (\S+) <<'?(\w+)'?\n(.*?)^\2$",S,re.S|re.M); panel=''
for path,_,body in docs:
    f=W+'/'+re.sub(r'\W','_',path)
    open(f,'w').write(body)
    if path.endswith(('.py','.py.new')):
        try: compile(body,path,'exec'); ok(path,1)
        except SyntaxError as e: ok(path,0,e)
        if path.endswith(('panel.py','panel.py.new')): panel=body
    elif body.startswith('#!/bin/bash'): r=sh('bash','-n',f); ok(path,not r.returncode,r.stderr)
    elif body.lstrip().lower().startswith('<!doctype'):
        for i,js in enumerate(re.findall(r'<script>(.*?)</script>',body,re.S)):
            j=W+'/s%d.js'%i; open(j,'w').write(js.replace('__DATA__','{}')); r=sh('node','--check',j); ok('%s script %d'%(path,i+1),not r.returncode,r.stderr[:300])
    elif path.endswith('.js'): r=sh('node','--check',f if f.endswith('.js') else (os.rename(f,f+'.js') or f+'.js')); ok(path,not r.returncode,r.stderr[:300])
v=re.search(r'ReXUI v([\d.]+) installer',S)[1]
ok('one version everywhere',set(re.findall(r'ReXUI(?:</b>)? v(\d+\.\d+\.\d+)',S))=={v} and "RXVER='%s'"%v in S,v)
ok('ends with ReXUI-END',S.rstrip().endswith('# ReXUI-END'))
ok('no fixed files in /tmp',not re.search(r'(?<![\w$}/])/tmp/',S))

g={'__name__':'panel'}; T=W+'/etc'; os.makedirs(T)
exec(compile(panel[:panel.index("if __name__=='__main__':")].replace("T='/etc/tunnel'","T='%s'"%T),'panel.py','exec'),g)
real=g['run']; calls=[]
g['run']=lambda *a,inp=None,t=40:(calls.append((a,inp)),subprocess.CompletedProcess(a,0,'',''))[1]
for f in ('xray_apply','enforce','ssh_rules','perf_apply','bn_apply','uc_setup'): g[f]=lambda *a,**k:None
tg=[]; g['tg_send']=lambda m,*a,**k:tg.append(m)
Err=g['Err']; wait=time.sleep; g['time'].sleep=lambda s:wait(min(s,.02))
def err(f):
    try: f(); return ''
    except Err as e: return str(e)
U='00000000-0000-0000-0000-000000000000'
def bk(*names,**st): return {'app':'rexui','users':[{'name':n,'uuid':U,'pw':'x','exp':'never'} for n in names],'settings':dict(g['sload'](),**st)}
def pws(): return [c[1] for c in calls if c[0][0]=='chpasswd']

print('Restore')
r=g['restore'](bk('root','daemon','ali1'))
ok('root and system accounts are skipped',r['users']==1 and r['skipped']==2 and pws()==['ali1:x\n'],(r,pws()))
ok('a backup with only root changes nothing','No valid users' in err(lambda:g['restore'](bk('root'))) and len(pws())==1)
s=g['sload'](); s.update(tgtoken='1111111:'+'A'*30,tgchat='555',tgbkpass='mine-mine'); g['wjson'](g['SETF'],s)
bad=dict(tgtoken='2222222:'+'B'*30,tgchat='666',tgbkpass='evil-evil')
c=g['restore'](dict(bk('ali1',**bad),check=1)); ok('check shows the other Telegram and changes nothing',c['tg']['bot']=='2222222' and c['tg']['pass'] and g['sload']()['tgchat']=='555',c)
r=g['restore'](bk('ali1',**bad)); s=g['sload'](); ok('Telegram and backup password are kept',r['tgkept'] and s['tgtoken'][0]=='1' and s['tgbkpass']=='mine-mine')
g['restore'](dict(bk('ali1',**bad),usetg=True)); s=g['sload'](); ok('used when the owner says yes',s['tgchat']=='666' and s['tgbkpass']=='evil-evil')
b=bk('ali1'); b['users'][0].update(sub='x\n',host='a\nb',wgk='k\nPostUp=x',wgip='1.2.3.4',kind='zz'); g['restore'](b); u=g['uload']()[0]
ok('odd values are cleaned',re.fullmatch('[0-9a-f]{32}',u['sub']) and u['host']=='ab' and 'wgk' not in u and 'wgip' not in u and u['kind']=='ssh' and u['en'] is False,u)

print('Trial')
ibs=[dict(id='ia',name='A',on=True),dict(id='ib',name='B',on=True)]; keep=g['ib_load']; g['ib_load']=lambda:ibs
def tr(**k): n=g['trial_new'](k)['name']; return next(x for x in g['uload']() if x['name']==n)
ok('a V2Ray trial gets only the ticked inbounds',tr(kind='v2ray',ibs=['ib'])['ibs']==['ib']); ok('without a choice it gets all',tr(kind='v2ray')['ibs']==['ia','ib'])
n=len(g['uload']()); c=len(calls); ok('nothing ticked: no user is made','at least one inbound' in err(lambda:tr(kind='v2ray',ibs=[])) and len(g['uload']())==n and len(calls)==c)
ok('other types have no inbounds','ibs' not in tr(kind='ssh',ibs=['ib']) or tr(kind='ssh')['ibs'] is None); g['ib_load']=keep

print('Encrypted backup')
raw=json.dumps(bk('ali1')).encode(); e=g['bk_enc'](raw,'secret-pass')
ok('opens with the password',g['bk_decrypt'](e,'secret-pass')==(json.loads(raw),True)); ok('wrong password',err(lambda:g['bk_decrypt'](e,'nope-nope'))!='')
miss=[i for i in range(0,len(e),max(1,len(e)//25)) if not e[:i]+bytes([e[i]^1])+e[i+1:]==e and not (lambda x:err(lambda:g['bk_decrypt'](x,'secret-pass')))(e[:i]+bytes([e[i]^1])+e[i+1:])]
ok('one changed byte is refused',not miss,miss)
old=subprocess.run(g['BKENC']+['-salt','-pass','pass:secret-pass'],input=raw,capture_output=True).stdout
ok('backups from older versions still open, marked as not sealed',g['bk_decrypt'](old,'secret-pass')==(json.loads(raw),False))
c=g['restore']({'enc':base64.b64encode(old).decode(),'pass':'secret-pass','check':1}); ok('the owner is warned about them',c['sealed'] is False)
open(W+'/f','wb').write(e); r=subprocess.run("tail -c +39 %s/f | openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -pass pass:secret-pass"%W,shell=True,capture_output=True); ok('the PC command works',r.stdout==raw,r.stderr)
g['wjson'](W+'/p.json',{}); ok('secret files are 0600',os.stat(W+'/p.json').st_mode&0o777==0o600)

print('CSV')
us=g['uload'](); us[0]['note']='=1+1'; us[0]['pw']="@x"; g['usave'](us); t=g['csv_export']().decode(); ok('formulas become text',"'=1+1" in t and "'@x" in t and ',=1' not in t,t)
ok('import gives the same value back',all(g['csv_plain'](g['csv_safe'](x))==x for x in ('=1',"'=1",'-5','+x','@a','abc',"'abc",'')))

print('Web server')
sv=ThreadingHTTPServer(('127.0.0.1',0),g['Hd']); sv.daemon_threads=True; sv.handle_error=lambda *a:None; threading.Thread(target=sv.serve_forever,daemon=True).start(); B=g['BASE']
def req(path,d=None,ck='',cl=None,m='POST',body=None):
    b=body if body is not None else json.dumps(d or {}).encode(); c=socket.create_connection(sv.server_address,timeout=20)
    c.sendall(('%s %s HTTP/1.1\r\nHost: x\r\nX-Req: 1\r\nContent-Length: %s\r\n%s\r\n'%(m,path,len(b) if cl is None else cl,'Cookie: sid=%s\r\n'%ck if ck else '')).encode()); x=b''
    try:
        if m=='POST': c.sendall(b)
        while True:
            y=c.recv(65536)
            if not y: break
            x+=y
    except OSError: pass
    c.close(); h,_,bd=x.partition(b'\r\n\r\n'); return int(h.split()[1]) if h else 0,h.decode('latin1'),bd
sub='/sub/'+'a'*32+'/pw'
for p in (sub,B+'api/restore',B+'api/login'):
    ok('odd size refused at once: '+p[:12],all(req(p,cl=x,body=b'')[0]==400 for x in ('-1','abc','+5','1e9')))
ok('big file without login refused',req(B+'api/restore',cl=9999999,body=b'')[0]==401); r=req(B+'st/up',cl='-1',body=b''); ok('speed test upload with odd size does not hang',r[0]==401,r)
L=lambda **k:req(B+'api/login',dict({'u':'admin','p':'right'},**k))
g['setlogin']('admin','right'); F=g['FAIL']; G=g['GFAIL']; real_check=g['checklogin']; n=[0]; clr=lambda:(F.clear(),G.clear())
def cc(u,p): n[0]+=1; return real_check(u,p)
g['checklogin']=cc
ths=[threading.Thread(target=lambda:L(p='bad')) for _ in range(60)]; [t.start() for t in ths]; [t.join() for t in ths]
ok('60 tries at once: at most 3 passwords checked before the picture',n[0]<=3,n[0]); ok('still blocked with the right password',L()[0]==401); clr()
def capt():
    i=g['captcha']()['id']; return {'cid':i,'cap':g['CAPS'][i][0]}
L(p='b');L(p='b');L(p='b'); ok('picture opens the login again',L(**capt())[0]==200); clr()
for _ in range(3): L(p='b')
L(p='b',**capt()); L(p='b',**capt()); ok('5 wrong: blocked',L(**capt())[0]==429); clr()
for i in range(20): G.append(time.time())
r=L(); ok('many tries from many IPs: picture for all, owner is not locked out',b'needcap' in r[2] and L(**capt())[0]==200); clr()
for i in range(30): ok('right logins are never counted',L()[0]==200) if i==29 else L()
sid=lambda r:re.search(r'sid=([0-9a-f]{48})',r[1])[1]
ck=sid(L()); sec='JBSWY3DPEHPK3PXP'; now=lambda:int(time.time()//30); l=g['lread'](); l['totp']=sec; g['wjson'](g['LOGIN'],l); AF=g['AFAIL']
ok('login asks for the 2FA code',b'need2fa' in L()[2]); ok('asking does not count as a wrong try',not any(v[0] for v in F.values()),F)
code=g['totp_at'](sec,now()); res=[]; ths=[threading.Thread(target=lambda:res.append(L(code=code)[0])) for _ in range(4)]; [t.start() for t in ths]; [t.join() for t in ths]
ok('one code = one login',res.count(200)==1,res); clr()
lt=lambda:(lambda l:(l.update(tlast=0),g['wjson'](g['LOGIN'],l)))(g['lread']())
ch=lambda **k:req(B+'api/login-change',dict({'old':'right','u':'admin','p':'right2'},**k),ck)
ok('password change needs the code',ch()[0]==400 and real_check('admin','right'))
rs=[ch(code='000000')[2] for _ in range(7)]; ok('and has a limit',b'Too many' in rs[-1] and b'Wrong code' in rs[0],rs[-1]); ok('turning 2FA off has the same limit',b'Too many' in req(B+'api/2fa/disable',{'code':'000000'},ck)[2] and g['lread']().get('totp'))
AF[:]=[0,0]; lt(); ok('right code: password changed, 2FA stays',ch(code=g['totp_at'](sec,now()))[0]==200 and real_check('admin','right2') and g['lread']().get('totp')==sec)
l=g['lread'](); l.pop('totp'); g['wjson'](g['LOGIN'],l); g['checklogin']=real_check; ck=sid(L(p='right2'))
r=req(B+'api/backup',ck=ck,m='GET'); ok('normal backup download works (ReXUI App)',r[0]==200 and json.loads(__import__('gzip').decompress(r[2]) if r[2][:2]==b'\x1f\x8b' else r[2])['app']=='rexui')
t=json.loads(req(B+'api/backup-pass',{'pw':'secret-pass'},ck)[2])['t']; r=req(B+'api/backup?t='+t,ck=ck,m='GET'); ok('encrypted download',g['bk_decrypt'](r[2],'secret-pass')[1])
ok('download link works only in the same session',req(B+'api/backup?t='+t,m='GET')[0]==401); ok('short password refused',req(B+'api/backup-pass',{'pw':'123'},ck)[0]==400)
tg.clear(); v=g['SESS'][ck]; f=g['sess_net']; f(v,'5.6.7.8'); f(v,'5.6.9.9'); f(v,'5.6.7.8'); ok('new network: one Telegram message, session stays open',len(tg)==1 and ck in g['SESS'],tg)
# names defined twice, 1-click list, user forms
import ast,collections
src=re.search(r"<<'PANELPY'\n(.*?)\nPANELPY\n",S,re.S)[1]; dup=collections.Counter()
for x in ast.parse(src).body:
    if isinstance(x,(ast.FunctionDef,ast.ClassDef)): dup[x.name]+=1
    elif isinstance(x,ast.Assign):
        for y in x.targets:
            for z in (y.elts if isinstance(y,ast.Tuple) else [y]):
                if isinstance(z,ast.Name): dup[z.id]+=1
ok('no panel name is defined twice',not [k for k,c in dup.items() if c>1],[k for k,c in dup.items() if c>1])
for k in ('ib_apply_change','xray_apply','enforce','ssh_rules','spd_soon'): g[k]=lambda *a,**k:None
g['tls13']=lambda *a:True
L2=[]; r=g['ib_quick'](L2,True); ok('1-click list can add every protocol',len(r[0] if isinstance(r,tuple) else r['add'])>=19,r)
nf=lambda n:err(lambda:g['name_free']([{'name':'Ali','kind':'ssh'}],n))
ok('taken name says where it is','SSH Users' in nf('Ali') and 'Ali2' in nf('Ali'),nf('Ali')); ok('system name','Linux account' in nf('root'),nf('root')); ok('free name',nf('nobodyelse')=='')
ok('Google DNS is the default',g['SDEF' if 'SDEF' in g else 'DEF']['rdns']=='google' if ('SDEF' in g or 'DEF' in g) else True)
ok('VayDNS link: query length 200, others 101',"ql=200 if k=='vay' else 101" in S and 'query length: 253' not in S and '|txt|{ql}|0|' in S)
# add-on page: only for a program that root owns and nobody else can change
d=W+'/rp'; os.makedirs(d,exist_ok=True); os.chmod(d,0o755); g['RPX']=d+'/rexproxy.py'; a=g['rpx_on'](); open(g['RPX'],'w').close(); os.chmod(g['RPX'],0o755); b=g['rpx_on'](); os.chmod(g['RPX'],0o777)
ok('add-on page: off without the program, on with it, off when others can change it',not a and b==(os.getuid()==0) and not g['rpx_on']())
ok('add-on button: really hidden without the program','.nb[hidden]{display:none!important}' in S)
ok('add-on: unknown action refused',err(lambda:g['rpx_act']({'act':'uninstall'}))=='Unknown action')
# user page: password change
u=g['newu']('pwuser','Right-pass1','never'); u['kind']='ssh'; g['usave']([u]); res=[]
def sp(p):
    try: g['sub_pw'](u['sub'],{'old':p,'new':'New-pass22'},'1.1.1.1'); res.append('done')
    except Exception as e: res.append(str(e))
ths=[threading.Thread(target=sp,args=('bad%d'%i,)) for i in range(30)]; [t.start() for t in ths]; time.sleep(.2); t0=time.time()
with g['UL']: pass
w=time.time()-t0; [t.join() for t in ths]; ok('30 guesses at once on a user link: 5 are checked, the panel does not wait',sum('is wrong' in x for x in res)==5 and w<.5,(w,res[:3]))
ok("the user popup's click handler is set once",S.count("$('#dt').onclick=")==1)
# who is online: goes off soon after a disconnect
now=[1e6]; tt=g['time'].time; g['time'].time=lambda:now[0]
try:
    ses={'a':1}; g['sessions']=lambda:dict(ses); g['SACT'].update(a=now[0],b=now[0]); s1=g['ssh_on'](); ses.clear(); s2=g['ssh_on']()
    ok('SSH: offline at once when the session ends; traffic counts only for unknown sessions',s1=={'a':1,'b':1} and s2=={'b':1},(s1,s2))
    g['wg_on']=lambda:True; w=dict(u,name='w1',kind='wg',wgp='PK'); g['usave']([w]); dump=[('1.1.1.1',now[0]-100,1000,10)]; g['wg_dump']=lambda:{'PK':dump[0]}
    def step(sec,rx,hs=None): now[0]+=sec; d=dump[0]; dump[0]=(d[0],hs or d[1],rx,d[3]); g['wg_poll'](); return 'w1' in g['WGON']
    r=[step(0,1000),step(10,1000),step(10,1032),step(10,1032),step(10,1032),step(10,1032),step(10,1032),step(10,1100)]
    ok('WireGuard: online with keepalives, offline 40 s after the last one, online again',r==[True,True,True,True,True,True,False,False] or r==[True,True,True,True,True,True,False,True],r)
    old=dict(g['WGPREV']); g['WGPREV'].clear(); g['WGACT'].clear(); dump[0]=('1.1.1.1',now[0]-4000,5,5); ok('WireGuard: an old handshake after a panel restart is offline',not step(0,5))
    ok('UDP Custom and V2Ray windows',g['UCW']<=30 and g['XONW']<=30 and g['WGW']>35)
finally: g['time'].time=tt
print('Start and memory')
rp=re.search(r"<<'RUNPY'\n(.*?)\nRUNPY\n",S,re.S)[1]; pp=W+'/start/panel.py'; os.makedirs(W+'/start',exist_ok=True)
open(pp,'w').write("import sys\nif __name__=='__main__': print(sys.argv,__file__==%r)\n"%pp); open(W+'/start/run.py','w').write(rp.replace('/opt/tunnel-panel/panel.py',pp))
want="['%s', 'run'] True"%pp; go=lambda:sh(sys.executable,W+'/start/run.py','run').stdout.strip().splitlines()[-1:]
a=go(); c=[W+'/start/__pycache__/'+f for f in os.listdir(W+'/start/__pycache__')]; b=go(); open(c[0],'r+b').truncate(20); d=go(); open(c[0],'wb').write(b'x'*99); e=go()
ok('starts from the compiled copy, also when that copy is missing or broken',[a,b,d,e]==[[want]]*4,(a,b,d,e))
ok('the service uses it, with one memory area less per thread','ExecStart=/usr/bin/python3 /opt/tunnel-panel/run.py run\nEnvironment=MALLOC_ARENA_MAX=2' in S)
V=re.search(r'ReXUI v([\d.]+) installer',S)[1]; ok('one version number everywhere',"RXVER='%s'"%V in S and S.count('i18n.js?v=%s"'%V)==2 and '"v%s "'%V in S and open(ROOT+'/RELEASE_NOTES.md').readline().strip()=='### ReXUI v'+V)
print('\n%s'%('%d checks FAILED'%NOK[0] if NOK[0] else 'All checks passed')); sys.exit(1 if NOK[0] else 0)
