# runs the real server; only KDE's bus, the orange sign and the user's click are simulated
import sys,types,json,os,importlib.util
spec=importlib.util.spec_from_file_location("pc",sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
T=os.environ["T"]
def rec(*a): open(T+"/events","a").write(json.dumps(a)+"\n")
class V:
    def __init__(s,k,v): s.v=v
class Err(Exception): message="x"
clip=["old text"]
class Bus:
    def call_sync(s,b,o,i,meth,args,*r):
        v=args.v if args else ()
        if i.endswith("klipper"):
            if meth.startswith("set"): clip[0]=v[0]; rec("clip",v[0]); return types.SimpleNamespace(unpack=lambda:())
            return types.SimpleNamespace(unpack=lambda:(clip[0],))
        rec(meth,[x for x in v[2:]] if len(v)>2 else [])
        if meth=="NotifyPointerMotionAbsolute" and os.path.exists(T+"/pointer") and not os.path.exists(T+"/held"):
            o=m.read_outputs()[v[2]]; open(T+"/pointer.own","w").write(f"{o['x']+v[3]} {o['y']+v[4]}"); os.replace(T+"/pointer.own",T+"/pointer")
    def signal_unsubscribe(s,x): pass
class P(m.Portal):
    def __init__(s):
        s.GLib=types.SimpleNamespace(Variant=V,Error=Err); s.Gio=types.SimpleNamespace(DBusCallFlags=types.SimpleNamespace(NONE=0))
        s.bus=Bus(); s.session=s.closed_sub=s.sign=s.where=None; s.screens=[]; s.last_input=0; s.view=False; s.count=0; s.notch=None; s.at=[]
    def user_pointer(s):                         # KWin's answer: T/pointer holds "x y", or nothing = KWin does not answer
        try: x,y=open(T+"/pointer").read().split(); return float(x),float(y)
        except (OSError,ValueError): return None
    def pump(s): pass
    def start(s,view=False,remember=False):
        s.view=view; s.session="/s"
        s.screens=[{**o,"node":i,"shot":None} for i,o in enumerate(m.read_outputs())]
        s.sign=types.SimpleNamespace(alive=lambda:True,tell=lambda *a:rec("sign",*a),close=lambda:None)
m.Portal=P
m.hide_effect=lambda on:(rec("effect",on),not os.path.exists(T+"/noeffect"))[1]      # KDE's effect that hides the normal pointer
def ask(kind,data,stopped,timeout=120):
    rec("ask",kind,data.get("detail"))
    import time
    while os.path.exists(T+"/noanswer"):
        if stopped(): raise m.Refused("window closed")
        time.sleep(.05)
    if os.path.exists(T+"/deny"): raise m.Refused("denied")
    return {"allow":True,"parts":list(m.PARTS)}
m.ask_window=ask
m.Server().serve()
