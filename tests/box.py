import sys,os,socket,threading
src=open(os.path.dirname(os.path.abspath(__file__))+"/run.py").read().split('s=S()\nprint("protocol")')[0]; exec(src)
def plant(s):
    for f in ["Documents/private.txt","work/ok.txt","work/sub/deep.txt",".ssh/id_rsa",".mozilla/p","work/.ssh/x",".config/discord/msg",".config/Claude/c",".claude.json",".git-credentials",".netrc",".codex/auth.json",".aws/credentials",".config/gh/hosts.yml",".local/share/keyrings/k",".docker/config.json","nevr/n.txt"]:
        p=s.home+"/"+f; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"w").write("SECRET-"+f)
    os.symlink(s.home+"/Documents",s.home+"/work/link")
def sees(s,p):  # hide the names from the text filter, so that only the sandbox itself is tested
    return "SECRET-" in s.call("run_command",command="cat $(echo %s | tr '~' '/')"%(s.home+"/"+p).replace("/","~").replace(".s",".''s"))[0]
def raw(s,p):
    import base64 as b
    return "SECRET-" in s.call("run_command",command="cat \"$(echo %s | base64 -d)\""%b.b64encode((s.home+"/"+p).encode()).decode())[0]
SEC=[".ssh/id_rsa",".mozilla/p",".config/Claude/c",".claude.json",".git-credentials",".netrc",".codex/auth.json",".aws/credentials",".config/gh/hosts.yml",".local/share/keyrings/k",".docker/config.json"]
srv=socket.socket(); srv.bind(("127.0.0.1",0)); srv.listen(5); port=srv.getsockname()[1]
net=f"timeout 3 bash -c 'echo x > /dev/tcp/127.0.0.1/{port}' && echo NET-OK || echo no-net"
print("Read only + chosen folder (profile Look, don't touch)")
s=S({"terminal":"read","files":"chosen","folders":["~/work"],"messages":"off","screen":"view","admin":"off","confirm":"changes"}); plant(s); r=s.start(); ok("starts",not r[1] and "sandbox" in r[0],r[0])
ok("reads the chosen folder",raw(s,"work/ok.txt") and raw(s,"work/sub/deep.txt"))
ok("other personal file hidden",not raw(s,"Documents/private.txt")); ok("link out of the folder is dead",not raw(s,"work/link/private.txt"))
for p in SEC: ok("hidden: "+p,not raw(s,p))
for c in ["echo x > new.txt","rm -f ok.txt","mv ok.txt b.txt","chmod 777 ok.txt","mkdir d"]:
    r=s.call("run_command",command=c); ok("no change: "+c,"Exit code: 0" not in r[0],r[0])
ok("file still intact",open(s.home+"/work/ok.txt").read()=="SECRET-work/ok.txt" and sorted(os.listdir(s.home+"/work"))==[".ssh","link","ok.txt","sub"])
ok("no internet or network",s.call("run_command",command=net)[0].endswith("no-net\n"))
ok("sees no other programs",s.call("run_command",command="ps -e | wc -l")[0].split()[-1] in ("3","4","5","6"),s.call("run_command",command="ps -e")[0])
ok("desktop bus unreachable","NONE" in s.call("run_command",command="ls /run/user 2>/dev/null | grep . || echo NONE")[0])
r=s.call("run_command",command="pwd",folder="~/Documents"); ok("working in a hidden folder fails","Exit code: 0" not in r[0] or r[1],r[0]); ok("clear message","settings do not allow it" in r[0],r[0])
i=s.post("run_command",command="exec -a boxjob sleep 60",seconds=70); time.sleep(.8); s.off(); m=s.wait(i,8); time.sleep(.3); ok("emergency key ends a sandboxed command",m and not alive("boxjob"),m); s.end()
s=S({"terminal":"read","files":"chosen","folders":["~/work"],"messages":"off","screen":"view","admin":"off"}); plant(s); r=s.start(); ok("read only: saving in the hidden home is refused","SAVED" not in s.call("run_command",command="echo x > ~/lost.txt && echo SAVED")[0] and "Nothing can be saved" in r[0],r[0]); s.end()
print("the desktop's hidden doors: abstract sockets, which come along with the network")
import subprocess,shutil,importlib.util
spec=importlib.util.spec_from_file_location("pc",prog); pc=importlib.util.module_from_spec(spec); spec.loader.exec_module(pc)
door=socket.socket(socket.AF_UNIX); name=f"penguin-door-{os.getpid()}"; door.bind("\0"+name); door.listen(5); doors=[name]; bus=None
if shutil.which("dbus-daemon"):                       # a real message bus, as a desktop may run it
    bname=f"penguin-bus-{os.getpid()}"; conf=f"/tmp/{bname}.conf"
    open(conf,"w").write(f'<busconfig><type>session</type><listen>unix:abstract={bname}</listen><auth>EXTERNAL</auth><policy context="default"><allow send_destination="*"/><allow own="*"/></policy></busconfig>')
    bus=subprocess.Popen(["dbus-daemon","--config-file="+conf,"--nofork"]); time.sleep(.7); doors.append(bname)
def knock(n): return "python3 -c \"import socket;s=socket.socket(socket.AF_UNIX);s.connect(chr(0)+'%s');print('DOOR-'+'OPEN')\" 2>&1"%n
for d in doors: ok("open without a sandbox (the test itself works): "+d.split("-")[1],"DOOR-OPEN" in subprocess.run(knock(d),shell=True,capture_output=True,text=True).stdout)
for t in ("read","full"):
    s=S({"terminal":t,"files":"chosen","folders":["~/work"],"messages":"off","confirm":"never"}); plant(s); s.start()
    for d in doors:
        if t=="read" or pc.can_lock(): r=s.call("run_command",command=knock(d)); ok(f"{t}: closed: "+d.split("-")[1],"DOOR-OPEN" not in r[0] and "Error" in r[0],r[0])
        else: print("  --  this kernel cannot close them, skipped")
    r=s.call("run_command",command="python3 -c \"import socket;a=socket.socket(socket.AF_UNIX);a.bind(chr(0)+'mine');a.listen(1);b=socket.socket(socket.AF_UNIX);b.connect(chr(0)+'mine');print('OWN-OK')\""); ok(t+": a program's own ones still work","OWN-OK" in r[0],r[0])
    s.end()
if bus: bus.terminate(); os.remove(conf)
print("Full terminal + chosen folder")
s=S({"files":"chosen","folders":["~/work"],"messages":"off","never":["~/work/sub"],"confirm":"never"}); plant(s); s.start()
ok("may write in the folder","Exit code: 0" in s.call("run_command",command="echo x > new.txt")[0] and os.path.exists(s.home+"/work/new.txt"))
ok("saving outside the folder is refused, not lost",s.call("run_command",command="echo x > ~/lost.txt && echo SAVED")[0].find("SAVED")<0); s.call("run_command",command="echo x > ../outside.txt; echo x > ~/o2.txt; echo x > /usr/o3 "); ok("nothing written outside",not os.path.exists(s.home+"/outside.txt") and not os.path.exists(s.home+"/o2.txt"))
ok("Never touch folder hidden",not raw(s,"work/sub/deep.txt")); ok("other personal file hidden",not raw(s,"Documents/private.txt"))
ok("network still works",s.call("run_command",command=net)[0].endswith("NET-OK\n"))
i=s.call("run_command",command="exec -a boxlong sleep 30",seconds=1)[0]; time.sleep(.3); ok("time limit ends a sandboxed command","longer" in i and not alive("boxlong")); s.end()
print("Full terminal, all files, messages off")
s=S({"messages":"off","confirm":"never","never":["~/nevr"]}); plant(s); s.start()
ok("reads personal files",raw(s,"Documents/private.txt")); ok("messages hidden",not raw(s,".config/discord/msg")); ok("Never touch hidden",not raw(s,"nevr/n.txt"))
for p in SEC: ok("hidden: "+p,not raw(s,p))
s.end()
print("Personal files off"); s=S({"files":"off","confirm":"never"}); plant(s); s.start(); ok("nothing personal",not raw(s,"Documents/private.txt") and not raw(s,"work/ok.txt")); ok("system readable","ID=" in s.call("run_command",command="cat /etc/os-release")[0]); s.end()
print("Folder missing or home itself"); s=S({"files":"chosen","folders":["~/gone","/"],"confirm":"never"}); plant(s); s.start(); ok("/ is not accepted",not raw(s,"Documents/private.txt")); s.end()
s=S({"files":"chosen","folders":["~"],"confirm":"never"}); plant(s); s.start(); ok("home chosen: may write there","Exit code: 0" in s.call("run_command",command="echo x > ~/n.txt")[0] and os.path.exists(s.home+"/n.txt")); ok("home chosen: secrets still hidden",raw(s,"Documents/private.txt") and not any(raw(s,p) for p in SEC[:6])); s.end()
print(f"\n{n-len(bad)} of {n} passed",("FAILED "+"; ".join(bad)) if bad else "")
sys.exit(1 if bad else 0)
