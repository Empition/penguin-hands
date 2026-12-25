# the REAL question window (Qt, offscreen) and the REAL server path; nothing about the question is simulated
import sys,os,json,time,tempfile,importlib.util,subprocess
os.environ["QT_QPA_PLATFORM"]="offscreen"; H=tempfile.mkdtemp(); os.environ["HOME"]=H; os.environ.pop("XDG_STATE_HOME",None)
os.environ["PATH"]=os.path.dirname(os.path.abspath(__file__))+"/bin:"+os.environ["PATH"]
def load(p):
    sp=importlib.util.spec_from_file_location("pc",p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
m=load(os.path.abspath(sys.argv[1])); os.makedirs(m.STATE); open(m.ENABLED,"w").write("30")
real=m.ask_window; T=[4]; m.ask_window=lambda k,d,s,timeout=120: real(k,d,s,timeout=T[0])
def server():
    s=m.Server(); s.settings={**m.DEFAULTS,"terminal":"full","files":"all","messages":"on","confirm":"delete"}; s.deadline=time.monotonic()+99; return s
f=H+"/keep.txt"; wrong=0
for c in ["rm "+f,"rm -r "+f,"/bin/rm -f "+f,"cd /tmp; rm "+f+"; ls","find "+H+" -name keep.txt -delete","python3 -c \"import os;os.remove('"+f+"')\"","unlink "+f]:
    open(f,"w").close(); t=time.time()
    try: r=server().run(c)
    except m.Refused as e: r="REFUSED "+str(e)[:60]
    wrong+=not os.path.exists(f); print("KEPT " if os.path.exists(f) else "GONE ",f"{time.time()-t:.1f}s",c.replace(H,"~")[:50],"|",r[:70])
# a window that dies, prints rubbish or cannot start must never count as Allow
for name,code in [("crash","import sys;sys.exit(1)"),("empty","pass"),("rubbish","print('yes')"),("allow as text","print('{\"allow\":\"true\"}')"),("null","print('null')"),("list","print('[1]')")]:
    P=subprocess.Popen; m.subprocess=type("x",(),{**vars(subprocess),"Popen":lambda a,_c=code,**k: P([sys.executable,"-c",_c] if "window" in a else a,**k)})
    open(f,"w").close()
    try: r=server().run("rm "+f)
    except Exception as e: r=type(e).__name__+" "+str(e)[:60]
    wrong+=not os.path.exists(f); print("KEPT " if os.path.exists(f) else "GONE ","window:",name,"|",r[:80])

L=[json.loads(l) for l in open(m.LOG)]; print("LOGGED",sum(e["action"]=="asked the user" for e in L),"asked,",sum("NOT" in e["action"] for e in L),"not allowed,",sum("ALLOWED by" in e["action"] for e in L),"allowed,",sum(e["action"]=="run" for e in L),"run")
P=subprocess.Popen; m.subprocess=type("x",(),{**vars(subprocess),"Popen":lambda a,**k: P([sys.executable,"-c","print('{\"allow\":true}')"] if "window" in a else a,**k)})
open(f,"w").close(); server().run("rm "+f); L=[json.loads(l) for l in open(m.LOG)]; print("after a real yes:","GONE" if not os.path.exists(f) else "KEPT",[e["action"] for e in L][-4:])

# THIRTY: the real default time, and a click on No
import inspect
m.subprocess=subprocess; open(f,"w").close(); T[0]=inspect.signature(real).parameters["timeout"].default; t=time.time()
try: server().run("rm "+f,reason="test")
except m.Refused as e: r=str(e)
good=T[0]==30 and 29.5<time.time()-t<32 and os.path.exists(f) and "within 30 seconds" in r and "why you need the approval" in r
print("OK30" if good else "FAIL",f"default {time.time()-t:.1f}s |",r)
sys.exit(1 if wrong or not good else 0)
