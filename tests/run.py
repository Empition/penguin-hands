import subprocess,sys,os,json,time,tempfile,shutil,threading,queue,signal,base64,io
from PIL import Image
prog=os.path.abspath(sys.argv[1]); here=os.path.dirname(os.path.abspath(__file__)); bad=[];n=0
def ok(name,c,info=""):
    global n; n+=1
    print(("  ok   " if c else "  FAIL ")+name+("" if c else f"   {str(info)[:160]!r}"))
    if not c: bad.append(name)
class S:
    def __init__(s,settings=None,**env):
        s.home=tempfile.mkdtemp(); s.T=tempfile.mkdtemp(); s.st=s.home+"/.local/state/penguinhands"; os.makedirs(s.st); os.makedirs(s.home+"/.config/penguinhands")
        s.sw=s.st+"/enabled"; s.on()
        full={"terminal":"full","files":"all","messages":"on","screen":"full","admin":"ask","confirm":"delete","minutes":30,"folders":[],"never":["/mnt","mount"],"one_click":True}
        json.dump({**full,**(settings or {})},open(s.home+"/.config/penguinhands/settings.json","w"))
        e={**os.environ,"HOME":s.home,"T":s.T,"PATH":here+"/bin:"+os.environ["PATH"],"XDG_RUNTIME_DIR":s.T,**env}; e.pop("XDG_STATE_HOME",None)
        s.p=subprocess.Popen([sys.executable,here+"/host.py",prog],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(s.T+"/err","w"),env=e)
        s.q=queue.Queue(); threading.Thread(target=lambda:[s.q.put(json.loads(l)) for l in s.p.stdout],daemon=True).start(); s.id=0; s.stash={}
    def on(s): open(s.sw,"w").write("30")
    def off(s): os.path.exists(s.sw) and os.remove(s.sw)
    def raw(s,o): s.p.stdin.write((o if isinstance(o,bytes) else json.dumps(o).encode())+b"\n"); s.p.stdin.flush()
    def post(s,name,**a):
        s.id+=1; s.raw({"jsonrpc":"2.0","id":s.id,"method":"tools/call","params":{"name":name,"arguments":a}}); return s.id
    def wait(s,i,t=30):
        end=time.time()+t
        while i not in s.stash:
            try: m=s.q.get(timeout=max(.01,end-time.time()))
            except queue.Empty: return None
            s.stash[str(m["id"]) if isinstance(m["id"],list) else m["id"]]=m
        return s.stash.pop(i)
    def call(s,name,t=30,**a):
        m=s.wait(s.post(name,**a),t)
        if m is None: return "NO ANSWER",True,None
        c=m["result"]["content"]; return "\n".join(x.get("text","") for x in c),m["result"]["isError"],c
    def ev(s):
        try: return [json.loads(l) for l in open(s.T+"/events")]
        except FileNotFoundError: return []
    def start(s): return s.call("start_session",purpose="t")
    def end(s):
        try: s.p.stdin.close(); s.p.wait(10)
        except Exception: s.p.kill()
def alive(tag): return subprocess.run(["pgrep","-f",tag],capture_output=True).returncode==0
s=S()
print("protocol"); s.raw({"jsonrpc":"2.0","id":900,"method":"initialize","params":{}}); r=s.wait(900); ok("initialize",r and r["result"]["serverInfo"]["name"]=="penguinhands")
s.raw({"jsonrpc":"2.0","id":901,"method":"tools/list"}); ok("10 tools",len(s.wait(901)["result"]["tools"])==10)
s.raw({"jsonrpc":"2.0","id":902,"method":"nope"}); ok("unknown method",s.wait(902)["error"]["code"]==-32601)
for name,a in [("run_command",{"command":"echo x"}),("screenshot",{"screen":1}),("run_admin",{"command":"id","reason":"x"}),("click",{"screen":1,"x":1,"y":1})]:
    ok(name+" refused before Allow",s.call(name,**a)[1])
t,e,_=s.start(); ok("session starts",not e and "Screen 2: HDMI-1" in t,t)
s.raw(b'\xff\xfe broken {'); s.raw(b'[1,2]'); s.raw(b'{"id":[1],"method":"tools/list"}'); ok("survives broken input",s.call("run_command",command="echo hi")[0].startswith("Exit code: 0\nhi"))
print("terminal")
t=s.call("run_command",command="echo 'ăîșțâ 🙂'; echo e >&2; exit 7")[0]; ok("exit code, stderr, unicode","Exit code: 7" in t and "ăîșțâ 🙂" in t and "\ne" in t,t)
t=s.call("run_command",command="seq 1 30000")[0]; ok("long output is short",len(t)<13500 and "\n1\n2\n" in t and t.rstrip().endswith("30000"),len(t)); 
nums=[l for l in t.splitlines() if l.isdigit()]; ok("cut at whole lines",all(int(b)==int(a)+1 for a,b in zip(nums,nums[1:]) if int(b)-int(a)<100) and "lines left out" in t)
import re; m=re.search(r"about (\d+) lines",t); ok("left-out count right",m and int(m[1])+len(nums)==30000,(m and m[1],len(nums)))
t=s.call("run_command",command="yes abcdefghij | head -c 12000000; echo THE-END",t=60)[0]; ok("end of 12 MB output is the real end",t.rstrip().endswith("THE-END"),t[-60:])
t=s.call("run_command",command=r"printf '\033[31mred\033[0m \033]0;title\007x\n10%%\r50%%\r100%%\nwin\r\n'")[0]; ok("colours, progress, CRLF",t=="Exit code: 0\nred x\n100%\nwin\n",t)
t0=time.time(); t=s.call("run_command",command="yes",seconds=60,t=70)[0]; ok("endless output is stopped","100 MB" in t and time.time()-t0<30,t[:80]); subprocess.run(["pkill","-x","yes"])
t=s.call("run_command",command="bash -c 'trap \"\" TERM; exec -a stubborn1 sleep 300'; true",seconds=1)[0]; time.sleep(.3); ok("time limit kills stubborn child","longer than 1" in t and not alive("stubborn1"),t); subprocess.run(["pkill","-9","-f","stubborn1"])
ok("missing folder",s.call("run_command",command="pwd",folder="/nope")[1])
for c in ["sudo -n true","echo a | sudo tee x","su -","cat ~/.ssh/id","cat ~/.config/penguinhands/settings.json","ls /mnt","umount x; mount y"]: ok("refused: "+c,s.call("run_command",command=c)[1])
before=len(s.ev()); 
for c in ["touch a1; rm a1","find . -name zz -delete","git stash drop","flatpak uninstall x"]:
    k=len([e for e in s.ev() if e[0]=="ask"]); s.call("run_command",command=c); ok("asks: "+c,len([e for e in s.ev() if e[0]=="ask"])==k+1)
open(s.home+"/keep","w").close(); open(s.T+"/deny","w").close(); r=s.call("run_command",command="rm ~/keep"); ok("Don't allow keeps the file",r[1] and os.path.exists(s.home+"/keep")); os.remove(s.T+"/deny")
k=len([e for e in s.ev() if e[0]=="ask"]); s.call("run_command",command="ls; echo hi"); ok("harmless command does not ask",len([e for e in s.ev() if e[0]=="ask"])==k)
t=s.call("run_admin",command="id -u",reason="x")[0]; ok("run_admin","Exit code: 0" in t,t)
print("chat connection")
i=s.post("run_command",command="exec -a cancelme sleep 20",seconds=25); time.sleep(.6); s.raw({"jsonrpc":"2.0","id":950,"method":"ping"}); ok("ping answered during a command",s.wait(950,2) is not None)
s.raw({"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":i}}); t0=time.time(); r=s.call("run_command",command="echo next",t=4); ok("Stop in the chat ends the command","next" in r[0] and not alive("cancelme"),r[0]); 
subprocess.run(["pkill","-f","cancelme"]); 
if "next" not in r[0]: time.sleep(1.5)
i=s.post("run_command",command="sleep 1"); time.sleep(.2)
for k,extra in enumerate([{}, {"params":[1]}, {"params":None}]):
    s.raw({"jsonrpc":"2.0","id":970+k,"method":"tools/call",**extra}); s.raw({"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":970+k}})
s.wait(i,5); s.raw({"jsonrpc":"2.0","method":"notifications/cancelled","params":[1]}); ok("cancelled odd messages do no harm",s.call("run_command",command="echo z",t=5)[0].endswith("z\n"))
ok("session survives Stop",s.call("run_command",command="echo y")[0].endswith("y\n"))
print("screen")
t,e,c=s.call("screenshot",screen=2); ok("screenshot screen 2",not e and "1456x819" in t,t); im=Image.open(io.BytesIO(base64.b64decode(c[0]["data"]))); ok("right monitor cut out",im.convert("RGB").getpixel((700,400))[0]>190); print("       ",t)
t,e,c=s.call("screenshot",screen=1); im=Image.open(io.BytesIO(base64.b64decode(c[0]["data"]))); ok("screen 1 picture",im.convert("RGB").getpixel((5,700))==(10,20,30))
open(s.T+"/noise","w").close(); c=s.call("screenshot",screen=1)[2]; ok("photo content stays small",len(c[0]["data"])<1_800_000,len(c[0]["data"])); ok("type matches data",Image.open(io.BytesIO(base64.b64decode(c[0]["data"]))).format.lower()==c[0]["mimeType"][6:]); os.remove(s.T+"/noise")
open(s.T+"/nobmp","w").close(); s.end(); 
s2=S(); open(s2.T+"/nobmp","w").close(); s2.start(); t,e,c=s2.call("screenshot",screen=1); ok("falls back to png",not e,t); s=s2
def axis(s): return [e[1] for e in s.ev() if e[0]=="NotifyPointerAxisDiscrete"]
s.call("scroll",screen=1,x=5,y=5,steps=3); ok("scroll 6.8.4 = 10 units per step",axis(s)==[[0,10]]*3,axis(s)); s.call("scroll",screen=1,x=5,y=5,steps=-1); ok("scroll up",axis(s)[-1]==[0,-10],axis(s)[-1:])
t,e,c=s.call("click",screen=1,x=5,y=5,look=True); ok("click with look returns a picture",not e and c[0]["type"]=="image",t)
s.call("type_text",screen=1,x=5,y=5,text="Șț"); ok("clipboard put back",[e for e in s.ev() if e[0]=="clip"][-1][1]=="old text")
ok("outside coordinates refused",s.call("click",screen=1,x=5000,y=5)[1]); ok("ctrl+alt+delete refused",s.call("press_key",key="ctrl+alt+delete")[1]); ok("typing sudo refused",s.call("type_text",screen=1,x=5,y=5,text="sudo x")[1])
os.rename(here+"/bin/spectacle",here+"/bin/spectacle.off"); r=s.call("press_key",key="enter",look=True); os.rename(here+"/bin/spectacle.off",here+"/bin/spectacle"); ok("failed picture does not hide a done action","DONE, do not repeat" in r[0] and not r[1],r[0])
print("emergency key")
s.call("run_command",command="(exec -a bgjob1 sleep 300) >/dev/null 2>&1 &"); ok("background job runs",alive("bgjob1"))
i=s.post("run_command",command="exec -a longjob sleep 30",seconds=40); time.sleep(.5); t0=time.time(); s.off(); m=s.wait(i,8); ok("running command stops at once",m and "switched control off" in str(m) and time.time()-t0<3,m); time.sleep(.6); ok("nothing left running",not alive("longjob") and not alive("bgjob1")); subprocess.run(["pkill","-f","bgjob1"])
r=s.call("run_command",command="echo no"); ok("then refused",r[1]); r=s.start(); ok("new session refused",r[1] and "OFF" in r[0],r[0])
s.on(); s.start(); s.call("run_command",command="(exec -a bgjob2 sleep 300) >/dev/null 2>&1 &"); s.call("stop_session"); ok("refused after stop",s.call("run_command",command="ls")[1]); s.off(); time.sleep(1); ok("job ends after session too",not alive("bgjob2")); subprocess.run(["pkill","-f","bgjob2"])
s.on(); s.start(); open(s.sw,"w").write("paused"); r=s.call("run_command",command="ls"); r2=s.start(); ok("settings window named as the reason",r[1] and "settings window" in r[0]+r2[0] and r2[1],(r[0],r2[0]))
s.on(); s.start(); i=s.post("run_admin",command="exec -a rootjob sleep 30",reason="x"); time.sleep(1); s.off(); s.wait(i,15); ok("admin command stops",not alive("rootjob sleep") and subprocess.run("pgrep -x rootjob",shell=True).returncode); subprocess.run(["pkill","-f","rootjob"])
s.on(); open(s.T+"/noanswer","w").close(); i=s.post("start_session",purpose="x"); time.sleep(.4); s.raw({"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":i}}); s.raw({"jsonrpc":"2.0","id":960,"method":"tools/list"}); ok("Stop closes the waiting window",s.wait(960,3) is not None); os.remove(s.T+"/noanswer"); s.end()
print("missed window"); # SND
import importlib.util; sp=importlib.util.spec_from_file_location("pcm",prog); pcm=importlib.util.module_from_spec(sp); sp.loader.exec_module(pcm)
if hasattr(pcm,"call_user"):
    calls=[]; pcm.call_user=calls.append; real=subprocess.Popen; pcm.subprocess=type("x",(),{**vars(subprocess),"Popen":lambda a,**k: real(["sleep","30"],**k)})
    t0=time.time()
    try: pcm.ask_window("confirm",{},lambda:False,timeout=2); x="?"
    except pcm.Refused as e: x=str(e)
    ok("unanswered window: called twice, closed, nothing run",len(calls)==2 and "NOT APPROVED" in x and "Tell the user" in x and time.time()-t0<3,(calls,x))
print("stays on top") # KWIN-SCRIPT
if hasattr(pcm,"OnTop"):
    import types
    calls=[]; src=[]; sp.loader.exec_module(pcm); pcm.STATE=tempfile.mkdtemp()
    class B:
        def call_sync(s,n,path,i,m,a,*r):
            calls.append((path,m,a)); m=="loadScript" and src.append(open(a[0]).read()); return types.SimpleNamespace(unpack=lambda:{"loadScript":(4,),"run":(),"unloadScript":(True,),"Introspect":('<node name="Script2"/>',)}[m])
    g=types.ModuleType("gi"); g.repository=types.ModuleType("gi.repository"); g.repository.GLib=types.SimpleNamespace(Variant=lambda s,a:a); g.repository.Gio=types.SimpleNamespace(BusType=types.SimpleNamespace(SESSION=1),bus_get_sync=lambda *a:B())
    old={k:sys.modules.get(k) for k in ("gi","gi.repository")}; sys.modules.update({"gi":g,"gi.repository":g.repository}); pcm.call_user=lambda x:None
    real=subprocess.Popen; pcm.subprocess=type("x",(),{**vars(subprocess),"Popen":lambda a,**k: real(["sleep","30"],**k)})
    try: pcm.ask_window("confirm",{},lambda:False,timeout=1)
    except pcm.Refused: pass
    ok("rule loaded, started and removed again",[c[1] for c in calls]==["Introspect","loadScript","run","unloadScript"] and calls[2][0]=="/Scripting/Script4" and not os.listdir(pcm.STATE),(calls,os.listdir(pcm.STATE)))
    js="const W=(p)=>({pid:p});let f;const a=[W(1),W(77)];const workspace={windowList:()=>a,windowAdded:{connect:x=>f=x}};"+pcm.ON_TOP%77+"const n=W(77),o=W(5);f(n);f(o);console.log([a[0].keepAbove,a[1].keepAbove,n.keepAbove,o.keepAbove].join())"
    ok("rule touches only the question window",subprocess.run(["node","-e",js],capture_output=True,text=True).stdout.strip()==",true,true,",subprocess.run(["node","-e",js],capture_output=True,text=True))
    g.repository.Gio.bus_get_sync=lambda *a:1/0
    try: pcm.ask_window("confirm",{},lambda:False,timeout=1); x=""
    except pcm.Refused as e: x=str(e)
    ok("without KWin the window still works","did not answer" in x,x)
    class K:                                           # KWin counts its scripts, seen on Plasma 6.8.4: a number can be given out twice
        def __init__(s,names): s.list=[]; s.paths={}; s.ran=[]; [s.do("loadScript",("",n)) for n in names]
        def do(s,m,a=None,path=""):
            if m=="loadScript": k=len(s.list); s.list.append(a[1]); s.paths.setdefault(k,a[1]); return (k,)
            if m=="unloadScript": s.list.remove(a[0]); s.paths={k:v for k,v in s.paths.items() if v!=a[0]}; return (True,)
            if m=="Introspect": return ("".join(f'<node name="Script{k}"/>' for k in s.paths),)
            s.ran.append(s.paths[int(path.split("Script")[-1])]); return ()
        def call_sync(s,n,path,i,m,a,*r): return types.SimpleNamespace(unpack=lambda v=s.do(m,a,path):v)
    for gone in ([],["a"],["a","b"],["b","c","d"]):
        kw=K("abcdef"); [kw.do("unloadScript",(n,)) for n in gone]; g.repository.Gio.bus_get_sync=lambda *a:kw; left=list(kw.list)
        one=pcm.KWinScript("one","1"); two=pcm.KWinScript("two","2"); ok(f"KWin's numbers, {len(gone)} earlier scripts gone: ours really run",kw.ran==["one","two"],kw.ran)
        one.close(); three=pcm.KWinScript("three","3"); two.close(); three.close(); ok("and again after one of ours is gone, nothing is left behind",kw.ran[-1]=="three" and kw.list==left and not os.listdir(pcm.STATE),(kw.ran,kw.list,os.listdir(pcm.STATE)))
    for k,v in old.items(): sys.modules.pop(k) if v is None else sys.modules.__setitem__(k,v)
print("closing")
for how in ("eof","term"):
    s=S(); s.start(); s.post("run_command",command=f"exec -a orphan{how} sleep 60",seconds=70); time.sleep(.7)
    s.p.stdin.close() if how=="eof" else s.p.send_signal(signal.SIGTERM)
    try: s.p.wait(8); g=True
    except Exception: g=False; s.p.kill()
    ok(f"app closes ({how}): server ends, command ends",g and not alive("orphan"+how)); subprocess.run(["pkill","-f","orphan"+how])
s=S(KWINV="6.8.90"); s.start(); s.call("screenshot",screen=1); s.call("scroll",screen=1,x=5,y=5,steps=1); ok("scroll on the next Plasma = 1",axis(s)==[[0,1]],axis(s)); s.end()
s=S({"screen":"view","terminal":"off","admin":"off"}); s.start(); ok("view only: click refused",s.call("click",screen=1,x=1,y=1)[1] and not s.call("screenshot",screen=1)[1]); ok("terminal off",s.call("run_command",command="ls")[1]); ok("admin off",s.call("run_admin",command="id",reason="x")[1]); s.end()
print(f"\n{n-len(bad)} of {n} passed"+(": FAILED "+"; ".join(bad) if bad else ""))
sys.exit(1 if bad else 0)
