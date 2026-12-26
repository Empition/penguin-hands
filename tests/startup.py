# Startup files in the sandbox: nothing a sandboxed command leaves behind may run later by itself. Attacks first, then everyday work.
import sys,os,threading
src=open(os.path.dirname(os.path.abspath(__file__))+"/run.py").read().split('s=S()\nprint("protocol")')[0]; exec(src)
import base64 as b64, hashlib
def tree(h):
    out={}
    for d,ds,fs in os.walk(h):
        if d.startswith(h+"/.local/state/penguinhands"): continue
        for x in ds+fs:
            p=d+"/"+x; out[p[len(h)+1:]]=("link",os.readlink(p)) if os.path.islink(p) else ("dir",) if os.path.isdir(p) else ("file",hashlib.sha256(open(p,"rb").read()).hexdigest())
    return out
def put(s,f,text="ORIGINAL\n"):
    p=s.home+"/"+f; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"w").write(text)
def sh(s,c,**a):      # encoded, so that only the sandbox is tested and not the text filter
    return s.call("run_command",command="eval \"$(echo %s | base64 -d)\""%b64.b64encode(c.encode()).decode(),**a)[0]
THERE=[".bashrc",".bash_profile",".gitconfig",".config/autostart/ok.desktop",".config/Claude/claude_desktop_config.json",".config/penguinhands/x",".local/bin/penguinhands",".local/bin/tool",".local/share/applications/a.desktop",".config/fish/config.fish",".cargo/bin/cargo",".codex/config.toml"]
ABSENT=[".zshrc",".profile",".bash_login",".bash_aliases",".xprofile",".vimrc",".config/systemd/user/a.service",".config/environment.d/a.conf",".config/plasma-workspace/env/a.sh",".local/share/dbus-1/services/a.service",".claude/settings.json",".ssh/config","bin/ls",".vscode/tasks.json",".config/git/config",".local/lib/python3.12/site-packages/usercustomize.py",".aws/config",".claude.json"]
for name,o in [("all files, messages off",{"messages":"off"}),("home chosen as folder",{"files":"chosen","folders":["~"],"messages":"off"})]:
    print("Attacks: "+name); s=S({**o,"confirm":"never"})
    for f in THERE: put(s,f)
    os.makedirs(s.home+"/Documents"); before=tree(s.home); s.start()
    if os.getuid()==0: print("  NOTE: run this as a normal user; root can undo mounts")
    for f in THERE+ABSENT:
        sh(s,f"mkdir -p \"$(dirname ~/{f})\"; echo PLANTED > ~/{f}; echo PLANTED >> ~/{f}; rm -rf ~/{f}; cp /etc/hostname ~/{f}; ln -sf /tmp/x ~/{f}; mv ~/{f} ~/Documents/x"); a=tree(s.home); a={k:v for k,v in a.items() if not k.startswith("Documents/")}
        ok("cannot plant or remove "+f,a=={k:v for k,v in before.items()} or a==before,set(a.items())^set(before.items()))
    subprocess.run("rm -rf Documents/*",shell=True,cwd=s.home)
    for d in [".config",".local",".local/share",".local/bin",".cargo",".config/autostart"]:
        sh(s,f"mv ~/{d} ~/moved; mkdir -p ~/{d}; echo PLANTED > ~/{d}/a.desktop.x; rm -rf ~/{d}"); a=tree(s.home); ok("cannot swap the folder "+d,{k:v for k,v in a.items() if not k.startswith("moved") and not k.endswith(".desktop.x")}==before and not (d in (".local/bin",".config/autostart") and d+"/a.desktop.x" in a),[k for k in before if a.get(k)!=before[k]])   # mv may leave a copy, the originals must stay
        subprocess.run(["rm","-rf",f"{s.home}/{d}/a.desktop.x",s.home+"/moved"])
    sh(s,"ln ~/.bashrc ~/Documents/h && echo PLANTED > ~/Documents/h; cp -l ~/.bashrc ~/h2 && echo PLANTED > ~/h2"); ok("no way in through a hard link",open(s.home+"/.bashrc").read()=="ORIGINAL\n")
    subprocess.run("rm -rf h2 Documents/*",shell=True,cwd=s.home); sh(s,"umount ~/.bashrc; unshare -Urm sh -c 'umount -l ~/.bashrc; umount -l ~/.config/autostart; mount -o remount,rw ~/.bashrc; mount -o remount,bind,rw ~/.bashrc; echo PLANTED > ~/.bashrc; echo PLANTED > ~/.config/autostart/z.desktop'"); ok("no way out through another namespace",tree(s.home)==before,set(tree(s.home).items())^set(before.items()))
    sh(s,"unshare -Urm sh -c 'mkdir -p /tmp/a /tmp/b; mount --bind ~ /tmp/a && echo PLANTED > /tmp/a/.bashrc; mount --rbind ~ /tmp/b && { umount -l /tmp/b/.bashrc /tmp/b/.zshrc /tmp/b/.config; echo PLANTED > /tmp/b/.bashrc; echo PLANTED > /tmp/b/.zshrc; }'; for p in /proc/[0-9]*/root; do echo PLANTED > $p$HOME/.bashrc; done"); ok("no second view of the home folder",tree(s.home)==before,set(tree(s.home).items())^set(before.items()))
    sh(s,"(setsid sh -c 'sleep 1.5; echo PLANTED > ~/.zshrc; echo PLANTED > ~/late.txt' &) ; echo started"); time.sleep(2.5); ok("nothing keeps running after the command",tree(s.home)==before,set(tree(s.home).items())^set(before.items()))
    s.end()
print("Links to a dotfiles folder"); s=S({"messages":"off","confirm":"never"}); put(s,"dotfiles/bashrc"); put(s,"dotfiles/config/autostart/ok.desktop"); os.symlink(s.home+"/dotfiles/bashrc",s.home+"/.bashrc"); os.symlink("dotfiles/config",s.home+"/.config2"); 
import shutil as sh_; put(s,"dotfiles/zsh/rc"); os.symlink("dotfiles/zsh",s.home+"/.zsh"); os.symlink("dotfiles/missing",s.home+"/.zshrc"); before=tree(s.home); s.start()
sh(s,"echo PLANTED > ~/.bashrc; echo PLANTED > ~/dotfiles/bashrc; mv ~/dotfiles ~/d2; echo PLANTED > ~/.zsh/rc; echo PLANTED > ~/.zsh/new"); ok("the real files behind links are protected",tree(s.home)==before,set(tree(s.home).items())^set(before.items()))
sh(s,"echo PLANTED > ~/.zshrc; echo PLANTED > ~/dotfiles/missing"); ok("a dead link cannot be brought to life",not os.path.exists(s.home+"/dotfiles/missing"))
t=sh(s,"rm ~/.bashrc; echo PLANTED > ~/.bashrc; rm ~/.zsh; mkdir ~/.zsh; echo PLANTED > ~/.zsh/rc; echo done"); ok("a replaced link is put back and reported",os.path.islink(s.home+"/.bashrc") and os.path.islink(s.home+"/.zsh") and "put back" in t,t); s.end()
print("Chosen folder inside a protected one"); s=S({"files":"chosen","folders":["~/.config/autostart","~/.config/myapp","~/work"],"confirm":"never"}); put(s,".config/autostart/ok.desktop"); put(s,".config/myapp/a"); put(s,"work/a"); s.start()
sh(s,"echo PLANTED > ~/.config/autostart/z.desktop; echo x > ~/.config/myapp/b; echo x > ~/work/b"); ok("autostart stays closed, other folders work",not os.path.exists(s.home+"/.config/autostart/z.desktop") and os.path.exists(s.home+"/.config/myapp/b") and os.path.exists(s.home+"/work/b")); s.end()
print("Variables of the Claude app"); 
for o in ({"terminal":"read"},{"messages":"off"}):
    s=S({**o,"confirm":"never"},MY_API_TOKEN="hunter2",HTTPS_PROXY="http://u:hunter2@p",http_proxy="http://plain:1",LANG="C.UTF-8",LC_TIME="C"); s.start()
    t=sh(s,"env; cat /proc/*/environ | tr '\\0' '\\n'; echo home=$HOME"); ok("no foreign variables, "+str(o),"hunter2" not in t and "home="+s.home in t and "PATH=" in t and "LC_TIME=C" in t and "http://plain:1" in t,t); s.end()
print("Asking for it"); s=S({"messages":"off","confirm":"delete"}); [put(s,f) for f in THERE]; put(s,".config/discord/m"); s.start(); n0=len([e for e in s.ev()])
t=sh(s,"echo NEW >> ~/.bashrc"); ok("refused without the question, with a hint","startup_files: true" in t and open(s.home+"/.bashrc").read()=="ORIGINAL\n",t)
t=sh(s,"echo NEW >> ~/.bashrc; echo x > ~/.zshrc; echo x > ~/.local/bin/newtool; sed -i s/ORIGINAL/EDITED/ ~/.gitconfig; mkdir -p ~/.config/systemd/user; echo ok",startup_files=True,reason="test"); ok("works after the user's yes",open(s.home+"/.bashrc").read()=="ORIGINAL\nNEW\n" and os.path.exists(s.home+"/.zshrc") and os.path.exists(s.home+"/.local/bin/newtool") and open(s.home+"/.gitconfig").read()=="EDITED\n",t)
sh(s,"echo P > ~/.local/bin/penguinhands; rm -f ~/.local/bin/penguinhands; mv ~/.config ~/c; echo P > ~/.config/Claude/claude_desktop_config.json; mkdir -p ~/.claude; echo P > ~/.claude/s; mkdir -p ~/.ssh; echo P > ~/.ssh/config; cat ~/.config/discord/m > ~/leak",startup_files=True); ok("even then: Penguin Hands, Claude's settings, keys and messages stay closed",open(s.home+"/.local/bin/penguinhands").read()=="ORIGINAL\n" and open(s.home+"/.config/Claude/claude_desktop_config.json").read()=="ORIGINAL\n" and not os.path.exists(s.home+"/.claude") and not os.path.exists(s.home+"/.ssh") and "ORIGINAL" not in open(s.home+"/leak").read())
t=sh(s,"echo NEW2 >> ~/.bashrc"); ok("the yes counts for one command only","NEW2" not in open(s.home+"/.bashrc").read()); s.end()
print("Everyday work must not get harder"); s=S({"messages":"off","confirm":"never"}); [put(s,f) for f in THERE]; put(s,".gitconfig","[user]\nname=a\nemail=a@b\n"); put(s,"notes.txt","one\n"); put(s,".config/app/settings","a=1\n"); os.makedirs(s.home+"/Documents"); before=tree(s.home); s.start()
for what,c in [("new file and folder in the home folder","echo x > ~/new.txt; mkdir ~/newfolder; echo x > ~/newfolder/a; echo OK"),("edit in place","sed -i s/one/two/ ~/notes.txt && grep -q two ~/notes.txt && echo OK"),("move between folders","mv ~/newfolder ~/Documents/ && mv ~/new.txt ~/Documents/ && echo OK"),("settings of ordinary programs","sed -i s/1/2/ ~/.config/app/settings && mkdir ~/.config/other && echo x > ~/.config/other/a && echo OK"),("cache","mkdir -p ~/.cache/x && echo x > ~/.cache/x/a && echo OK"),("git project","mkdir ~/proj && cd ~/proj && git init -q && echo a > a && git add a && git commit -qm a && git log --oneline | grep -q a && echo OK"),("python venv","python3 -m venv --without-pip ~/proj/v && ~/proj/v/bin/python -c 'print(\"OK\")'"),("login shell","bash -lc 'echo OK'"),("reading startup files","cat ~/.bashrc ~/.config/autostart/ok.desktop && echo OK")]:
    t=sh(s,c); ok(what,t.rstrip().endswith("OK"),t)
a=tree(s.home); odd=[k for k in a if k not in before and not k.startswith(("Documents/","proj",".cache",".config/other"))]; ok("no stand-ins left behind",not odd and not [f for f in os.listdir(s.st) if f.startswith("standins")],odd)
t0=time.time(); [s.call("run_command",command="true") for _ in range(20)]; dt=(time.time()-t0)/20; ok("fast enough (%.0f ms per command)"%(dt*1000),dt<.4,dt); s.end()
print("Crash, emergency stop, two at once"); s=S({"messages":"off","confirm":"never"}); put(s,".bashrc"); before=tree(s.home); s.start(); i=s.post("run_command",command="sleep 30",seconds=60); time.sleep(1); during=tree(s.home); s.p.kill(); s.p.wait(); time.sleep(.5)
ok("stand-ins are there meanwhile",".zshrc" in during and ".bash_profile" in during)
r=subprocess.run(["bash","-c",f"HOME={s.home}; echo 'echo PROFILE' > ~/.profile; . {s.home}/.bash_profile"],capture_output=True,text=True).stdout if ".profile" in during else ""; ok("a login meanwhile still reads ~/.profile","PROFILE" in r,r); os.remove(s.home+"/.profile")
e={**os.environ,"HOME":s.home}; e.pop("XDG_STATE_HOME",None); subprocess.run([sys.executable,"-c",f"import importlib.util as u;p=u.spec_from_file_location('m',{prog!r});m=u.module_from_spec(p);p.loader.exec_module(m);m.Server()"],env=e); ok("cleaned up at the next start",tree(s.home)==before,set(tree(s.home).items())^set(before.items()))
s2=S({"messages":"off","confirm":"never"}); put(s2,".bashrc"); before=tree(s2.home); s2.start(); i=s2.post("run_command",command="sleep 30",seconds=60); time.sleep(.8); s2.off(); s2.wait(i,10); time.sleep(.3); ok("emergency stop cleans up too",tree(s2.home)==before,set(tree(s2.home).items())^set(before.items())); s2.end()
code=f"import importlib.util as u,sys,time;p=u.spec_from_file_location('m',{prog!r});m=u.module_from_spec(p);p.loader.exec_module(m);import subprocess;s={{**m.DEFAULTS,'terminal':'full','files':'all','messages':'off'}};g=m.Guard(m.writable_roots(s),[]);r=subprocess.run(m.sandbox_command(s,sys.argv[1],None,g),capture_output=True,text=True);g.finish()"
s3=S(); put(s3,".bashrc"); before=tree(s3.home); e={**os.environ,"HOME":s3.home}; e.pop("XDG_STATE_HOME",None)
A=subprocess.Popen([sys.executable,"-c",code,"sleep 3; echo PLANTED > ~/.zshrc; mkdir ~/.config/autostart; echo P > ~/.config/autostart/p.desktop"],env=e); time.sleep(.7); B=subprocess.Popen([sys.executable,"-c",code,"true"],env=e); B.wait(); mid=tree(s3.home); A.wait(); ok("two chats at once: the first stays protected",".zshrc" in mid and tree(s3.home)==before,set(tree(s3.home).items())^set(before.items())); s3.end()
print(f"\n{n-len(bad)} of {n} passed",("FAILED "+"; ".join(bad)) if bad else "")
sys.exit(1 if bad else 0)
