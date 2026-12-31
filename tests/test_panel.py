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
b=bk('ali1'); b['users'][0].update(kind='v2ray',slim=float('nan'),dev=float('inf'),fdays=float('inf'),up=float('nan'),expts=float('-inf'),seen=1e999,lim=5); g['restore'](b); u=g['uload']()[0]; json.dumps(u,allow_nan=False); ok('numbers that are no numbers do not come in',u['slim']==0 and u['up']==0 and u['lim']==5 and len(g['users_list']())==1,u)
b=bk('ali1'); b['users'][0].update(fdays=10**12); g['restore'](b); u=g['uload']()[0]; b=bk('ali1'); b['users'][0].update(expts=10**18,exp='2099-01-01'); g['restore'](b); v_=g['uload']()[0]; ok('impossible dates do not come in, the user comes back switched off',(u['fdays'],u['en'],v_['expts'],v_['en'])==(0,False,0,False),(u,v_))
b=bk('ali1'); b['users'][0].update(fdays=30); g['restore'](b); u=g['uload']()[0]; ok('a real first-use expiry stays',u['fdays']==30 and u['en'] is not False,u)
b=bk('ali1'); b['users'][0].update(kind='v2ray',cdn='1.2.3.4:443?security=none@evil.com',host='evil.com/x',sni='ok.example.com',note='n'*9000,ibs=['i'*9000,'i1',{'a':1}]); g['restore'](b); u=g['uload']()[0]; ok('bad addresses of a user do not come in, long texts are cut',not u.get('cdn') and u['host']=='' and u['sni']=='ok.example.com' and len(u['note'])==500 and u['ibs']==['i'*40,'i1'],u)
b=bk('ali1'); b['users'][0].update(kind='v2ray',cdn='cdn.good.com'); calls.clear(); g['restore'](b); u=g['uload']()[0]; c=[x[0] for x in calls if x[0][0]=='usermod']; ok('a good CDN address stays, a user without SSH is never opened for it',u['cdn']=='cdn.good.com' and not any(x[1]=='-U' for x in c),c)
b=bk('hal1'); b['users'][0].update(kind='ssh',pw='New-pass1'); g['restore'](b); ok('after a restore no half mark is left',not os.path.exists(g['RSHALF'])); us=g['uload']()
for x in us: x['lk']=False
g['usave'](us); open(g['RSHALF'],'w').write('1'); calls.clear(); g['rs_heal'](); c=[x for x in calls if x[0][0]=='chpasswd']; u=next(x for x in g['uload']() if x['name']=='hal1'); ok('a restore that was cut off: Linux gets the password of the list, enforce opens the account',u['lk'] and any('hal1:New-pass1\n'==x[1] for x in c) and not os.path.exists(g['RSHALF']),(u['lk'],c))
calls.clear(); g['rs_heal'](); ok('without the mark nothing is touched',not calls)
b=bk('hal2'); b['users'][0].update(kind='ssh',pw='New-pass2',en=False); real_=g['run']; g['run']=lambda *a,**k: g['sp'].CompletedProcess(a,1,'','') if a[:2]==('usermod','-L') else real_(*a,**k); real_e=g['enforce']; g['enforce']=lambda *a,**k:None; g['restore'](b); g['run']=real_; g['enforce']=real_e; u=next(x for x in g['uload']() if x['name']=='hal2'); ok('restore: an account that could not be locked is not called locked',u['lk'] is False,u['lk'])
s_=g['sload'](); s_.update(tgtoken='',tgchat='',tgbkpass=''); g['wjson'](g['SETF'],s_); b=bk('ali1'); b['settings']=dict(g['sload'](),tgtoken='123456789:'+'B'*35,tgchat='999',tgbkpass='longenough1'); real_e=g['enforce']; N9=[0]
def boom(*a):
    N9[0]+=1
    if N9[0]==1: raise RuntimeError('x')
g['enforce']=boom
try: g['restore'](dict(b,usetg=True)); m9=''
except g['Err'] as e: m9=str(e)
g['enforce']=real_e; n=g['sload'](); ok('a failed restore puts the Telegram settings back too','put back' in m9 and n['tgtoken']==n['tgchat']==n['tgbkpass']=='',(m9,n['tgtoken'],n['tgchat']))
g['ssave_raw'](dict(g['sload'](),tgbkpass='x'),check=False,keys=True); ok('a backup password of one letter does not come in',g['sload']()['tgbkpass']=='')
# a whole server: every setting, the ports and the certificate
S0=g['sload'](); allk=dict(S0); allk.update(addr='9.9.9.8',sni='a.example.com',host='h.example.com',path='/pp',wspath='/ww',rsni='www.apple.com',rpriv='A'*43,rpub='B'*43,rsid='ab12',btorrent=True,bads=True,wsites='geosite:google',b25=False,bot=False,autodel=9,brand='BB',tagline='tt',accent='blue',acset=True,health=False,report=True,rhour=5,tgbackup=True,rbday=2,rbtime='05:10',announce='hello',cname='{user}-{type}',flag='DE',autoclean=False,fsite='blog',ftitle='x',xauto=True,rxchk=False,ovhost='o.example.com',dns_ns='t.example.com',slip_ns='slip.example.com',vay_ns='vay.example.com',hy_bw=50,cdn_dom='c.example.com',cdn_addr='5.6.7.8',perf='balanced',h443=False,tgshare=True,tgib=False,jsub=False,jfrag=False,jpk='1-3',jlen='50-60',jint='5-9',jnoise=True,jmux=False,rdns='cloudflare' if 'cloudflare' in g['RDNS'] else list(g['RDNS'])[-1],bn_on=True,bn_msg='hi',bn_name='nn')
allk['rports']={'www.apple.com:443':8555}
g['dnsok']=lambda ip:True; g['ddns_update']=lambda:g['DDNS'].update(ok=True); PA=[]; g['port_apply']=lambda:PA.append(1); g['E']['PANEL_PORT']='34591'; g['IPS']['v4']='5.5.5.5'
sh('openssl','req','-new','-x509','-days','90','-nodes','-subj','/CN=vpn.example.com','-out',W+'/c.pem','-keyout',W+'/k.pem')
g['run']=lambda *a,inp=None,t=40:(calls.append((a,inp)),real(*a,inp=inp,t=t) if a[0]=='openssl' else subprocess.CompletedProcess(a,0,'',''))[1]
g['h_on']=lambda:False
srv={'ip':'9.9.9.9','ports':{'PANEL_PORT':27513,'WS_PORT':8881,'SSL_PORT':444,'HY_PORT':'x','NOPE':5},'hop':'0','cert':{'crt':open(W+'/c.pem').read(),'key':open(W+'/k.pem').read(),'src':'domain','name':'vpn.example.com'}}
REC=('dns_ns','slip_ns','vay_ns','cdn_dom','cdn_addr','ddns_dom','ddns_tok'); g['wjson'](g['SETF'],dict(g['sload'](),dns_ns='t.here.com',cdn_dom='cdn.here.com',cdn_addr='7.7.7.7',ddns_dom='here')); allk.update(ddns_dom='old',ddns_tok='0'*36)
b=dict(bk('ali1'),settings=dict(allk),srv=srv); c=g['restore'](dict(b,check=1)); ok('restore names what is different',any('27513' in x for x in c['srv']) and any('vpn.example.com' in x for x in c['srv']) and not PA,c)
r=g['restore'](json.loads(json.dumps(b))); n=g['sload'](); miss=[k for k in allk if n[k]!=allk[k] and k not in ('tgtoken','tgchat','tgbkpass','pfix','m2116')+REC]; ok('every setting comes back',not miss and not r['part'],(miss,r))
ok('DNS and CDN records stay as they are here',[n[k] for k in REC]==['t.here.com','','','cdn.here.com','7.7.7.7','here',''],[n[k] for k in REC]); b7=json.loads(json.dumps(b)); b7['settings']=dict(g['sload'](),xauto=not g['sload']()['xauto'],rbday=3,jlen='7-9',tgib=not g['sload']()['tgib']); ok('a restore names every setting that it changes',set(g['restore'](dict(b7,check=1))['sets'])=={'automatic Xray update','scheduled reboot','app settings','Telegram'},g['restore'](dict(b7,check=1))['sets']); ok('and are not named',not any('DNS' in x or 'CDN' in x for x in c['sets'] if x!='DNS servers'),c['sets'])
ok('without a yes the ports and the certificate stay',g['P']('PANEL_PORT',0)==34591 and g['certinfo']()['src']=='self-signed' and not g['sub_olds'](),r)
g['socket'].gethostbyname=lambda d:'9.9.9.9'; PA.clear(); r=g['restore'](dict(json.loads(json.dumps(b)),take=True)); ci=g['certinfo']()
ok('with a yes: the other ports come, the panel keeps its own',g['P']('PANEL_PORT',0)==34591 and g['P']('WS_PORT',0)==8881 and g['P']('SSL_PORT',0)==444 and len(PA)==1,r); ok('links of users with the old panel port go on working there',g['sub_olds']()==[27513] and 27513 in g['SUBOL'] and g['E']['SUB_OLD']=='27513',(g['sub_olds'](),list(g['SUBOL'])))
ok('with a yes: the certificate, renewed later',ci['domain']=='vpn.example.com' and ci['src']=='restored' and 80<ci['days']<91,ci); ok('and says where the domain must point',any('vpn.example.com' in x and '5.5.5.5' in x for x in r['tell']),r)
ok('also when it takes the place',g['sload']()['cdn_dom']=='cdn.here.com' and g['sload']()['ddns_dom']=='here')
g['usave']([]); g['restore'](json.loads(json.dumps(b))); ok('a deleted user comes back, the records stay',[x['name'] for x in g['uload']()]==['ali1'] and g['sload']()['dns_ns']=='t.here.com')
u=g['uload']()[0]; ok('a link has the domain and the port of this server',g['sub_url'](u)=='https://vpn.example.com:34591/sub/'+u['sub'],g['sub_url'](u))
ok('nothing is asked for the same server',g['restore'](dict(json.loads(json.dumps(b)),check=1))['srv']==[],g['restore'](dict(b,check=1))['srv'])
o_=g['backup_obj'](); ok('the backup holds ports and certificate',o_['srv']['ports']['PANEL_PORT']==34591 and o_['srv']['subold']==[27513] and 'PRIVATE KEY' in o_['srv']['cert']['key'])
b2=json.loads(json.dumps(b)); b2['settings']['addr']='9.9.9.9'; g['restore'](b2); ok('the IP of the old server is not used here',g['sload']()['addr']=='',g['sload']()['addr'])
b2['srv']={'ip':[],'ports':{'PANEL_PORT':22,'WS_PORT':True,'SSL_PORT':-4},'hop':'9-1','cert':{'crt':'BEGIN CERTIFICATE','key':'PRIVATE KEY','name':'a\nSOURCE=x'}}; r=g['restore'](dict(b2,take=True))
ok('a broken port or certificate is refused, the users are there',r['users']==1 and g['P']('PANEL_PORT',0)==34591 and g['P']('WS_PORT',0)==8881 and g['certinfo']()['domain']=='vpn.example.com' and g['sub_olds']()==[27513],r)
sh('openssl','req','-new','-x509','-days','90','-nodes','-subj','/CN=new.example.org','-out',W+'/c2.pem','-keyout',W+'/k2.pem'); b8=json.loads(json.dumps(b)); b8['srv']['cert']={'crt':open(W+'/c2.pem').read(),'key':open(W+'/k2.pem').read(),'src':'domain','name':'new.example.org'}; b8['srv']['ports']={'PANEL_PORT':34591}
c=g['restore'](dict(json.loads(json.dumps(b8)),check=1)); r=g['restore'](dict(json.loads(json.dumps(b8)),take=True)); ok('another domain in the backup: the panel stays on the domain it has, and it is said',g['certinfo']()['domain']=='vpn.example.com' and c['dom']==['new.example.org','vpn.example.com'] and r['dom']=='new.example.org' and not any('certificate' in x for x in c['srv']),(c['dom'],r['dom'],c['srv']))
g['sub_old_set']([]); ok('and the old port is closed again',not g['SUBOL'] and not g['sub_olds']()); g['sub_old_set']([27513]); r=g['port_set']({'key':'WS_PORT','port':27513},False); ok('a service may take an old link port',g['P']('WS_PORT',0)==27513 and not g['sub_olds']() and not g['SUBOL'],r); g['port_set']({'key':'WS_PORT','port':8881},False)
import socket as so9
q9=so9.socket(); q9.bind(('0.0.0.0',27514)); q9.listen(1); b9=g['sub_old_set']([27514]); q9.close(); r=g['port_set']({'key':'WS_PORT','port':27514},False); ok('also one that was not open at that moment: it does not come back',b9==[27514] and not g['sub_olds']() and g['E']['SUB_OLD']=='',(b9,g['E'].get('SUB_OLD')))
g['cfg_set']('SUB_OLD','27514_27515'); ok('a port that a service has now is never an old link port',g['sub_olds']()==[27515],g['sub_olds']()); g['sub_old_set']([]); g['port_set']({'key':'WS_PORT','port':8881},False)
g['sub_old_set']([27516]); L9=g['ib_load'](); y9=dict(id='iold9',name='x',proto='vless',net='tcp',sec='none',b='',port=27516,on=False); g['ib_save'](L9+[y9]); g['sub_old_listen']()
ok('an inbound that is off leaves the port to the old links, and may still be turned on',27516 in g['SUBOL'] and 27516 not in g['ib_hports'](),g['SUBOL']); g['ib_save'](L9+[dict(y9,on=True)]); g['sub_old_listen']()
ok('an inbound has the port of old links: the links give way',27516 not in g['SUBOL'] and 27516 not in g['ib_hports'](),g['SUBOL'])
g['ib_save'](L9); g['sub_old_listen'](); ok('the inbound is gone: the old links are back',27516 in g['SUBOL'] and g['ib_hports']().get(27516)=='old subscription links',g['SUBOL']); g['sub_old_set']([])
q9=so9.socket(); q9.setsockopt(so9.SOL_SOCKET,so9.SO_REUSEADDR,1); q9.bind(('0.0.0.0',27518)); q9.listen(1); sl9=g['ss_listeners']; g['ss_listeners']=lambda *a:{('tcp',27518):'nginx'}; g['sub_old_set']([27518]); q9.close(); g['ss_listeners']=lambda *a:{}; g['sub_old_listen'](); a9=27518 in g['SUBOL']; g['SUBOF'][27518]-=3700; g['sub_old_listen'](); b9=27518 in g['SUBOL']; g['sub_old_set']([])
ok('the port of another program is not taken while that one restarts, only when it is gone for an hour',not a9 and b9,(a9,b9))
q9=so9.socket(); q9.setsockopt(so9.SOL_SOCKET,so9.SO_REUSEADDR,1); q9.bind(('0.0.0.0',27519)); q9.listen(1); g['ss_listeners']=lambda *a:{('tcp',27519):'xray'}; g['sub_old_set']([27519]); q9.close(); g['sub_old_listen'](); ok('a port that Xray lets go of is taken again',27519 in g['SUBOL']); g['sub_old_set']([]); g['ss_listeners']=sl9
for x in (None,5,[],'x',{'ports':[],'cert':'x'},{'ports':None,'cert':{'crt':5,'key':[]}}): r=g['restore'](dict(b2,srv=x,take=True)); ok('odd server part %r'%(x,),r['users']==1 and not r['part'],r)
for k in list(allk):
    for v in (None,[],{},'\n;x',-1,1e99):
        q=json.loads(json.dumps(b)); q.pop('srv'); q['settings'][k]=v
        try: g['restore'](q)
        except Exception as e: ok('odd setting %s=%r'%(k,v),0,repr(e))
        json.dumps(g['sload']())
ok('odd settings do not stop a restore',1)
g['run']=lambda *a,inp=None,t=40:(calls.append((a,inp)),subprocess.CompletedProcess(a,0,'',''))[1]
import shutil as _sh; _sh.rmtree(g['CD'],ignore_errors=True); g['wjson'](g['SETF'],S0); calls.clear()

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
print('Subscription port')
import http.client as HC
g['Srv']=ThreadingHTTPServer; g['ss_listeners']=lambda *a:{}; g['run']=lambda *a,inp=None,t=40:subprocess.CompletedProcess(a,0,'','')
def fp_():
    s_=socket.socket(); s_.bind(('127.0.0.1',0)); q=s_.getsockname()[1]; s_.close(); return q
def gt(p,u,m='GET',b=None):
    c=HC.HTTPConnection('127.0.0.1',p,timeout=9); c.request(m,u,b,{'X-Req':'1'}); r=c.getresponse(); return r.status,r.read()
u=g['uload']()[0]; p1,p2=fp_(),fp_(); g['cfg_set']('PANEL_PORT',45678); g['cfg_set']('SUB_PORT',0); g['sub_listen'](); ok('off: the link has the panel port',':45678/sub/' in g['sub_url'](u))
r=g['port_set']({'key':'SUB_PORT','port':p1}); ok('on: the link has the own port',':%d/sub/%s'%(p1,u['sub']) in g['sub_url'](u) and r['port']==p1,r)
ok('the link answers there',gt(p1,'/sub/'+u['sub'])[0]==200); g['cfg_set']('PANEL_PORT',45679); ok('a new panel port does not change the link',':%d/'%p1 in g['sub_url'](u))
B_=g['BASE']; L_=[B_,B_[:-1],B_+'api/state',B_+'api/backup',B_+'api/brand',B_+'api/captcha',B_+'st/ping',B_+'manifest.webmanifest','/','/sub/','/sub/'+'0'*32,'/sub/'+u['sub']+'/../..'+B_,'//'+B_,'/sub/'+u['sub']+'?x='+B_+'api/state']
ok('nothing of the panel answers there',all(gt(p1,x)[0]==404 for x in L_[:-1]) and b'"users"' not in gt(p1,L_[-1])[1],[(x,gt(p1,x)[0]) for x in L_])
ok('no login there',gt(p1,B_+'api/login','POST','{"u":"admin","p":"x"}')[0]==404 and gt(p1,B_+'api/restore','POST','{}')[0]==404)
g['port_set']({'key':'SUB_PORT','port':p2}); time.sleep(.2)
try: gt(p1,'/'); dead=False
except OSError: dead=True
ok('moved: old port closed, new one answers',dead and gt(p2,'/sub/'+u['sub'])[0]==200)
ok('an inbound can not take it','subscription links' in str(g['ib_hports']().get(p2)))
bl=socket.socket(); bl.bind(('0.0.0.0',0)); bl.listen(); p3=bl.getsockname()[1]; g['cfg_set']('SUB_PORT',p3); g['sub_listen'](); ok('port taken by another program: links use the panel port',':45679/' in g['sub_url'](u)); bl.close(); g['sub_listen'](); ok('and come back when it is free',':%d/'%p3 in g['sub_url'](u))
g['sub_away']([p3],'test'); ok('makes room for an inbound of a backup',g['P']('SUB_PORT',0)==0 and ':45679/' in g['sub_url'](u))
g['port_set']({'key':'SUB_PORT','port':p1}); ok('switched off again',g['port_set']({'key':'SUB_PORT','port':0})['port']==0 and ':45679/' in g['sub_url'](u))
CH=[]; ANS=[{'ok':0,'n':3}]; g['_ch_tcp']=lambda h,p,n=3:(CH.append(p),ANS[0])[1]; g['port_set']({'key':'SUB_PORT','port':p1}); g['IPS']['v4']='5.5.5.5'
g['sub_check'](); i_=g['sub_info'](); ok('closed from outside: links use the panel port, the owner is told',i_['bad'] and ':45679/' in g['sub_url'](u) and len(CH)==2,(i_,CH)); ok('the port still listens',gt(p1,'/sub/'+u['sub'])[0]==200)
ANS[0]={'err':'busy'}; g['sub_check'](); ok('nobody could look: nothing changes',g['sub_info']()['bad'])
ANS[0]={'ok':3,'n':3}; r=g['sub_ask'](); ok('opened: links use the own port again',r['open'] and not r['bad'] and ':%d/'%p1 in g['sub_url'](u)); n_=len(CH); g['sub_check'](); ok('and it is not asked again',len(CH)==n_)
g['cfg_set']('SUB_NEW',1); ok('news for servers that were updated',g['sub_info']()['new']); g['cfg_set']('SUB_NEW',0); g['port_set']({'key':'SUB_PORT','port':0})
ok('zero only for the subscription port','1-65535' in err(lambda:g['port_set']({'key':'PANEL_PORT','port':0})))
print('Start and memory')
rp=re.search(r"<<'RUNPY'\n(.*?)\nRUNPY\n",S,re.S)[1]; pp=W+'/start/panel.py'; os.makedirs(W+'/start',exist_ok=True)
open(pp,'w').write("import sys\nif __name__=='__main__': print(sys.argv,__file__==%r)\n"%pp); open(W+'/start/run.py','w').write(rp.replace('/opt/tunnel-panel/panel.py',pp))
want="['%s', 'run'] True"%pp; go=lambda:sh(sys.executable,W+'/start/run.py','run').stdout.strip().splitlines()[-1:]
a=go(); c=[W+'/start/__pycache__/'+f for f in os.listdir(W+'/start/__pycache__')]; b=go(); open(c[0],'r+b').truncate(20); d=go(); open(c[0],'wb').write(b'x'*99); e=go()
ok('starts from the compiled copy, also when that copy is missing or broken',[a,b,d,e]==[[want]]*4,(a,b,d,e))
ok('the service uses it, with one memory area less per thread','ExecStart=/usr/bin/python3 /opt/tunnel-panel/run.py run\nEnvironment=MALLOC_ARENA_MAX=2' in S)
V=re.search(r'ReXUI v([\d.]+) installer',S)[1]; ok('one version number everywhere',"RXVER='%s'"%V in S and S.count('i18n.js?v=%s"'%V)==2 and '"v%s "'%V in S and open(ROOT+'/RELEASE_NOTES.md').readline().strip()=='### ReXUI v'+V)
print('Ways to the inside')
ga=socket.gethostbyname; socket.gethostbyname=lambda h:'127.0.0.1' if h=='in.example.com' else '93.184.216.34'
IW=[dict(id='w1',name='Tun',proto='tunnel',net='tcp',sec='none',port=33001,on=True,taddr='127.0.0.1',tport=3306,tnet='tcp'),dict(id='w2',name='Real',proto='vless',net='tcp',sec='reality',port=33003,on=True,sni='www.apple.com',target='in.example.com:22'),
    dict(id='w3',name='Fall',proto='vless',net='tcp',sec='tls',port=33004,on=True,fbs=[{'dest':'3306'}]),dict(id='w4',name='Good',proto='vless',net='tcp',sec='reality',port=33005,on=True,sni='www.apple.com')]
def bw(): b=bk('ali1'); b['inbounds']=[dict(x) for x in IW]; return b
on_=lambda:{x['name']:x['on'] for x in g['ib_load']() if x['port']>33000}
c=g['restore'](dict(bw(),check=1)); ok('a backup with ways into the server: the owner sees each one',len(c['ways'])==3 and '127.0.0.1:3306' in c['ways'][0],c['ways'])
g['restore'](bw()); ok('without a yes they come back switched off, the others work',on_()=={'Tun':False,'Real':False,'Fall':False,'Good':True},on_())
g['restore'](dict(bw(),ways=True)); ok('with a yes they are on',all(on_().values()),on_()); ok('ways that are here already are not asked again',g['restore'](dict(bw(),check=1))['ways']==[])
RT=[]
for v in ('127.0.0.1:22','in.example.com:443','abc','www.x.com:99999','www.apple.com:443'): b=bk('ali1'); b['users'][0]['rtarget']=v; g['restore'](b); RT.append(next(u for u in g['uload']() if u['name']=='ali1')['rtarget'])
ok('Reality site of a user: only a real website',RT==['']*4+['www.apple.com:443'],RT); socket.gethostbyname=ga
os.makedirs(g['BKD'],exist_ok=True); g['backup_file'](); n_=len(g['ib_load']())
for f in (g['IBF'],g['IBF']+'.bak'): open(f,'w').write('{broken')
ok('inbounds and their copy damaged: taken from the daily backup',n_>0 and len(g['ib_load']())==n_)
f=g['BKD']+'/before-restore.json'; open(f,'w').write('{}'); g['backup_file'](); a=os.path.exists(f); os.utime(f,(1,1)); g['backup_file'](); ok('the copy from before a restore goes after a week',a and not os.path.exists(f))
GT="""
import sys,os,socket,subprocess,fcntl,struct,re,tempfile
S=open(sys.argv[1]).read(); W=tempfile.mkdtemp(); panel=re.search(r"^cat > /opt/tunnel-panel/panel.py.new <<'?(\\w+)'?\\n(.*?)^\\1$",S,re.S|re.M)[2]; g={'__name__':'panel'}
exec(compile(panel[:panel.index("if __name__=='__main__':")].replace("T='/etc/tunnel'","T='%s'"%W),'panel.py','exec'),g)
q=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); fcntl.ioctl(q,0x8914,struct.pack('16sh14x',b'lo',0x41)); K=[]
for p in (3306,8088): s=socket.socket(); s.bind(('0.0.0.0',p)); s.listen(20); K.append(s)
g['ib_load']=lambda:[]; g['FAM']=['iptables']; g['uload_ro']=lambda:[{'name':'a'}]; g['hassh']=lambda u:True; g['uidof']=lambda n:1234
def go(uid,p,src=''): return subprocess.run([sys.executable,'-c',"import os,socket\\nos.setgid(%d);os.setuid(%d)\\ns=socket.socket();s.settimeout(2)\\n%s\\ntry: s.connect(('127.0.0.1',%d));print(1)\\nexcept OSError: print(0)"%(uid,uid,"s.bind(('%s',0))"%src if src else '',p)],capture_output=True,text=True).stdout.strip()
ip=lambda c:subprocess.run(['iptables']+c.split(),capture_output=True)
g['lo_guard'](); r=[go(1234,3306)]
g['lo_guard'](False); r.append(go(1234,3306)); ip('-N ufw-before-output'); ip('-A ufw-before-output -o lo -j ACCEPT'); ip('-A OUTPUT -j ufw-before-output')
for d in ('127.0.0.0/8','10.0.0.0/8'): ip('-N REXUI_LO'); ip('-A OUTPUT -p tcp --syn -d %s -j REXUI_LO'%d)
r.append(go(1234,3306)); g['LOG_'][0]=None; g['lo_guard'](); r+=[go(1234,3306),go(0,3306)]; o=lambda:subprocess.run(['iptables','-S','OUTPUT'],capture_output=True,text=True).stdout; a=o(); g['lo_guard'](); r.append(str(int(a==o() and a.count('-d 127.0.0.0/8')==1)))
g['tun_in'](True,'127.5.0.0/16','TX'); r+=[go(0,3306,'127.5.0.9'),go(0,8088,'127.5.0.9'),go(0,3306)]; g['tun_in'](False,'127.5.0.0/16','TX'); r.append(go(0,3306,'127.5.0.9')); print(''.join(r),g['FWBAD'])
g['P']=lambda k,d=0:{'UDPGW_PORT':7300,'SSH_PORT':22}.get(k,d); s=socket.socket(); s.bind(('127.0.0.1',7300)); s.listen(9)
fcntl.ioctl(q,0x8916,struct.pack('16sHH4s8x',b'lo:1',socket.AF_INET,0,socket.inet_aton('8.8.4.4'))); g['own_ips']=lambda:['8.8.4.4']; pw_=g['pwd'].getpwnam
class Q_: pw_uid=1777
def go2(uid,p): return subprocess.run([sys.executable,'-c',"import os,socket\\nos.setgid(%d);os.setuid(%d)\\ns=socket.socket();s.settimeout(2)\\ntry: s.connect(('8.8.4.4',%d));print(1)\\nexcept OSError: print(0)"%(uid,uid,p)],capture_output=True,text=True).stdout.strip()
class PWX:
    getpwnam=staticmethod(lambda n:Q_ if n=='rexui-xray' else pw_(n))
pwd0=g['pwd']; g['pwd']=PWX; g['lo_guard'](); z=[go2(1234,3306),go2(1777,3306),go2(1234,8088),go2(1777,8088),go2(0,3306),go(1777,3306)]
c0=subprocess.run(['iptables','-S'],capture_output=True,text=True).stdout; g['lo_guard'](); z.append(str(int(c0==subprocess.run(['iptables','-S'],capture_output=True,text=True).stdout)))
g['ib_load']=lambda:[{'port':3306}]; g['lo_guard'](); z+=[go2(1234,3306),go2(1777,3306),str(int(('8.8.4.4','tcp/3306') not in g['db_pairs']() and ('8.8.4.4','tcp/5432') in g['db_pairs']() and ('8.8.4.4','udp/11211') in g['db_pairs']()))]; g['ib_load']=lambda:[]
us=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); us.bind(('0.0.0.0',11211)); us.settimeout(.5); uv=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); uv.bind(('0.0.0.0',5555)); uv.settimeout(.5)
def gu(uid,p,k,h='8.8.4.4'):
    subprocess.run([sys.executable,'-c',"import os,socket\\nos.setgid(%d);os.setuid(%d)\\ns=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)\\ntry: s.sendto(b'x',('%s',%d))\\nexcept OSError: pass"%(uid,uid,h,p)])
    try: k.recv(9); return '1'
    except OSError: return '0'
go0=lambda uid:subprocess.run([sys.executable,'-c',"import os,socket\\nos.setgid(%d);os.setuid(%d)\\ns=socket.socket();s.settimeout(2)\\ntry: s.connect(('0.0.0.0',8088));print(1)\\nexcept OSError: print(0)"%(uid,uid)],capture_output=True,text=True).stdout.strip()
nb=pw_('nobody').pw_uid; print('udp',go0(1234)+go0(0)+gu(1777,11211,us)+gu(nb,11211,us)+gu(0,11211,us)+gu(1777,5555,uv)+gu(1777,11211,us,'127.0.0.1'))
g['lo_guard'](False); z+=[go2(1234,3306),str(int('REXUI_LO' not in subprocess.run(['iptables','-S'],capture_output=True,text=True).stdout))]; print('own',''.join(z),g['FWBAD']); g['pwd']=pwd0
def srv():
    import threading
    def go_():
        while 1:
            c,_=s.accept(); c.sendall(b'y'*200000); d=0
            while d<50000:
                z=c.recv(65536)
                if not z: break
                d+=len(z)
            c.close()
    threading.Thread(target=go_,daemon=True).start()
srv(); g['lo_guard']=lambda *a:None; g['ssh_rules'](True)
if subprocess.run(['iptables','-t','mangle','-S','REXUI_IN'],capture_output=True,text=True).stdout.count('--comment u')==1:
    subprocess.run([sys.executable,'-c',"import os,socket\\nos.setgid(1234);os.setuid(1234)\\ns=socket.create_connection(('127.0.0.1',7300));n=0\\nwhile n<200000: n+=len(s.recv(65536))\\ns.sendall(b'x'*50000)\\ns.recv(1)"])
    g['ssh_collect'](); v=g['PEND'].get(1234,{}); print('UDPGW',50000<v.get('up',0)<90000 and 200000<v.get('down',0)<260000,v)
else: print('UDPGW True (no counters here)')
"""
open(W+'/gt.py','w').write(GT); sd=[] if os.geteuid()==0 else ['sudo','-n']; pr=sh(*sd,'unshare','-n','iptables','-w','-S')
if pr.returncode: print('  --   firewall test left out (no root here)')
else: r=sh(*sd,'unshare','-n',sys.executable,W+'/gt.py',ROOT+'/install.sh'); L_=r.stdout.strip().split('\n'); ok('UDP of SSH users counts for their data limit',len(L_)>1 and L_[-1].startswith('UDPGW True'),r.stdout+r.stderr[-400:]); ok('SSH users stay out of the server with and without ufw, VPN users out of its databases',L_[0]=='0110110111 {}',r.stdout+r.stderr[-400:]); ok('UDP services of the server are closed for users too',L_[1:2]==['udp 0100111'],r.stdout); L_.pop(1); ok('the public address is no way around it, ports of ReXUI stay open',L_[1:2]==['own 001111111111 {}'],r.stdout+r.stderr[-400:])
print('Real address, server watch, names')
ws=next(b for p_,_,b in docs if 'ws-ssh.py' in p_); fs=socket.socket(); fs.bind(('127.0.0.1',0)); fs.listen(20); wp=socket.socket(); wp.bind(('127.0.0.1',0)); WP=wp.getsockname()[1]; wp.close(); md=W+'/wsm'; os.makedirs(md)
open(W+'/ws.py','w').write(ws.replace("MAPD='/run/rexui-ws'","MAPD='%s'"%md).replace('DMUX=10812','DMUX=0')); wpr=subprocess.Popen([sys.executable,W+'/ws.py',str(WP),str(fs.getsockname()[1])],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); wait(1)
def thru(*parts):
    c=socket.create_connection(('127.0.0.1',WP)); c.settimeout(4)
    for x in parts: c.sendall(x); wait(.1)
    fs.settimeout(4); k,a=fs.accept(); k.settimeout(4); d=k.recv(999); wait(.2)
    try: ip_=open(md+'/%d'%a[1]).read()
    except OSError: ip_=''
    k.close(); c.close(); return ip_,d
PX=b'PROXY TCP4 5.6.7.8 1.2.3.4 1111 2083\r\n'; GH=b'GET / HTTP/1.1\r\nUpgrade: websocket\r\n\r\n'
try:
    TR=[thru(PX+GH+b'SSH-2.0-x\r\n'),thru(PX[:9],PX[9:],GH,b'SSH-2.0-x\r\n'),thru(b'PROXY TCP6 ::ffff:5.6.7.8 ::1 1 2\r\n'+GH+b'SSH-2.0-x\r\n'),thru(GH+b'SSH-2.0-x\r\n')]
except OSError as e: TR=repr(e)
wpr.kill(); ok('SSH WS TLS: the real address of the phone is known, the login gets through',TR==[('5.6.7.8',b'SSH-2.0-x\r\n')]*3+[('',b'SSH-2.0-x\r\n')],TR)
g['doc_ports']=lambda:{'list':[{'p':p_,'pr':q_,'n':'x','pub':True,'own':False} for p_,q_ in ((7777,'udp'),(40000,'udp'),(8088,'tcp'))]}
ok('server watch sees new UDP ports, but not the ones of a moment',{x for x in g['sys_now']() if x.startswith('port|')}=={'port|7777|x (UDP)','port|8088|x'})
UL_=g['uload_ro']; g['uload_ro']=lambda:[{'name':'test'},{'name':'ahmed'}]; x=g['ai_mask']()[1]('Watch today: test torrent; ahmed mail-spam; test refused devices 3x\nWatch today: nothing'); g['uload_ro']=UL_
ok('a user called "test" is hidden from the AI too',x=='Watch today: User2 torrent; User1 mail-spam; User2 refused devices 3x\nWatch today: nothing',x)
print('Users: what they may keep')
sv={k:g[k] for k in ('run','uload','uload_ro','usave','rmuser','restore_','xray_apply','enforce','ssh_rules')}; CALLS=[]
os.makedirs(g['XD'],exist_ok=True); cf=g['XD']+'/config.json'
open(cf,'w').write(json.dumps({'inbounds':[{'settings':{'clients':[{'email':'good'},{'email':'gone'},{'email':'off'}]}},{'settings':{'address':'x'}}]}))
g['uload_ro']=lambda:[{'name':'good','exp':'never','up':0,'down':0},{'name':'off','en':False,'exp':'never','up':0,'down':0}]
g['run']=lambda *a,**k:(CALLS.append(a),subprocess.CompletedProcess(a,0,'',''))[1]; n_=g['xray_trim']()
ok('new settings refused: ended users go out of the running ones',n_==2 and [c['email'] for c in json.load(open(cf))['inbounds'][0]['settings']['clients']]==['good'] and any('restart' in c for c in CALLS))
g['xray_apply']=lambda *a:'bad thing'; g['enforce']=g['ssh_rules']=lambda *a:None; ok('and the owner is told','bad thing' in g['user_apply']({'ok':1}).get('xerr',''))
US=[dict(name='a',exp='never',up=0,down=9,lim=1)]; g['uload_ro']=lambda:US; g['UACC']['a']=[0,2**30]; x=g['near_limit'](); g['unpend']('a'); ok('data limit: seen at once, a reset forgets what was not written yet',x and 'a' not in g['UACC'] and not g['near_limit']())
B_={'users':[{'name':'a'}]}; DB=[[{'name':'a'}]]
def rs_(o,again=False):
    if not again: DB[0]=[{'name':'a'},{'name':'bad1'}]; g['RSTG'][0]=W+'/snap.json'; open(W+'/snap.json','w').write(json.dumps(B_)); raise RuntimeError('x')
RM=[]; g['restore_']=rs_; g['uload']=lambda:DB[0]; g['usave']=lambda u:DB.__setitem__(0,u); g['rmuser']=RM.append
try: g['restore']({})
except g['Err']: pass
ok('a failed restore leaves no new users behind',RM==['bad1'] and DB[0]==[{'name':'a'}],(RM,DB)); g.update(sv)
c=g['csv_import']; import inspect; b=dict(name='csvoff',exp='never'); mk_=g['mkuser']; g['mkuser']=lambda us,n,*a,**k:(us.append({'name':n,'exp':'never','up':0,'down':0}),us[-1])[1]; SV=[]; g['usave']=lambda u:SV.append(u); g['user_apply']=lambda r:r
c({'csv':'name,status\ncsva,active\ncsvb,disabled\n'}); x={u['name']:u.get('en',True) for u in SV[0] if u['name'].startswith('csv')}; g['mkuser']=mk_; g['usave']=sv['usave']; ok('a disabled user stays disabled in a CSV import',x=={'csva':True,'csvb':False},x)
g['UCADR']['u1']={('1.2.3.4',555):7.0}; g['UCAF']=W+'/ua.json'; g['uc_adr_save'](); ok('UDP Custom addresses are kept over a restart',g['uc_adr_load']().get('u1')=={('1.2.3.4',555):7.0})
fl=ws[ws.index('NEWC={}'):ws.index('async def to_ssh')]; import asyncio; z={'asyncio':asyncio,'LOCAL':('127.0.0.1',)}; exec(fl,z)
async def fl_(): return [z['flood']('9.9.9.9') for _ in range(302)],z['flood']('8.8.8.8'),z['flood']('127.0.0.1')
x=asyncio.run(fl_()); ok('one address can not take all places for logins',x[0].count(True)==2 and not x[1] and not x[2])
pv=dict((k,g[k]) for k in ('P','_ch_tcp','cfg_set')); CF={'SUB_PORT':2096,'PANEL_PORT':9000}; A_=[]; g['P']=lambda k,d=0:CF.get(k,d); g['cfg_set']=CF.__setitem__; an=[{'ok':1}]; g['_ch_tcp']=lambda h,p_:(A_.append(1),an[0])[1]; g['IPS']['v4']='5.6.7.8'; g['SUBSV'][1]=True; sl_=g['time'].sleep; g['time'].sleep=lambda x:None
g['sub_check'](); g['sub_check'](); a=len(A_); an[0]={'ok':0}; g['SUBLT'][0]-=90000; g['sub_check'](); b=g['sub_port'](); an[0]={'ok':1}; g['sub_check'](); c=g['sub_port'](); g['time'].sleep=sl_; g.update(pv)
ok('port of the links: looked at once a day, closed = panel port, open again = back',(a,b,c)==(1,9000,2096),(a,b,c))
print('Nothing half done')
class PW:   # Linux accounts of the test
    U={}
    def getpwnam(n):
        if n not in PW.U: raise KeyError(n)
        return type('p',(),{'pw_uid':1500,'pw_gid':1500,'pw_name':n})
    def getpwuid(i): raise KeyError(i)
sv={k:g[k] for k in ('run','pwd','uload','uload_ro','usave','enforce','ssh_rules','xray_apply','collect','lread','checklogin','totp_check','ov_forget','ov_kill','hy_kick','uc_kick','uidof')}; DB=[[]]; RC={}; CL=[]
def rn(*a,**k):
    CL.append(a); rc=RC.get(a[0],0)
    if a[0]=='useradd' and not rc: PW.U[a[-1]]=1
    if a[0]=='userdel' and not rc: PW.U.pop(a[-1],None)
    return subprocess.CompletedProcess(a,rc,'','')
g['run']=rn; g['pwd']=PW; g['uload']=g['uload_ro']=lambda:json.loads(json.dumps(DB[0])); g['usave']=lambda u:DB.__setitem__(0,json.loads(json.dumps(u))); g['uidof']=lambda n:None
for k in ('ssh_rules','xray_apply','collect','ov_forget','ov_kill','hy_kick','uc_kick'): g[k]=lambda *a,**k_:None
g['enforce']=lambda *a:None; sl_=g['time'].sleep; g['time'].sleep=lambda x:None
def U_(a,d):
    try: g['uapi'](a,d); return ''
    except g['Err'] as e: return str(e)
A0={'name':'zed','kind':'ssh','pw':' p w ','days':30,'lim':0,'dev':2,'slim':5}
e=U_('add',dict(A0,slim=99999)); ok('a mistake while adding leaves no Linux account',e!='' and not PW.U and not DB[0],(e,PW.U))
e=U_('add',A0); b=json.dumps(DB[0]); CL.clear(); e2=U_('edit',{'name':'zed','pw':'new','days':5,'lim':0,'dev':2,'slim':99999}); ok('a mistake while editing changes nothing',e=='' and e2!='' and json.dumps(DB[0])==b and not any(c[0] in ('chpasswd','chage') for c in CL),(e,e2,CL))
g['PBANS'].clear(); g['PBANS']['zed|9.9.9.9']={'user':'zed','ip':'9.9.9.9','t':1,'until':0}; RC['userdel']=8; CL.clear(); U_('del',{'name':'zed'}); ok('an account that can not be deleted is closed',('chage','-E','0','zed') in CL and any(c[:2]==('usermod','-L') for c in CL)); ok('bans go with the deleted user',not any(k.startswith('zed|') for k in g['PBANS'])); RC.clear(); PW.U.clear()
S_=open(ROOT+'/install.sh').read(); i=S_.index('\ndef enforce():'); exec(S_[i:S_.index('\n# ------',i)],g); DB[0]=[dict(g['newu']('off1','x','never',0,'','',2,0),kind='ssh',en=False)]; RC['usermod']=1; g['enforce'](); a=DB[0][0].get('lk'); RC.clear(); g['enforce'](); ok('a lock that failed is tried again',not a and DB[0][0].get('lk') is True,(a,DB[0][0].get('lk'))); g['enforce']=lambda *a:None
DB[0]=[]; g['csv_import']({'csv':'name,type,password\ncsvp,ssh, a b \n'}); ok('spaces of a password survive a CSV import',DB[0] and DB[0][0]['pw']==' a b ',DB[0])
LG={'user':'me'}; g['lread']=lambda:dict(LG); g['checklogin']=lambda u,p_:p_=='right'; g['totp_check']=lambda *a:5; g['TFA_PEND']['t']='S'; g['AFAIL'][:]=[0,0]; W0=g['wjson']; g['wjson']=lambda f_,o,*a:LG.update(o)
def T_(*a):
    try: g['tfa_enable'](*a); return 'on'
    except g['Err'] as e: return 'no'
x=[T_('t','123456'),T_('t','123456','right')]; g['TFA_PEND']['t']='S2'; x.append(T_('t','123456','right')); g['wjson']=W0; ok('2FA needs the password, and can not be replaced while it is on',x==['no','on','no'] and LG['totp']=='S',x)
g['time'].sleep=sl_; g.update(sv)
print('Two at one time, limits, visitors')
sv={k:g[k] for k in ('run','uload_ro','bn_text','uc_adr_save','spy','ss_listeners','cfg_set','port_apply','ufw_close','ib_load','P','pedit_ok','swaps','mem','tg_call','FAM','xver','is_cf','sessions_full','rd')}
g['run']=lambda *a,**k:subprocess.CompletedProcess(a,0,"1: lo    inet 127.0.0.1/8 scope host lo\n2: eth0    inet 8.8.4.4/24 brd 8.8.4.255 scope global eth0\n2: eth0    inet 10.0.0.5/24 scope global eth0\n2: eth0    inet6 2a01:4f8::1/64 scope global \n2: eth0    inet6 2a01:4f8::abcd/64 scope global temporary dynamic \n2: eth0    inet6 fe80::1/64 scope link \n",'')
r0_=g['run']; g['run']=lambda *a,**k:subprocess.CompletedProcess(a,0,''.join('2: eth0    inet 8.8.%d.%d/24 scope global eth0\n'%(i//200,i%200+1) for i in range(60)),''); m_=[g['own_ips']() for _ in range(5)]; g['run']=r0_; os.remove(g['T']+'/own-ips'); ok('a server with many addresses: the list never changes by itself',len(m_[0])==40 and all(x==m_[0] for x in m_),m_[0][:3])
ok('only the public addresses of the server',g['own_ips']()==['2a01:4f8::1','8.8.4.4'],g['own_ips']())
g['run']=lambda *a,**k:subprocess.CompletedProcess(a,1,'',''); ok('they stay when the network is away for a moment',g['own_ips']()==['2a01:4f8::1','8.8.4.4']); os.remove(g['T']+'/own-ips')
import threading as th_
F_=W+'/two.json'; bad=[]; O_=[{'k':'a'*60000},{'k':'b'*200}]
def wr(o):
    for _ in range(60):
        try: g['wjson'](F_,o)
        except Exception as e: bad.append(repr(e))
def rdr():
    for _ in range(400):
        try: json.loads(open(F_).read())
        except FileNotFoundError: pass
        except ValueError as e: bad.append(str(e))
L_=[th_.Thread(target=wr,args=(O_[i%2],)) for i in range(4)]+[th_.Thread(target=rdr)]; [x.start() for x in L_]; [x.join() for x in L_]
ok('two savers at one time do not break the settings',not bad and not [f for f in os.listdir(W) if f.startswith('two.json.')],bad[:2])
CL=[]; g['run']=lambda *a,**k:(CL.append(a),subprocess.CompletedProcess(a,1 if '-C' in a else 0,'',''))[1]; g['FAM']=['iptables']; g['ib_load']=lambda:[{'port':9443,'proto':'vless','net':'ws','on':True},{'port':9555,'proto':'vless','net':'kcp','on':True}]; ibo=g['ib_ok']; g['ib_ok']=lambda x:True; g['BANS'].clear(); g['BANS']['9.9.9.9']=time.time()+60; g['is_cf']=lambda ip:False; w_=g['shutil'].which; g['shutil'].which=lambda x:'/x'; g['bans_apply'](True); g['BANS'].clear(); g['shutil'].which=w_; g['ib_ok']=ibo
c=[' '.join(a) for a in CL if '9.9.9.9' in a]; ok('the one minute ban covers UDP inbounds, and only those',any('-p udp' in x and x.count('9555') and '9443' not in x for x in c) and any('-p tcp' in x for x in c),c)
g['sessions_full']=lambda:{'a':[(0,os.getpid())]}; g['SPID'].clear(); g['SPID'].update(a={999999:'1.1.1.1'},gone={5:'2.2.2.2'}); g['run']=lambda *a,**k:subprocess.CompletedProcess(a,0,'',''); g['ssh_ips'](); ok('numbers of closed SSH sessions are forgotten',list(g['SPID'])==['a'] and list(g['SPID']['a'])==[os.getpid()],g['SPID'])
UD=dict(g['newu']('dv','pp','never',0,'','',2,0),kind='hy2'); g['uload_ro']=lambda:[UD]; g['bn_text']=lambda:''; g['uc_adr_save']=g['spy']=lambda *a,**k:None
def hy(ip): return g['hy_auth']({'auth':'dv:pp','addr':ip+':5'})['ok']
def uc(ip):
    g['uc_parse']=lambda raw:[('dv','pp')]; return g['uc_auth_']({'payload':'','addr':ip+':5'})['ok']
def rs(**k):
    for q_ in ('HYON','HYIPS','HYTRF','UCIPS','UCTRF','UCTAKE','HYCOOL','HYOVER','UCSEEN','UCADR'): g[q_].clear()
    n_=time.time()
    for a,v in k.items(): g[a]['dv']=v(n_)
g['HYIPF']=W+'/hyips.json'; up_=g['uc_parse']; R_=[]
rs(HYON=lambda n:1,HYIPS=lambda n:{'1.1.1.1':n},HYTRF=lambda n:n,UCIPS=lambda n:{'2.2.2.2':n},UCTRF=lambda n:n); R_+=[hy('3.3.3.3'),uc('3.3.3.3'),uc('1.1.1.1'),hy('2.2.2.2')]   # both places taken: no third phone; the same phone may change the app
rs(HYON=lambda n:1,HYIPS=lambda n:{'1.1.1.1':n},HYTRF=lambda n:n-20,UCIPS=lambda n:{'2.2.2.2':n},UCTRF=lambda n:n); R_+=[hy('3.3.3.3')]   # phone changed network, its old session is silent
rs(HYON=lambda n:1,HYIPS=lambda n:{'1.1.1.1':n},HYTRF=lambda n:n); R_+=[uc('2.2.2.2'),hy('5.5.5.5')]
g['uc_parse']=up_; ok('Hysteria2 and UDP Custom share one device limit, a phone that moves is let in',R_[:2]==[False,False] and R_[2:6]==[True,True,True,True],R_); rs()
hs=http.server.ThreadingHTTPServer if 0 else g['FakeS'](('127.0.0.1',0),g['FakeH']); hs.ALL=3; th_.Thread(target=hs.serve_forever,daemon=True).start(); A_=hs.server_address; cs=[socket.create_connection(A_) for _ in range(3)]; time.sleep(.3); x=socket.create_connection(A_); x.settimeout(3)
try: x.sendall(b'GET / HTTP/1.0\r\n\r\n'); b=x.recv(9)
except OSError: b=b''
[c.close() for c in cs]; time.sleep(.5); y=socket.create_connection(A_); y.settimeout(3); y.sendall(b'GET /x HTTP/1.0\r\n\r\n'); b2=y.recv(12); hs.shutdown(); ok('silent visitors of the website have a limit and give their places back',b==b'' and b2.startswith(b'HTTP/1.1 404') and g['FakeH'].timeout==20,(b,b2))
CH_=[]; g['cfg_set']=lambda k,v:CH_.append((k,v)); g['port_apply']=g['ufw_close']=lambda *a:None; g['ib_load']=lambda:[]; g['pedit_ok']=lambda k:True; g['P']=lambda k,d=0:{'PANEL_PORT':2000,'SSH_PORT':22}.get(k,d); g['ss_listeners']=sv['ss_listeners'] if 0 else (lambda lo=False:{('tcp',5000):'mine'} if lo else {})
def PS(p_):
    try: g['port_set']({'key':'PANEL_PORT','port':p_},False); return 1
    except g['Err']: return 0
ok('the panel can not move to a port that is taken on the inside',[PS(x) for x in (10086,10087,10089,5000,5001)]==[0,0,0,0,1] and CH_==[('PANEL_PORT',5001)],CH_)
g['P']=sv['P']; xl=g['xlatest']; g['xver']=lambda:'v1'; n_=[]; g['xlatest']=lambda:(n_.append(1),time.sleep(.4),'v1')[2]; ma=g['XUP']; ma['run']=0; er=[]
def xu():
    try: g['xupdate']()
    except g['Err'] as e: er.append(str(e))
L_=[th_.Thread(target=xu) for _ in range(5)]; [x.start() for x in L_]; [x.join() for x in L_]; g['xlatest']=xl; ok('only one Xray update at a time',len(n_)==1 and len(er)==4 and not ma['run'],(n_,er))
CL.clear(); g['run']=lambda *a,**k:(CL.append(a),subprocess.CompletedProcess(a,1,'','x'))[1]; g['swaps']=lambda:[['/swapfile','file','2000000','1500000','-2']]; g['mem']=lambda:{'MemAvailable':300*2**20}; e=[]
for gb in (0,1):
    try: g['swap_set']({'gb':gb})
    except g['Err'] as x: e.append(str(x)[:12])
ok('swap in use stays when the memory is full',e==['The swap is ']*2 and not CL,(e,CL))
g['tg_call']=lambda *a:{'result':[{'message':{'chat':{'id':5,'first_name':'Ali','username':'al'}}}]}; ok('Find my ID says whose chat it is',g['tg_findchat']({'tgtoken':'123456789:'+'A'*35})=={'chat':'5','name':'Ali @al'})
c_=g['sub_user'](UD['sub']); c_['pw']='zz'; ok('a subscription link gives a copy of the user',UD['pw']=='pp' and g['sub_user']('0'*32) is None); g.update(sv)
print('Short sessions, many visitors, backups')
sv={k:g[k] for k in ('ov_on','ovi','ov_clients','OVDONE','OVD','ss_listeners','uload_ro','ufw_allow','ib_load')}
g['OVDONE']=W+'/done'; g['OVD']=W; open(W+'/i1.sock','w').close(); g['ov_on']=lambda:True; g['ovi']=lambda:[('i1',1,'n',1)]; now=int(time.time()); CLN=[[]]; g['ov_clients']=lambda n:CLN[0]
C=lambda cid,pt,rx,tx,t=now+5:{'name':'ou','ip':'1.1.1.1','rp':pt,'rx':rx,'tx':tx,'since':t,'cid':cid,'inst':'i1','vip':''}
def bye(pt,rx,tx,t=now+5):
    f=W+'/bye.sh'; open(f,'w').write(g['OVBYE'].replace('/run/rexui-ov-done',W+'/done')); r=subprocess.run(['sh',f],env={'common_name':'ou','time_unix':str(t),'trusted_port':pt,'bytes_received':str(rx),'bytes_sent':str(tx)}); assert r.returncode==0
def tot(): v=g['OVPEND'].get('ou',{}); return (v.get('up',0),v.get('down',0))
for k in ('OVPREV','OVPEND','OVGONE','OVINIT','OVON'): g[k].clear()
CLN[0]=[C('9','50',1000,1000,now-900)]; g['ov_poll'](); a_=tot()                 # older than the panel: only from now on
bye('50',1500,1600,now-900); bye('60',10,20,now-800); CLN[0]=[]; g['ov_poll'](); b_=tot()   # its last numbers; one that nobody knows
bye('51',300,400); g['ov_poll'](); c_=tot()                                        # began and ended between two looks
CLN[0]=[C('10','52',100,100)]; g['ov_poll'](); CLN[0]=[]; g['ov_poll'](); d_=tot(); bye('52',150,170); g['ov_poll'](); e_=tot()   # the list was first, the last numbers came later
CLN[0]=[C('11','53',100,100)]; g['ov_poll'](); CLN[0]=[]; g['ov_poll'](); CLN[0]=[C('11','53',130,130)]; g['ov_poll'](); f_=tot()   # OpenVPN did not answer once: nothing counts twice
ok('short OpenVPN sessions count, nothing counts twice',(a_,b_,c_,d_,e_,f_)==((0,0),(500,600),(800,1000),(900,1100),(950,1170),(1080,1300)) and not os.path.exists(W+'/done'),(a_,b_,c_,d_,e_,f_))
g['ss_listeners']=lambda lo=False:{('tcp',3306):'mysqld',('tcp',9001):'xray'}; ok('a backup never opens the port of another program',[g['foreign'](x) for x in (3306,9001,9002)]==[True,False,False])
P8=type('H8',(g['BaseHTTPRequestHandler'],),{'do_GET':lambda s_:(s_.send_response(200),s_.end_headers()),'log_message':lambda *a:None,'timeout':5})
K8=type('K8',(g['CapS'],),{}); K8.get_request=lambda s_:(lambda c:(c[0],(AD[0],1)))(s_.socket.accept()); K8.ONE=3; K8.ALL=6; AD=['5.5.5.5']
sv8=K8(('127.0.0.1',0),P8); g['threading'].Thread(target=sv8.serve_forever,daemon=True).start()
def hit():
    c=socket.create_connection(sv8.server_address); c.settimeout(3)
    try: c.sendall(b'GET / HTTP/1.0\r\n\r\n'); return c.recv(12)[:8]==b'HTTP/1.0'
    except OSError: return False
R_=[hit()]; h_=[socket.create_connection(sv8.server_address) for _ in range(3)]; time.sleep(.3); R_.append(hit()); AD[0]='6.6.6.6'; R_.append(hit()); [c.close() for c in h_]; time.sleep(.4); AD[0]='5.5.5.5'; R_.append(hit()); time.sleep(.2)
ok('one address can not take all places of the panel, others go on, places come back',R_==[True,False,True,True] and sv8.ct==0 and not sv8.cn,(R_,sv8.ct)); sv8.shutdown()
g['GEO'].clear(); g['GEO']['1.2.3.4']={'city':'Lahore','country':'Pakistan','isp':'PTCL'}; x=g['ai_noip'](True)('ali: 1.2.3.4, Lahore, Pakistan (PTCL) and 2a01:4f8::1, version 2.1.24, 10:30:15'); y=g['ai_noip']()('Lahore 9.9.9.9'); g['GEO'].clear()
ok('addresses and places stay out of what the AI gets',x=='ali: (IP), (place), (place) ((place)) and (IP), version 2.1.24, 10:30:15' and y=='Lahore (IP)',(x,y)); g.update(sv)
O_c={'inbounds':[{'tag':'a','protocol':'vless','port':1,'settings':{'clients':[{'email':'x'}]}},{'tag':'m','protocol':'mixed','port':2,'settings':{'accounts':[{'user':'x'}]}}],'routing':{'rules':[]}}
N_c=json.loads(json.dumps(O_c)); N_c['inbounds'][1]['settings']['accounts'].append({'user':'y'}); W_c=json.loads(json.dumps(N_c)); W_c['inbounds'][1]['port']=3; CX=[]; sv={k:g[k] for k in ('run','XD','XCUR','bans_apply')}; g['XD']=W; g['XCUR']=[O_c,'h']; g['bans_apply']=lambda *a:None
g['run']=lambda *a,**k:(CX.append(a),subprocess.CompletedProcess(a,BADX if a[1:3]==('api','adi') else 0,'',''))[1]
BADX=0; a_=g['xray_live'](O_c,N_c,'h'); c_=[x[2] for x in CX if x[1]=='api']; BADX=1; b_=g['xray_live'](O_c,N_c,'h'); d_=g['xray_live'](O_c,W_c,'h'); ok('a user of a Mixed inbound changes without a restart of Xray',a_ is True and c_==['rmi','adi'] and b_ is False and d_ is False,(a_,c_,b_,d_)); g.update(sv)
print('Zero address, bans, codes')
g['hy_secret']=lambda k:'x'; g['own_ips']=lambda:[]; A_=g['hy_conf'](); B_=g['uc_acl'](); ok('0.0.0.0 and :: do not lead inside',all(x in A_ for x in ('reject(0.0.0.0/8)','reject(::/128)','reject(127.0.0.0/8)')) and all(x in B_ for x in ('block cidr 0.0.0.0/8','block cidr ::/128')) and B_.index('direct cidr 127.0.0.1/32')<B_.index('block cidr'))
sv={k:g[k] for k in ('ss_listeners','hy_kick','uc_cut','uload_ro','pbans_now','ssh_ips','bn_text','uc_adr_save','spy','uc_parse','xray_apply','LOGIN','ACTF')}; w_=g['shutil'].which; g['shutil'].which=lambda x:'/x'
g['ss_listeners']=lambda lo=False:{('tcp',2049):'?',('tcp',9001):'xray'}; ok('a port of the kernel (NFS) is not opened by a backup',[g['foreign'](x) for x in (2049,9001,9002)]==[True,False,False]); g['shutil'].which=w_
g['pbans_now']=lambda:{'dv':['1.1.1.1']}; g['uload_ro']=lambda:[UD]; g['bn_text']=lambda:''; g['uc_adr_save']=g['spy']=g['ssh_ips']=g['xray_apply']=lambda *a,**k:None; rs(); KK=[]; g['hy_kick']=lambda *a:KK.append(('hy',)+a); g['uc_cut']=lambda *a:KK.append(('uc',)+a)
x=[hy('1.1.1.1'),uc('1.1.1.1'),hy('2.2.2.2'),uc('2.2.2.2')]; KK.clear(); rs(HYIPS=lambda n:{'1.1.1.1':n,'2.2.2.2':n},UCIPS=lambda n:{'1.1.1.1':n,'2.2.2.2':n}); g['pbans_enforce'](); k1=list(KK); g['pbans_enforce']()
ok('an IP ban holds for Hysteria2 and UDP Custom, others stay',x==[False,False,True,True] and k1==[('hy','dv'),('uc','dv','1.1.1.1')] and KK==k1 and list(g['UCIPS']['dv'])==['2.2.2.2'],(x,k1,KK)); rs()
g['LOGIN']=W+'/lg.json'; SEC='JBSWY3DPEHPK3PXP'; g['wjson'](g['LOGIN'],{'user':'a','totp':SEC}); g['AFAIL'][:]=[0,0]; cd=g['totp_at'](SEC,int(time.time()/30)); R_=[]
def use(off):
    try: (g['tfa_disable'](cd) if off else g['tfa_need']({'code':cd})); R_.append(1)
    except g['Err']: R_.append(0)
import threading as th9; T9=[th9.Thread(target=use,args=(False,)) for _ in range(4)]; [z.start() for z in T9]; [z.join() for z in T9]; use(True); ok('one code works once, also for many requests at the same moment',sum(R_)==1 and g['lread']().get('totp')==SEC,R_); g['AFAIL'][:]=[0,0]
g['ACTF']=W+'/ac.json'; g['wjson'](g['ACTF'],[{'a':'Deleted user karim'},{'a':'Renamed user oldy to dv'}]); x=g['ai_mask']()[0]('karim and oldy and dv'); y=g['ai_noip']()('2001::1, ::1 at 10:30:15 (2a01:4f8:1:2:3:4:5:6) x::y 1.2.3.4. ok: yes'); ok('deleted users and short IPv6 are hidden too',not re.search('karim|oldy|dv',x) and y=='(IP), (IP) at 10:30:15 ((IP)) x::y (IP). ok: yes',(x,y)); g.update(sv)
print('Bans at the login, patience')
d9=W+'/ovt'; os.makedirs(d9); open(d9+'/allow','w').write('ann 77\nbob 88\n'); open(d9+'/ban','w').write('ann 9.9.9.9\n'); open(d9+'/c.sh','w').write(g['OVCONNECT'].replace(g['OVD'],d9))
def cn9(n,sr,ip,v6=''): return subprocess.run(['sh',d9+'/c.sh'],env=dict({'PATH':os.environ['PATH'],'common_name':n,'tls_serial_0':sr},**({'trusted_ip6':v6} if v6 else {'trusted_ip':ip}))).returncode
x=[cn9('ann','77','9.9.9.9'),cn9('ann','77','9.9.9.8'),cn9('bob','88','9.9.9.9'),cn9('bob','77','1.1.1.1')]; os.remove(d9+'/ban'); x.append(cn9('ann','77','9.9.9.9')); open(d9+'/ban','w').write('ann 2001:db8::1\n'); x.append(cn9('ann','77','','2001:db8::1')); ok('OpenVPN refuses a banned address of that user only',[bool(y) for y in x]==[True,False,False,True,False,True],x)
sv={k:g[k] for k in ('services','listening','ov_on','run','activity','tg_send','log')}; RR=[]; cl9=[10**6]; T0_=g['time'].time
g['services']=lambda:[{'st':SX[0],'unit':'xray'}]; g['listening']=lambda *a:set(); g['ov_on']=lambda:False; g['activity']=g['tg_send']=g['log']=lambda *a:None; g['run']=lambda *a,**k:(RR.append(cl9[0]) if a[1]=='restart' else None,subprocess.CompletedProcess(a,0,'enabled',''))[1]
class TM:
    def __getattr__(s,k): return getattr(time,k)
    def time(s): return cl9[0]
tm_=g['time']; g['time']=TM()
def day(st_,h):
    SX[0]=st_; RR.clear(); g['WDOG'].clear()
    for _ in range(h*60): cl9[0]+=60; g['watchdog']()
    return len(RR)
SX=['']; a_=day('IDLE',24); b_=day('FAILED',24); g['time']=tm_; ok('a restart that does not help is not repeated all day, a stopped service is still helped',3<=a_<=4 and b_>100,(a_,b_)); g.update(sv)
print('Ports, kicks and names')
sv={k:g[k] for k in ('run','ib_load','xray_ports','P','sload','is_cf','FAM','DBLK','DBLKW','uload_ro','hy_kick','pbans_enforce','XD','XHASH','XPEND','collect','PBANF','shared','WSMAP')}; UF=[]
g['run']=lambda *a,**k:(UF.append(a),subprocess.CompletedProcess(a,1 if '-C' in a else 0,'',''))[1]
g['ib_load']=lambda:[{'port':20002,'on':True},{'port':20005,'on':False}]; I9=lambda p,on=True,**k:dict({'port':p,'on':on,'proto':'vless','net':'ws'},**k); sl_=g['sload']; g['sload']=lambda:dict(sl_(),rports={'x.com:443':8445})
g['ib_closed']([I9(20001),I9(20002),I9(20005),I9(20006,False),I9(443),I9(8445),I9(20021,proto='shadowsocks'),I9(2083)]); c=[a[-1] for a in UF if a[:3]==('ufw','delete','allow')]
ok('only ports that nothing of ReXUI uses are closed',c==['20001/tcp','20005/tcp','20021/tcp','20021/udp'],c)
UF.clear(); g['ib_load']=lambda:[]; g['FAM']=['iptables']; g['xray_ports']=lambda:[1]; g['WSMAP']=W+'/wsk'; g['DBLK'].clear(); g['BANS'].clear(); g['IPSEEN'].clear(); g['IPSEEN']['dn']={'127.11.0.1':[1,time.time()]}; w_=g['shutil'].which; g['shutil'].which=lambda x:'/x' if x=='iptables' else None; g['kick_ip']('dn','127.11.0.1'); g['shutil'].which=w_
c=[' '.join(a) for a in UF if '127.11.0.1' in a]; ok('a phone on the DNS tunnel can be disconnected',len(c)==1 and '--dport %d'%g['DNSUP'] in c[0] and open(W+'/wsk/dnsblock').read()=='127.11.0.1' and not g['BANS'],c); g['DBLK'].clear()
HK=[]; g['hy_kick']=lambda *a:HK.append(a); g['pbans_enforce']=lambda:None; g['PBANF']=W+'/pb9'; g['uload_ro']=lambda:[{'name':'h9','kind':'hy2'},{'name':'s9','kind':'ssh'}]; g['ban_ip']('h9','8.8.4.4',1); g['ban_ip']('s9','8.8.4.4',1); ok('a new ban ends a Hysteria2 session however old it is',HK==[('h9',)],HK); [g['PBANS'].pop(k,None) for k in list(g['PBANS'])]
g['XD']=W; g['XHASH']=['H1']; g['XPEND']=[True]; g['collect']=lambda *a,**k:None; UF.clear(); g['time'].sleep,sl9=(lambda x:None),g['time'].sleep; g['xray_restart_later'](1); g['time'].sleep=sl9; ok('Xray settings count as active only after the restart',open(W+'/.applied').read()=='H1' and ('systemctl','restart','xray') in UF and g['XPEND']==[False])
g['gone_name']('oldname'); ok('gone names are kept over a restart','oldname' in open(g['GONEF']).read().split()); g.update(sv)
b9=[]; PW.U.clear(); g['run'],r9=(lambda *a,**k:(b9.append(a),PW.U.update({a[-1]:1}) if a[0]=='useradd' else None,subprocess.CompletedProcess(a,0,'',''))[2]),g['run']; p9=g['pwd']; g['pwd']=PW; L9=[]; g['mkuser'](L9,'hh1','pw','never',kind='hy2'); g['mkuser'](L9,'ss1','pw','never',kind='ssh'); g['run'],g['pwd']=r9,p9
ok('a new account is closed until the guard rules are there',('usermod','-L','hh1') in b9 and ('usermod','-L','ss1') in b9 and [x.get('lk') for x in L9]==[True,True],b9)
print('Keys, speed and two apps')
k1=g['uxwg']('kk') if False else None; g['wjson'](g['T']+'/xwg.json',{'kk':{'k':'a','p':'b','ip':'1'},'mm':{'k':'c','p':'d','ip':'2'}}); g['uxwg_move']('kk','nn'); g['uxwg_move']('mm'); g['uxwg_move']('zz'); ok('WireGuard keys go with the user, and away with him',json.load(open(g['T']+'/xwg.json'))=={'nn':{'k':'a','p':'b','ip':'1'}})
sv={k:g[k] for k in ('hy_kick','spd_list','spd_clear','uload_ro','bn_text','spy','uc_adr_save','pbanned')}; w_=g['shutil'].which; now=time.time()
HK=[]; g['hy_kick']=lambda *a:HK.append(a); g['uload_ro']=lambda:[UD]; g['bn_text']=lambda:''; g['spy']=g['uc_adr_save']=lambda *a,**k:None; tm_=g['time']; cl9=[now]
class TM2:
    def __getattr__(s,k): return getattr(time,k)
    def time(s): return cl9[0]
def two(a_,b_,secs=80):
    rs(); HK.clear(); g['time']=TM2(); cl9[0]=now; g['HYIPS']['dv']={'1.1.1.1':now}
    for _ in range(secs//10):
        cl9[0]+=10; g['HYON']['dv']=1; g['UCIPS']['dv']={'2.2.2.2':cl9[0]}
        if a_: g['HYTRF']['dv']=cl9[0]
        if b_: g['UCTRF']['dv']=cl9[0]
        g['hy_enforce']([UD])
    g['time']=tm_; return len(HK)
D0=UD['dev']; UD['dev']=1; x=[two(1,1),two(0,1),two(1,0)]; UD['dev']=2; x.append(two(1,1)); UD['dev']=D0; ok('two phones on two apps are found also later, one phone that moves is not touched',x[0]>=1 and x[1:]==[0,0,0],x)
rs(); g['spd_list']=lambda:[]; g['spd_clear']=lambda:None; g['shutil'].which=lambda z:'/x'; g['HYON'].update(on1=1); g['HYIPS'].update(on1={'1.1.1.1':now-90000},off1={'1.1.1.1':now-90000}); 
try: g['spd_apply']()
except Exception as e: print(repr(e))
g['shutil'].which=w_; ok('the speed limit stays on a Hysteria2 connection of many hours',g['HYIPS'].get('on1')=={'1.1.1.1':now-90000} and not g['HYIPS'].get('off1'),g['HYIPS']); rs(); hy('7.7.7.7'); ok('addresses are kept for a restart of the panel','7.7.7.7' in json.load(open(W+'/hyips.json')).get('dv',{})); g.update(sv)
bk9=next(b for p_,_,b in docs if p_.endswith('book.txt')); L9=bk9.split('\n'); g['BOOKF']=W+'/bk.txt'; open(W+'/bk.txt','w',encoding='utf8').write(bk9); g['BOOKV'][0]=None; ok('the book of the assistant is complete and has a version',g['bookv']()>=1 and len([x for x in L9[1:] if x])>=53 and all(len(x.split(' ¦ '))==9 and all(y.strip() for y in x.split(' ¦ ')) for x in L9[1:] if x),len(L9))
hd9=S.encode()[:24576].decode('utf8','ignore'); n9=re.search(r"<<'RXNEWS'[^\n]*\n(.*?)\nRXNEWS\n",hd9,re.S); c9={}
for l in n9[1].splitlines(): f9=l.split(' ¦ '); c9.setdefault(f9[0],[]).append(len(f9))
t9=re.findall(r'^# Support group: (https://t\.me/[A-Za-z0-9_+/-]{3,60})$',hd9,re.M); ok('the support group: one link, the same in the header and in the panel, and the button has a handler',len(t9)==1 and "'tg':'%s'"%t9[0] in S and len(re.findall('data-rep(?: title="[^"]*")?>',S))==2 and S.count("closest('[data-rep]'")==1,t9)
ok('the changes for the panel are at the top, the same number in every language',set(c9)=={'en','fa','ru','zh','ar'} and len({tuple(v) for v in c9.values()})==1 and set(c9['en'])=={3},c9)
def free9(): z=socket.socket(); z.bind(('127.0.0.1',0)); return z,z.getsockname()[1]
z1,m9=free9(); z1.close(); xs=socket.socket(); xs.bind(('127.0.0.1',0)); xs.listen(5); hs9=socket.socket(); hs9.bind(('127.0.0.1',0)); hs9.listen(5); z2,w9=free9(); z2.close()
open(W+'/ws9.py','w').write(ws.replace("MAPD='/run/rexui-ws'","MAPD='%s'"%md).replace('DMUX=10812',"DMUX=%d"%m9).replace("DXR=('127.0.0.1',10809)","DXR=('127.0.0.1',%d)"%xs.getsockname()[1])); p9=subprocess.Popen([sys.executable,W+'/ws9.py',str(w9),str(hs9.getsockname()[1])],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); wait(1.2)
import select as sl9; c9_=socket.create_connection(('127.0.0.1',m9)); c9_.sendall(b'RXD1\x01\x02\x03\x04'); wait(3); c9_.sendall(b'\x00hello'); rd9=sl9.select([xs,hs9],[],[],4)[0]; g9=xs.accept()[0].recv(20) if xs in rd9 else b''; c9_.close(); p9.kill(); ok('V2Ray on a slow DNS line is not taken for SSH',g9==b'\x00hello' and hs9 not in rd9,g9)
# a new UUID also gives a new WireGuard key and cuts off who is in; Cancel keeps the alerts; the notes are named and hold no passwords; the support link is only in the signed file
i9=S.index("elif a=='newuuid'"); ok('new UUID: the WireGuard key goes too, and open connections are cut',all(x in S[i9:i9+400] for x in ('uxwg_move(n)','xcut(n)')))
g['IPSEEN'].clear(); g['BANS'].clear(); g['IPSEEN']['cutme']={'8.8.4.4':[1,time.time()],'127.10.0.1':[1,time.time()],'8.8.4.5':[1,time.time()]}; g['DIRIP'][('cutme','8.8.4.4')]=time.time(); g['CDNIP'][('cutme','8.8.4.5')]=time.time()
_ba,_dw=g['bans_apply'],g['dblk_write']; g['bans_apply']=g['dblk_write']=lambda *a:None; g['xcut']('cutme'); g['bans_apply'],g['dblk_write']=_ba,_dw
ok('xcut: his addresses stay out for a minute',g['BANS'].get('8.8.4.4',0)>time.time()+50 and g['DBLK'].get('127.10.0.1',0)>time.time()+50 and 'cutme' not in g['IPSEEN']); ok('an address that is only in the header never gets into the firewall, only a rule for this user','8.8.4.5' not in g['BANS'] and ('cutme','8.8.4.5') in g['CDNB'] and ('cutme','8.8.4.4') not in g['CDNB'],(g['BANS'],g['CDNB'])); g['gone_name']('cutme'); ok('a deleted user takes his blocks with him',not g['CDNB'] and not g['CDNIP'] and not g['DIRIP']); g['BANS'].clear(); g['DBLK'].clear()
ok('notes from a backup: no passwords',bool(g['MEMOBAD'].search('password: abc123')) and not g['MEMOBAD'].search('Ahmed pays on Friday') and "'memo':'notes of Rex Assistant'" in S)
_s=g['sload'](); _n=g['wjson']
def tg9(use):
    s_=g['sload'](); s_.update(tgtoken='1234567:'+'A'*35,tgchat='111',health=True,report=True,rhour=9,tgbackup=True); g['wjson'](g['SETF'],s_,0o600); o=json.loads(json.dumps(g['backup_obj']())); o['settings'].update(tgtoken='7654321:'+'B'*35,tgchat='222',health=False,report=False,rhour=3,tgbackup=False); o['usetg']=use; o['ways']=True
    try: g['restore'](o)
    except Exception as e: return repr(e)
    z=g['sload'](); return z['tgchat'],z['health'],z['report'],z['rhour'],z['tgbackup']
r9=tg9(False); ok('restore, Cancel: Telegram and alerts stay as they are',r9==('111',True,True,9,True),r9); r9=tg9(True); ok('restore, OK: they come from the backup',r9==('222',False,False,3,False),r9); g['wjson'](g['SETF'],_s,0o600)
ok('the support link is not read from the internet',"RXUP['tg']=" not in S)
# OpenVPN in SSL / WebSocket: what is OpenVPN and what is not
wg=dict(__name__='x'); wsrc=next(b for p_,_,b in docs if 'ws-ssh.py' in p_).replace('asyncio.run(main())',''); av=sys.argv; sys.argv=['x','1','2','1194']; exec(compile(wsrc,'ws','exec'),wg); sys.argv=av
ov,pa=wg['isov'],wg['OVP'].match
ok('the first packet of OpenVPN is known, SSH / VLESS / TLS / payloads are not',ov(bytes.fromhex('003638')+b'x'*53) and ov(bytes.fromhex('005650')) and not any(map(ov,(b'SSH-2.0-x',b'GET / HTTP/1.1',b'\x16\x03\x01',b'\x00'*3,b'\x00',b'',b'\r\n\r\n'))))
ok('only the path /ovpn goes to OpenVPN',all(map(pa,(b'GET /ovpn HTTP/1.1',b'GET /ovpn?x=1 HTTP',b'GET ws://a.b/ovpn HTTP/1.1'))) and not any(map(pa,(b'GET / HTTP/1.1',b'GET /ovpnx HTTP/1.1',b'GET /a/ovpn HTTP/1.1',b'CONNECT a:22 HTTP/1.1',b'GET http://x/ HTTP/1.1\r\nX: /ovpn '))))
# OpenVPN login: certificate or name + password
import hashlib as hl9
open(d9+'/pw','w').write('ann %s\n'%hl9.sha256(b'ann:s3cret %x').hexdigest()); open(d9+'/l.sh','w').write(g['OVLOGIN'].replace(g['OVD'],d9).replace('/run/rexui-ov-fail',d9+'/fail'))
def lg9(n,p):
    open(d9+'/up','w').write(n+'\n'+p+'\n'); return subprocess.run(['sh',d9+'/l.sh',d9+'/up'],env={'PATH':os.environ['PATH'],'untrusted_ip':'1.2.3.4'}).returncode
def co9(**e): return subprocess.run(['sh',d9+'/c.sh'],env=dict({'PATH':os.environ['PATH'],'trusted_ip':'1.1.1.1'},**e)).returncode
open(d9+'/c.sh','w').write(g['OVCONNECT'].replace(g['OVD'],d9)); x=[lg9('ann','s3cret %x'),lg9('ann','no'),lg9('bob','s3cret %x'),lg9('a;b','x'),lg9('','')]; ok('OpenVPN password: only the right one',x==[0,1,1,1,0],x)
x=[co9(username='ann',common_name=''),co9(username='bob',common_name=''),co9(username='',common_name='ann',tls_serial_0='77'),co9(username='',common_name='ann'),co9(username='',common_name=''),co9(common_name='bob',tls_serial_0='77')]; ok('OpenVPN: active password user, or a certificate that is on the list',[bool(y) for y in x]==[False,True,False,True,True,True],x)
for _ in range(20): lg9('ann','no')
ok('OpenVPN: 20 wrong passwords close the door for that name and address',lg9('ann','s3cret %x')==1)
for i in range(82): lg9('n%d'%i,'no')
ok('OpenVPN: many names from one address are stopped too',lg9('new','x')==1 and open(d9+'/fail').read().count('\n')==100 and lg9('zoe','x')==1 and open(d9+'/fail').read().count('\n')==100,open(d9+'/fail').read().count('\n'))
open(d9+'/fail','w').close(); P9=[subprocess.Popen(['sh',d9+'/l.sh',d9+'/up'],env={'PATH':os.environ['PATH'],'untrusted_ip':'5.5.5.5'}) for _ in range(60)]; [q.wait() for q in P9]
ok('OpenVPN: 60 logins at once can not pass the limit',open(d9+'/fail').read().count('\n')==20,open(d9+'/fail').read().count('\n'))
def lp9(n,p,ip='127.0.0.1'): open(d9+'/up','w').write(n+'\n'+p+'\n'); return subprocess.run(['sh',d9+'/l.sh',d9+'/up'],env={'PATH':os.environ['PATH'],'untrusted_ip' if '.' in ip else 'untrusted_ip6':ip}).returncode
open(d9+'/fail','w').close(); [lp9('made%d'%i,'x') for i in range(30)]; ok('OpenVPN: made-up names through the proxy do not fill the list',open(d9+'/fail').read()=='' and lp9('ann','s3cret %x')==0)
for i in range(22): lp9('ann','no','2001:db8:1:2:%x:1:2:3'%i)
ok('OpenVPN: another IPv6 address of the same network is no new try',open(d9+'/fail').read().count('\n')==20 and lp9('ann','s3cret %x','2001:db8:1:2:9:9:9:9')==1 and lp9('ann','s3cret %x','2001:db8:1:3:9:9:9:9')==0,open(d9+'/fail').read()[:200])
open(d9+'/fail','w').close()
for i in range(22): lp9('ann','no',['2001:db8:5:6::%x','2001:0DB8:5:06::%x','2001:db8:5:6:0:0:0:%x'][i%3]%(i+1))
ok('OpenVPN: a short written IPv6 address is the same network too',open(d9+'/fail').read().count('\n')==20 and lp9('ann','s3cret %x','2001:db8:5:6::ffff')==1 and lp9('ann','s3cret %x','2001:db8:77::1')==0,open(d9+'/fail').read()[:200])
open(d9+'/fail','w').close(); [lp9('ann','no','2001:db8:9:%x::1'%i) for i in range(64)]; ok('OpenVPN: many networks of one /48 stop too',open(d9+'/fail').read().count('\n')==60 and lp9('ann','s3cret %x','2001:db8:9:ffff::1')==1 and lp9('ann','s3cret %x','2001:db8:a::1')==0,open(d9+'/fail').read().count('\n'))
open(d9+'/fail','w').close(); [lp9('ann','no','::ffff:9.8.7.6') for i in range(21)]; ok('OpenVPN: an IPv4 address in IPv6 writing counts as IPv4',lp9('ann','s3cret %x','9.8.7.6')==1 and lp9('ann','s3cret %x','9.8.7.5')==0,open(d9+'/fail').read()[:90]); open(d9+'/fail','w').close()
H9={'k3m9abz2xq':1,'kX3v_9QbT2w':1,'Zq7-aLm0RtYw':1,'aB3dE5fG7hJ9':0,'nT-4xWq8_Lz2':1,'s3cret %x':0,'Password123':0,'AliRaza2024':0,'Ali_Raza@2024!':0,'1234567890123':0,'a1b2c3d4e5':0,'a2b3c4d5e6':0,'p4ssw0rd12':0,'raza1990abc7x':0,'P4ssw0rd!2x':0,'jo7hn7k2mm':1,'q1w2e3r4t5':0,'aB3dE5':0}
W9=lambda n,k:n+' '+hl9.sha256((n+':'+k).encode()).hexdigest()+(' +' if g['pw_random'](k,n) else '')+'\n'
x={k:g['pw_random'](k,'john' if k[0]=='j' else 'x') for k in H9}; ok('which passwords count as random',x==dict((k,bool(v)) for k,v in H9.items()),[k for k in H9 if x[k]!=bool(H9[k])]); ok('the name is in it',not g['pw_random']('k3john9zq2','john'))
open(d9+'/pw','w').write(''.join(W9('h%d'%i,k) for i,k in enumerate(H9))+W9('ann','s3cret %x'))
import time as tm9
F9=lambda n:open(d9+'/fail','w').write(''.join('h%d 127.0.0.1 %d\n'%(i,tm9.time()) for i in range(len(H9)) for _ in range(n)))
F9(19); x=[lp9('h%d'%i,k)==0 for i,k in enumerate(H9)]; ok('OpenVPN: everybody comes in below the limit',all(x),x)
F9(20); x=[lp9('h%d'%i,k)==0 for i,k in enumerate(H9)]; ok('OpenVPN: strangers can not lock out who has a random password, every other account stays protected',x==[bool(v) for v in H9.values()],dict(zip(H9,x)))
n9=open(d9+'/fail').read(); ok('OpenVPN: a wrong random-looking password stays outside',lp9('h0','kX3v_9QbT2z')==1 and lp9('h10','kX3v_9QbT2z')==1 and open(d9+'/fail').read()==n9)
ok('OpenVPN: the "+" is no part of a password',lp9('h0','k3m9abz2xq +')==1 and lp9('h0 +','k3m9abz2xq')==1)
open(d9+'/fail','w').close()
import fcntl; fl9=open(d9+'/fail.l','a'); fcntl.flock(fl9,fcntl.LOCK_EX); t9_=time.time(); x=lp9('ann','s3cret %x'); ok('OpenVPN: the right password waits for nobody',x==0 and time.time()-t9_<2,(x,time.time()-t9_)); fl9.close()
# 2.1.26
ok('the port of the form is text: it is made a number before 443 is checked',"x=dict(x,port=p)" in S and S.index('x=dict(x,port=p)')<S.index('hk_=ib_h(dict(x,proto=pr'))
L_=[g['pw_new'](k,'john') for k in (8,9) for _ in range(300)]; ok('passwords made by the panel always count as random',all(g['pw_random'](x,'john') and re.fullmatch(r'[\w-]{10,12}',x) for x in L_))
ok('the panel makes every short password with pw_new','secrets.token_urlsafe(6)' not in S and 'secrets.token_urlsafe(9)' not in S)
g['memo_load'].__globals__['MEMOF']=tempfile.mkdtemp()+'/m.json'
n_=lambda *a:[{'id':str(i),'t':1,'x':x} for i,x in enumerate(a)]; tx=lambda:sorted(x['x'] for x in g['memo_load']())
r1=g['memo_restore'](n_('one','two')); t1=tx(); r2=g['memo_restore'](n_('strange')); t2=tx(); r3=g['memo_restore'](n_('one','three')); t3=tx()
ok('notes of a backup: an empty server takes them, foreign ones do not mix, the own ones do',(r1,t1,r2,t2,r3,t3)==(True,['one','two'],False,['one','two'],True,['one','three','two']),(r1,t1,r2,t2,r3,t3))
n4=g['memo_restore'](n_('one','x1','x2','x3','x4')); ok('notes of a backup: one note in common by chance is not enough',n4 is False and len(tx())==3,tx())
m=g['LRE'].search('2026/12/29 01:00:00.1 from 9.8.7.6:5123 accepted tcp:a.b:443 [x >> direct] email: ann'); ok('log line: address, port and name',m and m.groups()==('9.8.7.6','5123','ann'),m and m.groups())
sv={k:g[k] for k in ('run','xray_ports','h_on')}; CM=[]; w_=g['shutil'].which; g['shutil'].which=lambda x:'/x'
OUT='0 0 [::ffff:1.1.1.1]:443 [::ffff:9.8.7.6]:5123\n\t cubic lastsnd:4 lastrcv:9000 lastack:3000\n0 0 1.1.1.1:443 9.8.7.6:77\n\t cubic lastsnd:4\n0 0 [2a01::1]:443 [2a01:5::7]:99\n\t cubic lastrcv:90000 lastack:90000\n'
def run_(*a,**k): CM.append(a); return g['sp'].CompletedProcess(a,0,'' if '-K' in a else OUT,'')
g['run']=run_; g['xray_ports']=lambda:[443]; g['h_on']=lambda:False
ok('open connections of the kernel are read',g['xc_socks']()=={('9.8.7.6',5123):3.0,('9.8.7.6',77):0,('2a01:5::7',99):90.0},g['xc_socks']())
t_=time.time(); g['XC'].update({'ann':{('9.8.7.6',5123):t_-500,('4.4.4.4',1):t_-500,('4.4.4.5',2):t_-2},'bob':{('9.8.7.6',77):t_-9}}); g['xc_look']()
ok('closed connections are forgotten, new ones stay',set(g['XC']['ann'])=={('9.8.7.6',5123),('4.4.4.5',2)} and round(t_-g['XLONG']['ann']['9.8.7.6'][1])==3,g['XC'])
CM.clear(); g['xc_cut']('ann'); ok('only the connections of this user are closed, not the ones of another user behind the same address','ann' not in {n for n,a in g['XC'].items() if a} and ('9.8.7.6',77) in g['XC']['bob'] and '9.8.7.6:5123' in CM[-1][-1] and ':77' not in CM[-1][-1],CM)
ok('and only on the V2Ray ports, never SSH or the panel',') and ( sport = :443 or sport = :10809 )' in CM[-1][-1],CM[-1][-1])
OS_=OUT; OUT='0 0 1.1.1.1:443 9.8.7.6:77 uid:0 ino:5 sk:a1 <->\n\t cubic lastrcv:4\n'; g['XC'].clear(); g['XCO'].clear(); g['XCI'].clear(); g['xc_add']('ann','9.8.7.6',77,t_); g['xc_look'](); x1=dict(g['XCI']); OUT=OUT.replace('sk:a1','sk:b2'); CM.clear(); g['xc_cut']('ann')
x2=[c for c in CM if '-K' in c]; g['xc_add']('ann','9.8.7.6',77,t_); g['xc_look'](); g['xc_cut']('ann'); ok('the same address and port, but another connection by now: it stays; his own one is closed',x1=={('9.8.7.6',77):'a1'} and not x2 and len([c for c in CM if '-K' in c])==1,(x1,x2)); OUT=OS_; g['XCI'].clear()
g['XC'].clear(); g['XCO'].clear(); g['xc_add']('ann','9.8.7.6',50,t_); g['xc_add']('bob','9.8.7.6',50,t_); ok('an address and port has one owner, the last one','bob' in g['XC'] and not g['XC']['ann'] and g['XCO'][('9.8.7.6',50)]=='bob')
g['xc_add']('bob','127.0.0.1',60,t_); q_=g['xc_socks']; g['xc_socks']=lambda:{('9.8.7.6',50):0,('127.0.0.1',60):0}; g['xc_look'](); g['xc_socks']=q_; ok('proxy and DNS connections are known, but no device',('127.0.0.1',60) in g['XC']['bob'] and set(g['XLONG']['bob'])=={'9.8.7.6'})
dx=tempfile.mkdtemp(); s_=(g['XCF'],g['XLOG'],g['XOFF'][0]); g['XCF']=dx+'/x.json'; g['XLOG']=dx+'/a.log'; ln='2026/12/29 01:00:00.1 from 9.8.7.6:%d accepted tcp:a.b:443 [x >> direct] email: %s\n'
open(g['XLOG'],'w').write(ln%(1,'old')); g['XOFF'][0]=os.path.getsize(g['XLOG']); g['XCW'][0]=0; g['xc_save'](); open(g['XLOG'],'a').write(ln%(50,'cat')+ln%(61,'dan')); g['XC'].clear(); g['XCO'].clear(); g['IPSEEN'].clear(); g['xc_load'](os.path.getsize(g['XLOG']))
ok('after a restart the open connections are known, with the new owner of a port, and nobody is online by it',g['XCO']=={('9.8.7.6',50):'cat',('127.0.0.1',60):'bob',('9.8.7.6',61):'dan'} and not g['IPSEEN'],(g['XCO'],g['IPSEEN']))
g['XCF'],g['XLOG'],g['XOFF'][0]=s_; g['XCO'].clear()
du=tempfile.mkdtemp(); s_=(g['XLOG'],g['XOFF'][0],g['xc_save']); g['xc_save']=lambda:None; g['XLOG']=du+'/a.log'; g['XOFF'][0]=0; g['XCW'][0]=0
open(g['XLOG'],'w').write(''.join('2026/12/29 01:00:00.1 from %s accepted tcp:a.b:443 [x >> direct] email: eve\n'%x for x in ('udp:5.5.5.1:99','5.5.5.2:0','5.5.5.3:88','tcp:5.5.5.4:77'))); g['xlog_read']()
x=[(('eve','5.5.5.%d'%i) in g['CDNIP'],g['direct']('eve','5.5.5.%d'%i),('eve','5.5.5.%d'%i) in g['UDPIP']) for i in (1,2,3,4)]; ok('only a TCP connection of its own counts as a real address, not UDP and not the header',x==[(True,False,True),(True,False,False),(False,True,False),(False,True,False)],x)
g['XLOG'],g['XOFF'][0],g['xc_save']=s_; [g[k].clear() for k in ('DIRIP','UDPIP','IPSEEN','XC','XCO')]
CB,CI=g['CDNB'],g['CDNIP']; CB.clear(); CI.clear(); t_=time.time(); CI.update({('ann','5.6.7.8'):t_,('ann','dead.beef'):t_,('ann','5.6.7.9'):t_-999}); CI.update({('bob','6.0.%d.%d'%(i//200,i%200)):t_ for i in range(80)})
x=(g['cdn_block']('ann','5.6.7.8',60),g['cdn_block']('ann','dead.beef',60),g['cdn_block']('ann','5.6.7.9',60)); [g['cdn_block'](*k,60) for k in list(CI) if k[0]=='bob']; R_=[y for y in g['pbans_xray_rules']() if y['user']==['ann']]
ok('behind the CDN: a rule for this user from this address, no made-up address, not without end',x==(True,False,False) and R_==[{'type':'field','user':['ann'],'source':['5.6.7.8'],'outboundTag':'block'}] and len(g['cdnb_now']()['bob'])==50,(x,R_))
g['ban_lift']({'ann'}); CB[('bob','6.0.0.1')]=1; ok('behind the CDN: enabled again = free, and the time runs out','ann' not in g['cdnb_now']() and '6.0.0.1' not in g['cdnb_now']()['bob']); CB.clear(); CI.clear()
def ucp(t0):
    sv_={k:g[k] for k in ('uc_on','uc_cuts','uc_rules','uc_adr_save','UCT0')}; ur=g['urllib'].request.urlopen
    class R_:
        def __enter__(s): return s
        def __exit__(s,*a): pass
        def read(s): return b''
    for k in ('uc_cuts','uc_rules','uc_adr_save'): g[k]=lambda *a:None
    g['uc_on']=lambda:True; g['UCT0']=t0; g['urllib'].request.urlopen=lambda *a,**k:R_(); g['UCST']['base']=True; g['UCADR'].clear(); g['UCADR'].update({'old':{('1.1.1.1',5):time.time()-9000},'new':{('1.1.1.2',5):time.time()-9}}); g['UCACT'].clear()
    try: g['uc_poll'](); return set(g['UCADR'])
    finally: g['urllib'].request.urlopen=ur; g.update(sv_); g['UCADR'].clear()
x=(ucp(time.time()-9000),ucp(time.time()-60)); ok('UDP Custom: an address that is silent for 2 hours is forgotten, but not right after a panel start',x==({'new'},{'new','old'}),x)
g['XC'].clear(); now=time.time(); LO=g['long_over']
def lo(X,lim,grp,wait=50):
    g['XLONG'].clear(); g['XLONG']['u']={k:[now-v,now-1] for k,v in X.items()}; g['XOVER'].clear(); a=LO('u',lim,grp,now); g['XOVER'].update({k:v-wait for k,v in g['XOVER'].items()}); return a,LO('u',lim,grp,now)
ok('long connections: a device too many is found after 45 seconds, the newest one',lo({'9.8.7.6':900,'5.5.5.5':100},1,{})==('','5.5.5.5'),lo({'9.8.7.6':900,'5.5.5.5':100},1,{}))
ok('long connections: not at once, not within the limit, not IPv4 + IPv6 of one phone, not two addresses of one network',lo({'9.8.7.6':900,'5.5.5.5':100},1,{},5)==('','') and lo({'9.8.7.6':900,'5.5.5.5':100},2,{})==('','') and lo({'9.8.7.6':900,'2a01:5::7':100},1,{})==('','') and lo({'9.8.7.6':900,'9.8.7.9':100},1,{})==('',''))
now=time.time(); _ba=g['bans_apply']; BA=[]; g['bans_apply']=lambda *a:BA.append(1); g['BANS'].clear(); g['BANBY'].clear()
g['ban_min']('5.5.5.5','ann',now); g['ban_min']('6.6.6.6','bob',now); g['BANS']['7.7.7.7']=now+120; g['ban_min']('7.7.7.7','ann',now); g['ban_lift']({'ann'})
ok('enabled again: the short block of this user ends, not the one of another user or of the device limit',set(g['BANS'])=={'6.6.6.6','7.7.7.7'} and g['BANS']['7.7.7.7']==now+120 and set(g['BANBY'])=={'6.6.6.6'} and BA==[1],(g['BANS'],g['BANBY']))
g['bans_apply']=_ba; g['BANS'].clear(); g['BANBY'].clear()
su={k:g[k] for k in ('uc_cut','ustate','hashy')}; UK=[]; g['uc_cut']=lambda n,ip=None:(UK.append(n),1)[1]; g['hashy']=lambda u:True; g['ustate']=lambda u,t=None:u['st']; g['UCCT'].clear()
uq=g['uc_cuts']; g['uc_cuts']=lambda:None; g['UCCUT'].update({('1.1.1.1',5):9e9,('1.1.1.2',5):9e9}); g['UCCUO'].update({('1.1.1.1',5):'ud',('1.1.1.2',5):'zz'})
for st_ in ('disabled','active','disabled'): g['UCON']['ud']=1; g['uc_enforce']([{'name':'ud','st':st_}])
g['uc_cuts']=uq; ok('UDP Custom: enabled again, his address is open at once, not the one of another user',set(g['UCCUT'])=={('1.1.1.2',5)},g['UCCUT']); g['UCCUT'].clear(); g['UCCUO'].clear()
ok('UDP Custom: disabled, enabled, disabled again: cut off at once both times',UK==['ud','ud'],UK); g['UCON'].clear(); g['UCCT'].clear()
for k,v in su.items(): g[k]=v
for k,v in sv.items(): g[k]=v
g['shutil'].which=w_; g['XLONG'].clear(); g['XOVER'].clear()
gp=S[S.index('function gpp()'):S.index('function onl()')]; o9=json.loads(S[S.index('\nwindow.RXI18N=')+15:].split('\n',1)[0].rstrip(';'))
tx=set(re.findall(r"'((?:[A-Z]|101 )[^'<>\[\]{}$]{8,})'",gp))-{x for x in re.findall(r"'(CONNECT [^']*)'",gp)}; tx|=set(re.findall(r'<p class="note"[^>]*>([^<$]{9,})</p>',gp))
ms=[(l,x) for l in o9 for x in tx-{'Cloudflare'} if x not in o9[l] and not any(re.fullmatch(re.escape(k).replace(r'\{\}','.*'),x) for k in o9[l] if '{}' in k)]; ok('payload guide: every text in every language',len(tx)>30 and not ms,(len(tx),ms[:6]))
print('Version 2.1.28')
q={'__name__':'panel'}; T7=W+'/etc7'; os.makedirs(T7+'/panel'); exec(compile(panel[:panel.index("if __name__=='__main__':")].replace("T='/etc/tunnel'","T='%s'"%T7),'panel.py','exec'),q)
q['run']=lambda *a,inp=None,t=40:(RQ.append((a,inp)),subprocess.CompletedProcess(a,0,'',''))[1]; RQ=[]; q['log']=lambda *a:None
q['usave']([dict(name='a1',uuid=U,kind='v2ray',exp='never',lim=0,up=0,down=0,ibs=[]),dict(name='w1',uuid=U,kind='wg',exp='never',lim=0,up=0,down=0)])
q['ib_freeze']([]); u7={u['name']:u for u in q['uload']()}; ok('a user from before the first inbound gets the first ones',u7['a1']['ibs'] is None and 'ibs' not in u7['w1'],u7)
q['ib_freeze']([{'id':'i1'}]); ok('and keeps exactly these later',[u.get('ibs') for u in q['uload']()][0]==['i1'])
q['ssh_collect']=q['xstats_in']=q['ov_poll']=q['hy_poll']=q['wg_poll']=q['uc_poll']=lambda *a:None; q['xstats']=lambda:{'a1':{'up':5,'down':7}}; q['ssh_ss_counts']=lambda:{}
DN=[]; EV=threading.Event(); EV2=threading.Event()
def h7():
    with q['XLOCK']: EV.set(); EV2.wait(5); q['collect'](True,wait=False); DN.append(1)
th=threading.Thread(target=h7,daemon=True); th.start(); EV.wait(5)
with q['UL']:
    EV2.set(); got=q['XLOCK'].acquire(timeout=5)
    if got: q['XLOCK'].release()
th.join(5); ok('no standstill when Xray restarts and a user is changed in the same second',got and DN==[1],(got,DN))
ok('nothing of the traffic is lost by it',sum(q['UACC']['a1'])==12,q['UACC']); q['collect'](True); ok('and it is written the next time',q['uload']()[0]['down']==14,q['uload']()[0])
IBL7=[]; th=threading.Thread(target=lambda:IBL7.append(q['ib_load']())); q['ib_save']([]); q['IBL'].acquire(); th.start(); th.join(3); q['IBL'].release(); ok('reading the inbounds waits for nobody',IBL7==[[]],IBL7)
q['h_on']=lambda:False; q['ss_listeners']=lambda *a:{}; b7=[dict(id='x1',name='W443',proto='vless',net='ws',sec='tls',port=443,on=True),dict(id='x2',name='W80',proto='vless',net='xhttp',sec='none',port=80,on=True)]
v7=q['ib_valid'](b7); ok('restore takes 443 / 80 inbounds while 443 mode is still off',len(v7[0])==2 and v7[1]==0,v7[1])
def e7(f):
    try: f(); return ''
    except q['Err'] as e: return str(e)
ok('making one by hand still needs 443 mode','443 mode' in e7(lambda:q['ib_check'](dict(b7[0]),[])))
for k in ('xray_apply','bans_apply','h_sync','ib_closed','ib_apply_change'): q[k]=lambda *a,**k:None
q['sub_olds']=lambda:[]; q['ib_save'](v7[0]); e_=e7(lambda:q['ib_api']('toggle',{'id':'x1'})); ok('an inbound that can not run can be turned off',not e_ and [x['on'] for x in q['ib_load']()]==[False,True],e_); ok('turning it on is still checked','443 mode' in e7(lambda:q['ib_api']('toggle',{'id':'x1'})))
fo={'proto':'vless','net':'ws','sec':'tls','port':443,'path':'','sni':'','host':'','tfo':True}; ok('TCP Fast Open works on the shared port 443',q['ib_h'](dict(fo)) is not None and q['ib_h'](dict(fo,port=20001)) is None)
q['h_ver']=lambda:(2,8); q['h_proutes']=lambda:[]; q['h_extra']=lambda:[]; q['ib_save']([dict(b7[0],tfo=True)]); c7=q['h_cfg'](); ok('and HAProxy opens 443 with it, 80 without',bool(re.search(r'bind \S+:443( v4v6)? tfo\n',c7)) and not re.search(r':80( v4v6)? tfo',c7)); ok('OpenVPN on 443 keeps the real address',"backend rx_ovpn\n    server s 127.0.0.1:8880 send-proxy-v2" in c7)
rd7=q['rd']; q['rd']=lambda p,d='':'a\nb\n  eth0: 100 0 0 0 0 0 0 0 50 0\n  tun0: 90 0 0 0 0 0 0 0 40 0\n  rxwg: 9 0 0 0 0 0 0 0 9 0\n  ifb0: 7 0 0 0 0 0 0 0 7 0\n    lo: 5 0 0 0 0 0 0 0 5 0\n' if p=='/proc/net/dev' else rd7(p,d); ok('traffic of the server counts every byte once',q['net_t']()==(100,50),q['net_t']()); q['rd']=rd7
q['rx_told'](upd='k1'); q['rx_told'](told='2.2.0'); ok('the note about a finished update is not forgotten',json.loads(open(q['RXUPF']).read())=={'upd':'k1','told':'2.2.0'})
q['day_done']('bk','2026-12-31'); q['day_done']('rep','2026-12-30'); ok('a restart does not repeat the daily jobs',(q['day_done']('bk'),q['day_done']('rep'))==('2026-12-31','2026-12-30'))
q['RXUL']=W+'/upd.log'; open(q['RXUL'],'w').write('ReXUI update from v1 to v2\n\n\x1b[1;36m[1/11]\x1b[0m Packages\nx\n\n\x1b[1;36m[8/11]\x1b[0m Xray core\n'); ok('the update window knows its step',q['rx_upd_status']()['step']==['8','11','Xray core'],q['rx_upd_status']()['step'])
RQ.clear(); r7=q['nat_chain']('iptables','REXUI_X',['-p udp --dport 53 -j RETURN']); ok('firewall rules go in at once',r7 and RQ[-1]==(('iptables-restore','-w','--noflush'),'*nat\n:REXUI_X - [0:0]\n-A REXUI_X -p udp --dport 53 -j RETURN\nCOMMIT\n'),RQ)
print('Trials that stay, inbounds in the CSV file')
sv=dict(g); L_=[{'id':'ia','name':'Cafe'},{'id':'ib','name':'Home; x'},{'id':'ic','name':'Dup'},{'id':'id','name':'dup'}]; g['ib_load']=lambda *a:L_
DB=[[{'name':'c%d'%i,'pw':'p','exp':'never','lim':0,'up':0,'down':0,'sni':'','host':'','kind':'v2ray','ibs':x} for i,x in enumerate((['ia'],['ib','ic'],None,['ia','ib','ic','id']))]]
g['uload']=lambda:DB[0]; g['usave']=lambda u:DB.__setitem__(0,u); g['user_apply']=lambda r:r; t=g['csv_export']().decode(); r_=[x.split(',')[-1].strip() for x in t.splitlines()]
ok('the CSV names the inbounds of every user',r_==['inbounds','Cafe','ib;ic','all','all'],r_)
KW=[]; g['mkuser']=lambda us,n,*a,**k:(KW.append((n,k.get('ibs'))),us.append({'name':n}),us[-1])[2]; DB[0]=[]
r9=g['csv_import']({'csv':'name,type,inbounds\nq1,v2ray,cafe; ic\nq2,v2ray,\nq3,v2ray,nope\nq4,ssh,nope\nq5,v2ray,all\n'})
ok('and an import gives exactly these',KW==[('q1',['ia','ic']),('q2',None),('q4',None),('q5',None)] and len(r9['errors'])==1 and 'nope' in r9['errors'][0],(KW,r9))
g.update(sv)
sv=dict(g); L_[:]=[{'id':'reality','name':'Reality'},{'id':'ix','name':'reality'},{'id':'iy','name':'None'},{'id':'iz','name':'Plain'}]; g['ib_load']=lambda *a:L_; g['usave']=lambda u:DB.__setitem__(0,u); g['user_apply']=lambda r:r; g['uload']=lambda:DB[0]
WANT=[[],['ix'],['reality'],['iy'],['iz','ix']]; DB[0]=[{'name':'d%d'%i,'pw':'p','exp':'never','lim':0,'up':0,'down':0,'sni':'','host':'','kind':'v2ray','ibs':x} for i,x in enumerate(WANT)]; t=g['csv_export']().decode()
KW=[]; g['mkuser']=lambda us,n,*a,**k:(KW.append(k.get('ibs')),us.append({'name':n}),us[-1])[2]; DB[0]=[]; g['csv_import']({'csv':t}); ok('no inbound stays no inbound, and a name like the id of another one is not mixed up',KW==WANT,(KW,t))
q['usave']([dict(name='n1',uuid=U,kind='v2ray',exp='never',lim=0,up=0,down=0,ibs=[],nib=True)]); q['ib_freeze']([]); q['ib_freeze']([{'id':'new'}]); ok('whose inbounds were deleted does not get a new one by himself',q['uload']()[0]['ibs']==[],q['uload']())
g.update(sv)
sv=dict(g); g['usave']=lambda u:None; g['user_apply']=lambda r:r; g['setexp']=lambda *a:None; g['collect']=lambda *a,**k:None
def T_(): return {'name':'tt','trial':True,'exp':g['today'](),'expts':time.time()+3600,'kind':'ssh','up':0,'down':0,'lim':2.0,'en':True}
u_=T_(); g['uload']=lambda:[u_]; g['bulk']({'action':'days','names':['tt'],'days':30}); a_=u_['trial']; u_=T_(); g['bulk']({'action':'days','scope':'all','days':30}); ok('days for a chosen trial user make him a normal one, days for everybody do not',a_ is False and u_['trial'] is True,(a_,u_['trial']))
g.update(sv)
_a=g['trial_new']({'rid':'r1','kind':'ssh'})['name']; _b=g['trial_new']({'rid':'r1','kind':'ssh'})['name']; _c=g['trial_new']({'rid':'r1','kind':'ovpn'})['name']; _d=g['trial_new']({'rid':'r2','kind':'ssh'})['name']
ok('a trial asked for twice is made once, also after a restart: the number is kept with the user',_a==_b and len({_a,_c,_d})==3 and [bool(u.get('trid')) for u in g['uload']() if u['name']==_a]==[True],(_a,_b,_c,_d))
_nt={x:open(x).read() for x in ('RELEASE_NOTES.md','RELEASE-%s.md'%g['RXVER'])}
ok('the notes belong to this version',len(set(_nt.values()))==1 and _nt['RELEASE_NOTES.md'].startswith('### ReXUI v'+g['RXVER']+'\n'))
ok('the font files are whole',len(g['FONT'])==8 and all(v[:4]==b'wOF2' and int.from_bytes(v[8:12],'big')==len(v) for v in g['FONT'].values()))
print('\n%s'%('%d checks FAILED'%NOK[0] if NOK[0] else 'All checks passed')); sys.exit(1 if NOK[0] else 0)
