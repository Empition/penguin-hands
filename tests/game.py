# Games and 3D programs: movement by a distance, dragging, holding, and letting go whatever happens. KDE is simulated, see host.py
import sys,os,time,importlib.util
here=os.path.dirname(os.path.abspath(__file__)); src=open(here+"/run.py").read().split('\ns=S()\n')[0]; exec(src)
spec=importlib.util.spec_from_file_location("pc",prog); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
M,B,K,A="NotifyPointerMotion","NotifyPointerButton","NotifyKeyboardKeycode","NotifyPointerMotionAbsolute"
def put(s,t): open(s.T+"/pointer.new","w").write(t); os.replace(s.T+"/pointer.new",s.T+"/pointer")
def do(s,name,**a):
    k=len(s.ev()); t=time.time(); r=s.call(name,**a); return r,s.ev()[k:],time.time()-t
def held(ev):                                         # buttons and keys that were pressed and not let go
    h=set()
    for e in ev:
        if e[0] in (B,K): (h.add if e[1][1] else h.discard)((e[0],e[1][0]))
    return h
def total(ev): return [round(sum(e[1][i] for e in ev if e[0]==M),1) for i in (0,1)]
s=S(); s.start(); put(s,"500 700")
r,ev,_=do(s,"game_mouse",screen=1,dx=5); ok("no picture yet: refused",r[1] and not any(e[0]==M for e in ev),r[0])
[s.call("screenshot",screen=i) for i in (1,2)]; shot=s.call("screenshot",screen=1)[0]; w=int(shot.split(", ")[1].split("x")[0]); f=2560/w
print("moving by a distance")
r,ev,_=do(s,"game_mouse",screen=1,dx=100,dy=-40); ok("moves",not r[1],r[0]); ok("the whole distance, in points of the screen",abs(total(ev)[0]-100*f)<1 and abs(total(ev)[1]+40*f)<1,total(ev))
ok("in small steps",max(abs(e[1][0]) for e in ev if e[0]==M)<=25.01); ok("no button, no jump to a place",not any(e[0] in (B,A) for e in ev)); ok("the orange arrow goes away again",ev[-1][:2]==["sign","free"],ev[-1])
r,ev,_=do(s,"game_mouse",screen=1,button="left"); ok("only a click",[e[1] for e in ev if e[0]==B]==[[0x110,1],[0x110,0]] and total(ev)==[0,0],ev)
r,ev,_=do(s,"game_mouse",screen=1,dx=30,button="right"); kinds=[e[0] for e in ev if e[0] in (M,B)]; ok("moves first, then clicks",kinds[-2:]==[B,B] and set(kinds[:-2])=={M},kinds)
r,ev,_=do(s,"game_mouse",screen=1,dx=30,button="left",drag=True); kinds=[e[0] for e in ev if e[0] in (M,B)]; ok("drag: the button is held during the movement",kinds[0]==kinds[-1]==B and set(kinds[1:-1])=={M},kinds)
r,ev,d=do(s,"game_mouse",screen=1,button="right",hold=1); ok(f"holds a button ({d:.1f} s)",not r[1] and 1<=d<2.5 and not held(ev),d)
print("what is refused")
for t,a in [("nothing to do",{}),("hold without a button",{"dx":5,"hold":1}),("drag without a button",{"dx":5,"drag":True}),("unknown button",{"button":"side"}),("too long to hold",{"button":"left","hold":11}),("negative hold",{"button":"left","hold":-1}),("too far",{"dx":99999})]:
    r,ev,_=do(s,"game_mouse",screen=1,**a); ok(t,r[1] and not any(e[0] in (M,B) for e in ev),r[0])
put(s,"3000 500"); r,ev,_=do(s,"game_mouse",screen=1,dx=5,button="left"); ok("the mouse is on the other screen: nothing is done",r[1] and "not on this screen" in r[0] and not any(e[0] in (M,B) for e in ev),r[0])
os.remove(s.T+"/pointer"); r,ev,_=do(s,"game_mouse",screen=1,dx=5); ok("KWin does not answer: still works",not r[1],r[0]); put(s,"500 700")
print("dragging with click")
r,ev,_=do(s,"click",screen=1,x=100,y=100,to_x=300,to_y=200); P=[e[1] for e in ev if e[0]==A]; b=[i for i,e in enumerate(ev) if e[0]==B]
ok("works",not r[1],r[0]); ok("begins at the first place, ends at the second",abs(P[0][1]-100*f)<2 and abs(P[-1][1]-300*f)<2 and abs(P[-1][2]-200*f)<2,P[-1]); ok("held on the way",len(b)==2 and sum(e[0]==A for e in ev[b[0]:b[1]])>=20,b)
for t,a in [("half a target",{"to_x":5}),("double click and drag",{"to_x":5,"to_y":5,"double":True}),("target outside the picture",{"to_x":99999,"to_y":5})]:
    r,ev,_=do(s,"click",screen=1,x=5,y=5,**a); ok(t+": refused",r[1] and not any(e[0]==B for e in ev),r[0])
print("holding keys")
r,ev,d=do(s,"press_key",key="w",hold=1); ok(f"held for a second ({d:.1f} s)",not r[1] and 1<=d<2.5 and [e[1] for e in ev if e[0]==K][:2]==[[17,1],[17,0]],ev)
r,ev,_=do(s,"press_key",key="rightshift+f12"); ok("right Shift",[e[1] for e in ev if e[0]==K]==[[54,1],[88,1],[88,0],[54,0]],ev)
r,ev,_=do(s,"press_key",key="shift",hold=.2); ok("Shift alone, to run",not r[1] and not held(ev),r[0])
for k in ("meta","rightctrl+rightalt+delete","ctrl+rightalt+f2","shift+shift"): r,ev,_=do(s,"press_key",key=k); ok(k+": refused",r[1] and not any(e[0]==K for e in ev),r[0])
r,ev,_=do(s,"press_key",key="w",hold=10.5); ok("too long: refused",r[1] and not any(e[0]==K for e in ev),r[0])
print("letting go")
for name,a in [("press_key",{"key":"w","hold":8}),("game_mouse",{"screen":1,"button":"left","hold":8})]:
    s.on(); s.start(); s.call("screenshot",screen=1); k=len(s.ev()); i=s.post(name,**a); time.sleep(.8); down=held(s.ev()[k:]); t=time.time(); s.off(); q=s.wait(i,5); d=time.time()-t
    ok(name+": emergency button",down and q and q["result"]["isError"] and d<1 and not held(s.ev()[k:]),(down,q,d))
s.on(); s.start(); s.call("screenshot",screen=1); k=len(s.ev()); i=s.post("press_key",key="w",hold=8); time.sleep(.8); t=time.time(); s.raw({"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":i}}); time.sleep(1); ok("Stop in the chat",not held(s.ev()[k:]),s.ev()[k:])
s.end()
print(f"\n{n-len(bad)} of {n} passed"+(": FAILED "+"; ".join(bad) if bad else "")); sys.exit(1 if bad else 0)
