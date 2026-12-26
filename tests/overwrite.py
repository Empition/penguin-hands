# "Deleting data" also means: replacing the content of a file that is already there. It must ask then, and must not ask without need.
import sys,os
src=open(os.path.dirname(os.path.abspath(__file__))+"/run.py").read().split('s=S()\nprint("protocol")')[0]; exec(src)
def fresh(**o):
    s=S({"confirm":"delete",**o}); h=s.home
    for f in ("old","src","my file","keep/a","full/src","full/b"): os.makedirs(os.path.dirname(h+"/"+f),exist_ok=True); open(h+"/"+f,"w").write("DATA")
    os.mkdir(h+"/empty"); open(h+"/nothing","w").close(); return s
def asks(s): return [e for e in s.ev() if e[0]=="ask" and e[1]=="confirm"]
def asked(s,c,**a):
    k=len(asks(s)); open(s.T+"/deny","w").close(); r=s.call("run_command",command=c,**a); os.remove(s.T+"/deny"); return len(asks(s))>k
s=fresh(); s.start(); print("Must ask")
MUST=["echo z > old","echo z > ~/old","echo z >old","echo z >| old","echo z &> old","echo z 1> old",": > old","echo z > \"$HOME/old\"","echo z > 'my file'","ls; echo z > old","cd keep && echo z > a","(cd keep; echo z > a)","cd keep; cd ..; echo z > old","X=old; echo z > $X","echo z > $UNKNOWN","for f in old src; do echo z > $f; done","mv src old","mv src ./old","cp src old","cp -f src full/","cp src full","cp -t full src","mv --target-directory=full src","cp -r keep/. full && cp src old","cp * full","sed -i s/D/X/ old","sed -i -e s/D/X/ old","sed -Ei s/D/X/ old","perl -pi -e s/D/X/ old","echo z | tee old","echo z | tee new old","ls | xargs -I{} cp {} old","find . -name x -exec cp {} old \\;","bash -c 'echo z > old'","bash -c \"bash -c 'echo z > old'\"","eval 'echo z > old'","if true; then mv src old; fi","env A=1 cp src old","echo \"$(echo z > old)\"","ln -sf src old","rsync -a src full/","curl -so old http://127.0.0.1:1/","curl -O http://127.0.0.1:1/old","wget -O old http://127.0.0.1:1/","sort -o old src","ffmpeg -y -i src old.mp4 && cp src old","unzip -o a.zip","unzip -o a.zip -d full","tar xf a.tar","tar -xzf a.tgz -C full","tar xf a.tar -C full","tar cf old src","tar -czf old src","7z x a.7z -y","patch -p1 < x","python3 -c \"open('old','w')\"","python3 - <<E\nopen('old','w').write('x')\nE","python3 - <<'E'\np='old'\nopen(p, 'w').write('x')\nE","python3 -c \"import pathlib;pathlib.Path('old').write_text('')\"","node -e \"require('fs').writeFileSync('old','')\"","node -e \"require('fs').rmSync('old')\"","cat > old <<E\nit's\nE","# don't\necho z > old","rm old","truncate -s0 old"]
for c in MUST: ok("asks: "+c.replace("\n","\\n")[:70],asked(s,c))
ok("and nothing was changed",all(open(s.home+"/"+f).read()=="DATA" for f in ("old","src","my file","keep/a","full/src","full/b")))
print("Must not ask")
FREE=["echo z > new1","echo z >> old","ls >/dev/null 2>&1","ls 2>/dev/null | head","ls &>/dev/null","echo 'a > b'","echo \"x > old\"","grep D < old","cp src new2","cp src empty/","cp -n src old","cp -i src old","mv -n src old","cp --backup src old","sed -i.bak s/D/X/ src","sed s/D/X/ old","echo z | tee -a old","echo z > nothing","cd empty && echo z > old","(cd empty; echo z > x1); echo done","mkdir d1 && cd d1 && echo z > a","T=$(mktemp -d); echo z > \"$T/a\"","T=$(mktemp); echo z > $T.x","sort old | uniq","tar tf a.tar","mkdir d2 && tar xf a.tar -C d2","tar xkf a.tar","unzip -l a.zip","python3 -c \"print(open('old').read())\"","python3 -c \"open('new5','w').write('x')\"","cat > new6 <<'E'\nit's > fine\nE","python3 - <<'E'\nprint(1 > 0, \"it's\")\nE","# it's a comment\nls","ls | wc -l; date","git status","find . -name '*.txt'","awk '$1 > 5' old","for i in 1 2; do echo $i; done","cat <<E > new7\nx\nE","if [ -f old ]; then echo yes; fi","ffmpeg -i src new.mp4","curl -s http://127.0.0.1:1/ -o new8"]
for c in FREE: ok("quiet: "+c.replace("\n","\\n")[:70],not asked(s,c))
print("Claude's own files"); s.end(); s=fresh(); s.start(); k=len(asks(s)); run=lambda c:s.call("run_command",command=c)
run("echo 1 > note"); run("echo 2 > note"); run("echo 3 >> note"); run("cat > note <<E\n4\nE"); ok("may rewrite its own file without a question",len(asks(s))==k and open(s.home+"/note").read()=="4\n",asks(s)[k:])
open(s.home+"/note","a").write("by the user"); ok("but not after the user changed it",asked(s,"echo 5 > note"))
run("echo x > n2"); run("mv src n3"); ok("a file moved by Claude is still the user's",asked(s,"echo 5 > n3")); run("true || echo z > old"); ok("a write that never happened does not count",asked(s,"echo z > old"))
run("echo more >> keep/a"); ok("adding to a file does not make it Claude's",asked(s,"echo z > keep/a")); run("cp full/b n4"); ok("a copy is not Claude's text",asked(s,"echo z > n4"))
print("The window"); d=[e for e in s.ev() if e[0]=="ask"]; h=open(os.path.dirname(os.path.abspath(__file__))+"/host.py").read(); s.end()
import importlib.util; sp=importlib.util.spec_from_file_location("m",prog); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); H=tempfile.mkdtemp(); m.HOME=H; open(H+"/a","w").write("x"); L=m.Overwrites("cp /etc/hostname a; echo z > a",H); ok("knows the names of the files",L.files and set(L.files)=={H+"/a"},L.files)
import random; random.seed(1); parts=["echo",">",">>","<<E","\n","E","'",'"',"$(","`",")","(","cp","mv","old","$X","{a,b}","*","&&","|","tar","xf","sed","-i","-o","cd","..","\\","#","for","in","do","done",";","[","curl","-O","perl","=","A=1","\0","é","~"]
try: [m.Overwrites(" ".join(random.choices(parts,k=random.randint(1,14))),H) for _ in range(4000)]; good=True
except Exception as e: good=repr(e)
ok("4,000 nonsense commands do not crash it",good is True,good)
for o in ({"messages":"off"},{"confirm":"changes"},{"confirm":"never"},{"files":"chosen","folders":["~/keep"]}):
    s=fresh(**o); s.start(); c="echo z > a" if "files" in o else "echo z > old"; ok("setting "+str(o),asked(s,c)==(o.get("confirm")!="never")); 
    if o.get("messages"): ok("sandbox: /tmp is always new",not asked(s,"echo z > /tmp/x; echo z > /tmp/x"))
    s.end()
print(f"\n{n-len(bad)} of {n} passed",("FAILED "+"; ".join(bad)) if bad else ""); sys.exit(1 if bad else 0)
