# Claude's own arrow, the borrowed pointer, and the edge on one screen only. KDE is simulated, see host.py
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
print("borrow and give back"); put(s,"3000 500")       # the user's mouse is on screen 2, which begins at 2560,0
r,ev=do(s,"click",screen=1,x=728,y=409); P=pos(ev)
ok("click works",not r[1],r[0]); ok("jumps to the target on screen 1",len(P)==2 and P[0][0]==0 and abs(P[0][1]-1280)<2 and abs(P[0][2]-719)<2,P); ok("goes back to the user's place on screen 2",P[-1]==[1,440.0,500.0],P)
kinds=[e[0] if e[0]!="sign" else "sign-"+e[1] for e in ev]; ok("arrow first, then the pointer, then the buttons",kinds==["sign-move","NotifyPointerMotionAbsolute","sign-click","NotifyPointerButton","NotifyPointerButton","NotifyPointerMotionAbsolute"],kinds)
put(s,"100 124"); r,ev=do(s,"click",screen=2,x=10,y=10); ok("back to screen 1, which begins lower",pos(ev)[-1]==[0,100.0,0.0],pos(ev))
r,ev=do(s,"click",screen=1,x=5,y=5,double=True); ok("double click: one trip, two clicks",len(pos(ev))==2 and sum(e[0]=="NotifyPointerButton" for e in ev)==4,ev)
r,ev=do(s,"click",screen=1,x=5,y=5,stay=True); ok("stay: not given back",len(pos(ev))==1,pos(ev))
put(s,"100 124"); r,ev=do(s,"scroll",screen=1,x=5,y=5,steps=3); P=pos(ev); ok("scroll: back at the end",P[-1]==[0,100.0,0.0] and sum(e[0]=="NotifyPointerAxisDiscrete" for e in ev)==3,P)
r,ev=do(s,"type_text",screen=1,x=5,y=5,text="a"); i=[e[0] for e in ev]; ok("typing: the mouse is free before the text goes in",len(i)-1-i[::-1].index("NotifyPointerMotionAbsolute")<i.index("NotifyKeyboardKeycode"),i)
r,ev=do(s,"press_key",key="enter"); ok("a key alone does not touch the mouse",not pos(ev),ev)
r,ev=do(s,"press_key",key="enter",screen=1,x=5,y=5); ok("a key with a place gives the mouse back",len(pos(ev))==2,ev)
print("when it cannot be given back")
os.remove(s.T+"/pointer"); r,ev=do(s,"click",screen=1,x=5,y=5); ok("KWin does not answer: the click still works",not r[1] and len(pos(ev))==1,r[0])
put(s,"9000 9000"); r,ev=do(s,"click",screen=1,x=5,y=5); ok("a place outside the allowed screens: left alone",not r[1] and len(pos(ev))==1,pos(ev))
put(s,"100 200"); open(s.home+"/.config/kwinrc","w").write("[Windows]\nFocusPolicy=FocusFollowsMouse\n"); r,ev=do(s,"click",screen=1,x=5,y=5); ok("focus follows the mouse: stays, or the keyboard would be lost",len(pos(ev))==1,pos(ev))
open(s.home+"/.config/kwinrc","w").write("[Windows]\nFocusPolicy=ClickToFocus\n"); r,ev=do(s,"click",screen=1,x=5,y=5); ok("normal KDE setting: given back",len(pos(ev))==2,pos(ev))
put(s,"100 200"); open(s.T+"/held","w").close(); r,ev=do(s,"click",screen=1,x=500,y=300); ok("a game holds the mouse: nothing is clicked",r[1] and "holding it" in r[0] and not any(e[0]=="NotifyPointerButton" for e in ev),r[0])
r,ev=do(s,"scroll",screen=1,x=500,y=300,steps=1); ok("a game holds the mouse: no scrolling either",r[1] and not any("Axis" in e[0] for e in ev),r[0]); os.remove(s.T+"/held")
print("the user is moving the mouse"); go=[1]
def shake():
    i=0; mine=None
    while go and (mine is None or open(s.T+"/pointer").read()==mine): i+=1; mine=f"{500+i} 300"; put(s,mine); time.sleep(.02)      # until Claude has the pointer
threading.Thread(target=shake,daemon=True).start(); t=time.time(); r,ev=do(s,"click",screen=1,x=5,y=5); d=time.time()-t; go.clear(); ok(f"waits a little, not for long ({d:.1f} s)",not r[1] and 1.4<d<3.5,d); time.sleep(.1)
put(s,"100 200"); i=s.post("scroll",screen=1,x=5,y=5,steps=20); time.sleep(.6); s.off(); q=s.wait(i,8); ok("emergency stop in the middle of an action",q and q["result"]["isError"] and pos(s.ev())[-1]==[0,100.0,76.0],(q,pos(s.ev())[-1:]))
s.end()
print("pictures"); o=m.Overlay.__new__(m.Overlay)
for sc in (1,2):
    d=o.arrow_picture(sc); k=o.ARROW*sc; im=Image.frombytes("RGBA",(k,k),d,"raw","BGRA"); px=[im.getpixel((x,y)) for x in range(k) for y in range(k)]
    ok(f"arrow {sc}x: orange inside",im.getpixel(((o.TIP+4)*sc,(o.TIP+9)*sc))==(255,122,24,255)); ok(f"arrow {sc}x: nothing around it, no ring or glow",sum(p[3]>0 for p in px)<0.45*k*k and im.getpixel((k-1,0))[3]==0 and im.getpixel((0,k-1))[3]==0,sum(p[3]>0 for p in px)/k/k); ok(f"arrow {sc}x: not cut off",all(im.getpixel(q)[3]==0 for i in range(k) for q in ((i,0),(0,i),(k-1,i),(i,k-1))))
print(f"\n{n-len(bad)} of {n} passed"+(": FAILED "+"; ".join(bad) if bad else "")); sys.exit(1 if bad else 0)
