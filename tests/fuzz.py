import os,random,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"run.py")).read().split('s=S()\nprint("protocol")')[0]; src=src.replace("os.path.abspath(__file__)","os.path.abspath(\"tests/run.py\")"); exec(src)
random.seed(5); s=S(); s.start(); vals=[None,True,-1,0,1,2,3,99,1.5,1e308,float("nan"),float("inf"),"","a","enter","ctrl+","ctrl+ctrl+a","\x00","é"*600,[],{},["x"]]
keys=["screen","x","y","text","key","steps","button","double","look","seconds","folder","purpose","reason","zzz"]; lost=0; unexpected=set()
tools=["click","type_text","press_key","scroll","screenshot","run_command","run_admin","nope",None]
for i in range(1200):
    t=random.choice(tools); a={k:random.choice(vals) for k in random.sample(keys,random.randint(0,5))}
    if random.random()<.6 and t in("click","type_text","scroll"): a.update(screen=random.choice([1,2,1.0,True]),x=random.choice(vals),y=random.choice(vals)); a={k:v for k,v in a.items() if k in("screen","x","y")}; 
    if t=="scroll": a["steps"]=random.choice([0,1,-1,20,21,1.0])
    if t=="type_text": a["text"]=random.choice(["ok","\n","sudo","x"*501,5])
    s.id+=1; s.raw({"jsonrpc":"2.0","id":s.id,"method":"tools/call","params":{"name":t,"arguments":random.choice([a,a,a,a,[],"x",7])}})
    m=s.wait(s.id,20)
    if m is None: lost+=1; print("LOST",t,a); break
    x=str(m.get("result",m)); 
    if "Unexpected" in x: unexpected.add((t,x[:200]))
s.raw({"jsonrpc":"2.0","id":7777,"method":"tools/call","params":[1]}); print("odd params answered:",s.wait(7777,3) is not None)
print("lost",lost,"unexpected",len(unexpected)); [print(u) for u in list(unexpected)[:8]]
print("still works:",s.call("run_command",command="echo fine")[0]); s.end()
sys.exit(1 if lost or unexpected else 0)
