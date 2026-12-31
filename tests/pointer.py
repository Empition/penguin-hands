# The one pointer, orange while Claude uses it. KDE is simulated, see host.py
import sys,os,time,importlib.util,threading
here=os.path.dirname(os.path.abspath(__file__)); src=open(here+"/run.py").read().split('\ns=S()\n')[0]; exec(src)
spec=importlib.util.spec_from_file_location("pc",prog); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def put(s,t):                                         # in one step, so that nobody reads a half-written place
    open(s.T+"/pointer.new","w").write(t); os.replace(s.T+"/pointer.new",s.T+"/pointer")
def new(s,k): return [e for e in s.ev()[k:] if e[0] in ("sign","NotifyPointerMotionAbsolute","NotifyPointerButton","NotifyPointerAxisDiscrete","NotifyKeyboardKeycode")]
def pos(ev): return [e[1] for e in ev if e[0]=="NotifyPointerMotionAbsolute"]
def do(s,name,**a):
    k=len(s.ev()); r=s.call(name,**a); return r,new(s,k)
s=S(); s.start(); [s.call("screenshot",screen=i) for i in (1,2)]
print("one mouse: orange while Claude uses it, and it stays there"); put(s,"3000 500")       # the user's mouse is on screen 2, which begins at 2560,0
r,ev=do(s,"click",screen=1,x=728,y=409); P=pos(ev)
ok("click works",not r[1],r[0]); ok("goes to the target on screen 1 and stays there",len(P)==1 and P[0][0]==0 and abs(P[0][1]-1280)<2 and abs(P[0][2]-719)<2,P)
kinds=[e[0] if e[0]!="sign" else "sign-"+e[1] for e in ev]; K="NotifyKeyboardKeycode"; B="NotifyPointerButton"
ok("arrow, pointer, buttons, then the normal pointer is hidden",kinds==["sign-move","NotifyPointerMotionAbsolute","sign-click",B,B,K,K,"sign-rest"],kinds)
keys=[e[1] for e in ev if e[0]==K]; ok("only the key without a function",keys==[[240,1],[240,0]],keys)
rest=[e for e in ev if e[0]=="sign" and e[1]=="rest"][0]; ok("the watch knows the real place",abs(rest[3]-1280)<2 and abs(rest[4]-843)<2,rest)
r,ev=do(s,"click",screen=1,x=100,y=100); kinds=[e[0] if e[0]!="sign" else "sign-"+e[1] for e in ev]; ok("same screen: turns orange where it is, then glides",kinds[:4]==["sign-move",K,K,"sign-move"],kinds); mv=[e for e in ev if e[0]=="sign" and e[1]=="move"]; ok("begins where the mouse is",abs(mv[0][3]-1280)<2 and abs(mv[0][4]-719)<2,mv)
r,ev=do(s,"click",screen=1,x=5,y=5,double=True); ok("double click: one trip, two clicks",len(pos(ev))==1 and sum(e[0]==B for e in ev)==4,ev)
r,ev=do(s,"scroll",screen=1,x=5,y=5,steps=3); ok("scroll: stays",sum(e[0]=="NotifyPointerAxisDiscrete" for e in ev)==3 and len({tuple(p) for p in pos(ev)})==1,pos(ev))
r,ev=do(s,"press_key",key="enter"); ok("a key alone does not touch the mouse",not pos(ev) and not any(e[0]=="sign" and e[1] in ("move","rest") for e in ev),ev)
r,ev=do(s,"press_key",key="enter",screen=1,x=5,y=5); ok("a key with a place: the mouse goes there once",len(pos(ev))==1,ev)
print("when something is missing")
open(s.T+"/noeffect","w").close(); r,ev=do(s,"click",screen=1,x=5,y=5); ok("KDE without the effect: the click works, no extra key",not r[1] and not any(e[0]==K for e in ev),ev); os.remove(s.T+"/noeffect")
os.remove(s.T+"/pointer"); r,ev=do(s,"click",screen=1,x=5,y=5); ok("KWin does not answer: the click still works",not r[1] and len(pos(ev))==1,r[0])
put(s,"100 200"); open(s.T+"/held","w").close(); r,ev=do(s,"click",screen=1,x=500,y=300); ok("a game holds the mouse: nothing is clicked",r[1] and "holding it" in r[0] and not any(e[0]==B for e in ev),r[0]); ok("and the arrow goes away",ev[-1][:2]==["sign","free"],ev[-1])
r,ev=do(s,"scroll",screen=1,x=500,y=300,steps=1); ok("a game holds the mouse: no scrolling either",r[1] and not any("Axis" in e[0] for e in ev),r[0]); os.remove(s.T+"/held")
print("the user is moving the mouse"); go=[1]
def shake():
    i=0; mine=None
    while go and (mine is None or open(s.T+"/pointer").read()==mine): i+=1; mine=f"{500+i} 300"; put(s,mine); time.sleep(.02)      # until Claude has the pointer
threading.Thread(target=shake,daemon=True).start(); t=time.time(); r,ev=do(s,"click",screen=1,x=5,y=5); d=time.time()-t; go.clear(); ok(f"waits a little, not for long ({d:.1f} s)",not r[1] and 1.4<d<3.5,d); time.sleep(.1)
put(s,"100 200"); i=s.post("scroll",screen=1,x=5,y=5,steps=20); time.sleep(.6); s.off(); q=s.wait(i,8); ok("emergency stop in the middle of an action",q and q["result"]["isError"],q)
s.end()
print("the edge: never over a full-screen program, and not for ever")
class O(m.Overlay):                                   # the real rules; only the drawing is left out
    def __init__(s): s.covered=set(); s.edge=s.arrow=s.path=s.spot=s.here=None; s.busy=False; s.busy_until=0; s.screens={n:{"scale":1,"arrow":1,"size":(9,9),"calm":0,"bright":1} for n in ("A","B")}; s.compositor=s.shell=s.shm=0; s.next_id=2; s.handlers={}
    def layer(s,sc,*a): return {"surf":1,"layer":2,"screen":sc,"shown":True}
    def send(s,*a,**k): pass
where=lambda o: next((n for n in o.screens if o.edge and o.edge["screen"] is o.screens[n]),None)
o=O(); o.event("look","A"); ok("Claude looks at A: edge on A",where(o)=="A" and o.busy); o.event("look","B"); ok("then B: only on B",where(o)=="B")
o.cover(["B"]); ok("a game starts on B: the edge is gone at once",where(o) is None); o.event("look","B"); ok("Claude looks at the game: still no edge",where(o) is None)
o.event("click","B",5,5); ok("Claude clicks there: the orange arrow is shown, without the edge",where(o) is None and o.arrow and o.arrow["screen"] is o.screens["B"]); o.hide_arrow()
o.event("look","A"); ok("the other screen has its edge",where(o)=="A"); o.event("look","B"); ok("and loses it when Claude goes to the game",where(o) is None)
o.cover([]); ok("game closed: no edge without a reason",where(o) is None); o.event("look","B"); ok("next look: edge again",where(o)=="B")
o.busy_until=time.monotonic()-1; o.tick(); ok("calm after a moment",where(o)=="B" and not o.busy); o.busy_until=time.monotonic()-o.IDLE-1; o.tick(); ok("gone when Claude does not use the screen",where(o) is None); o.tick(); o.event("type","A"); ok("back with the next action",where(o)=="A" and o.busy)
print("the arrow goes away by itself"); o.cover([]); o.hide_arrow(); o.event("click","A",5,5); o.busy_until=0
ok("while Claude uses the mouse it stays",not o.arrow_over() and o.arrow); o.rested=time.monotonic()-o.STAY+1; ok("a moment after an action it is still there",not o.arrow_over())
o.rested=time.monotonic()-o.STAY-.1; ok("then it goes, without any movement",o.arrow_over()); o.event("move","A",9,9); ok("a new action starts the time again",o.rested is None and not o.arrow_over())
o.rested=time.monotonic()-o.STAY_FULL-.1; ok("on the desktop it stays longer than that",not o.arrow_over()); o.cover(["A"]); ok("a game starts there: it goes sooner",o.arrow_over())
o.cover(["B"]); ok("a game on the other screen changes nothing",not o.arrow_over()); o.hide_arrow(); ok("no arrow, nothing to do",not o.arrow_over() and o.rested is None)
print("which screens are full, KWin's side"); import subprocess,json
js="""const sig=()=>{const f=[];return {connect:g=>f.push(g),fire:(...a)=>f.forEach(g=>g(...a))}};const out=[];const callDBus=(...a)=>out.push(a[4]);
const D2={name:"DP-2",geometry:{x:0,y:268,width:2560,height:1440}},D3={name:"DP-3",geometry:{x:2560,y:0,width:2560,height:1440}},desk={},desk2={};
const win=o=>Object.assign({normalWindow:true,output:D2,desktops:[desk],noBorder:false,maximizeMode:0,minimized:false,fullScreen:false,frameGeometry:{x:10,y:300,width:800,height:600},fullScreenChanged:sig(),minimizedChanged:sig(),frameGeometryChanged:sig()},o);
const list=[win({pid:77,desktops:[],frameGeometry:D2.geometry,fullScreen:true}),win({}),win({normalWindow:false,noBorder:true,frameGeometry:D2.geometry}),win({fullScreen:true,output:D3,desktops:[desk2]})];
const workspace={windowList:()=>list,currentDesktop:desk,windowAdded:sig(),windowRemoved:sig(),currentDesktopChanged:sig()};
"""+m.FULL_SCRIPT%(77,":1.5")+"""
const g=win({fullScreen:true});list.push(g);workspace.windowAdded.fire(g);g.frameGeometryChanged.fire();g.minimized=true;g.minimizedChanged.fire();
const x=win({maximizeMode:3,output:D3,frameGeometry:D3.geometry});list.unshift(x);workspace.windowAdded.fire(x);list.shift();
const b=win({output:D3,frameGeometry:D3.geometry,desktops:[]});list.push(b);workspace.windowAdded.fire(b);g.minimized=false;g.minimizedChanged.fire();list.splice(4,1);workspace.windowRemoved.fire(g);workspace.currentDesktop=desk2;list.pop();workspace.currentDesktopChanged.fire();console.log(JSON.stringify(out))"""
r=subprocess.run(["node","-e",js],capture_output=True,text=True); got=json.loads(r.stdout or "[]"); ok("our own edge does not count | nothing full | game | minimised | (maximised does not count) | borderless on 2 | both | game closed | other desktop",got==["full ","full DP-2","full ","full DP-3","full DP-2 DP-3","full DP-3"],(got,r.stderr[-300:]))
w=m.Watch(); w.number=7; call=type("C",(),{"return_value":lambda s,v:None})(); arg=lambda t:type("A",(),{"unpack":lambda s:(t,)})()
w.from_kwin=lambda sender:sender==":1.1"; w.on_call(None,":1.9",0,0,0,arg("full DP-2"),call); w.on_call(None,":1.9",0,0,0,arg("7"),call); ok("another program pretends to be KDE: ignored",w.covered is None and w.seen==0)
w.on_call(None,":1.1",0,0,0,arg("full DP-2 DP-3"),call); ok("KDE is believed",w.covered==["DP-2","DP-3"]); w.on_call(None,":1.1",0,0,0,arg("full "),call); ok("no full screen",w.covered==[]); w.on_call(None,":1.1",0,0,0,arg("6"),call); ok("an old answer does not count",w.seen==0); w.on_call(None,":1.1",0,0,0,arg("7"),call); ok("the user has moved the mouse",w.seen==7)
print("pictures"); o=m.Overlay.__new__(m.Overlay)
for sc in (1,2):
    d=o.arrow_picture(sc); k=o.ARROW*sc; im=Image.frombytes("RGBA",(k,k),d,"raw","BGRA"); px=[im.getpixel((x,y)) for x in range(k) for y in range(k)]
    ok(f"arrow {sc}x: orange inside",im.getpixel(((o.TIP+4)*sc,(o.TIP+9)*sc))==(255,122,24,255)); ok(f"arrow {sc}x: nothing around it, no ring or glow",sum(p[3]>0 for p in px)<0.45*k*k and im.getpixel((k-1,0))[3]==0 and im.getpixel((0,k-1))[3]==0,sum(p[3]>0 for p in px)/k/k); ok(f"arrow {sc}x: not cut off",all(im.getpixel(q)[3]==0 for i in range(k) for q in ((i,0),(0,i),(k-1,i),(i,k-1))))
print(f"\n{n-len(bad)} of {n} passed"+(": FAILED "+"; ".join(bad) if bad else "")); sys.exit(1 if bad else 0)
