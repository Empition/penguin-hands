import subprocess,sys,os,json,time,tempfile,importlib.util
prog=os.path.abspath(sys.argv[1]); here=os.path.dirname(os.path.abspath(__file__)); H=tempfile.mkdtemp()
os.environ.update(HOME=H,QT_QPA_PLATFORM="offscreen",PATH=here+"/bin:"+os.environ["PATH"],XDG_RUNTIME_DIR=tempfile.mkdtemp(),T=H); os.environ.pop("XDG_STATE_HOME",None)
n=0;bad=[]
def ok(a,c,i=""):
    global n;n+=1; print(("  ok   " if c else "  FAIL ")+a+("" if c else f"  {i!r}")); c or bad.append(a)
def load():
    sp=importlib.util.spec_from_file_location("pc",prog); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
m=load(); os.makedirs(m.STATE); sw=m.ENABLED
state=lambda: open(sw).read() if os.path.exists(sw) else None
DRV='''
import sys,importlib.util
from PySide6 import QtCore,QtWidgets
sp=importlib.util.spec_from_file_location("pc",sys.argv[1]); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
o=m.make_settings_window
def mk(w):
    win=o(w); print("checked",win.on.isChecked(),flush=True)
    def act():
        a=sys.argv[2]
        if "full" in a: win.profiles["Full access"].click()
        if "tickoff" in a: win.on.setChecked(False)
        if "tickon" in a: win.on.setChecked(True)
        (win.accept if "save" in a else win.reject)()
    QtCore.QTimer.singleShot(int(sys.argv[3]),act); return win
m.make_settings_window=mk; m.cmd_settings(None)
'''
def sett(act,ms=300): return subprocess.Popen([sys.executable,"-c",DRV,prog,act,str(ms)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
def on(): open(sw,"w").write("30")
on(); p=sett("cancel",1500); first=p.stdout.readline(); mid=m.session_minutes(); o=p.communicate()[0]; ok("window really opened","checked True" in first,first); ok("control is off while the window is open",mid==0); ok("Cancel puts control back on",state()=="30",(state(),o))
on(); p=sett("full save"); o=p.communicate()[0]; s=m.load_settings(); ok("Full access saved",s["terminal"]=="full" and s["admin"]=="ask" and s["confirm"]=="delete" and state()=="30",(s,o)); ok("settings file is private",oct(os.stat(m.SETTINGS).st_mode)[-3:]=="600")
on(); sett("tickoff save").communicate(); ok("untick + Save = off",state() is None,state())
sett("cancel").communicate(); ok("was off, Cancel = stays off",state() is None,state())
sett("tickon save").communicate(); ok("was off, tick + Save = on",state()=="30",state())
for a in ("cancel","save"):
    on(); p=sett(a,2500); p.stdout.readline(); subprocess.run([sys.executable,prog,"off"],capture_output=True); p.communicate(); ok(f"emergency key during settings, then {a} = stays OFF",state() is None,state())
on(); p=sett("cancel",6000); p.stdout.readline(); q=sett("cancel",100); o=q.communicate()[0]; ok("second window refused, control still off","already open" in o and m.session_minutes()==0,(o,state())); p.communicate()
on(); p=sett("cancel",9000); p.stdout.readline(); p.kill(); p.wait(); ok("crashed window = off",m.session_minutes()==0,state()); sett("tickon save").communicate(); ok("and can be switched on again",state()=="30",state())
# approval window
from PySide6 import QtWidgets,QtTest,QtCore
app=QtWidgets.QApplication([]); ans={"allow":False}
w=m.make_window("session",{"minutes":30,"purpose":"<b>x</b>","rows":[["terminal","T"],["screen","S"]]},ans.update); w.show(); ok("Allow is locked at first",not w.allow.isEnabled()); QtTest.QTest.qWait(900); ok("Allow opens after 0.7 s",w.allow.isEnabled())
QtTest.QTest.qWait(1500); ok("window counts down","= No" in w.left.text() and "in 30 s" not in w.left.text(),w.left.text()); QtTest.QTest.keyClick(w,QtCore.Qt.Key_Return); ok("Enter means Don't allow",ans=={"allow":False} and not w.isVisible(),ans)
w=m.make_window("session",{"minutes":30,"purpose":"x","rows":[["terminal","T"],["screen","S"]]},ans.update); w.show(); QtTest.QTest.qWait(900); w.ticks["screen"].setChecked(False); w.allow.click(); ok("unticked part is left out",ans=={"allow":True,"parts":["terminal"]},ans)
ans={"allow":False}
a=m.make_window("session",{"minutes":30,"purpose":"x","rows":[["terminal","T"]]},ans.update); a.show()
for st in ("delete","admin","startup"):
    ans={"allow":False}; w=m.make_window("confirm",{"heading":"H","detail":"rm -r /tmp/example","note":"n","style":st},ans.update); w.show(); QtTest.QTest.qWait(1000)
    ok(st+" window looks different",w.windowTitle()!=a.windowTitle() and w.allow.text()!=a.allow.text() and w.banner.isVisible())
    ok(st+": yes is locked for 2 s",not w.allow.isEnabled()); w.allow.click(); ok(st+": early click does nothing",ans["allow"] is False and w.isVisible())
    ok(st+": No is left of Yes",w.deny.x()<w.allow.x()); QtTest.QTest.qWait(1300); w.grab().save(H+"/../"+st+".png"); w.allow.click(); ok(st+": later click allows",ans["allow"] is True,ans)
m.save_settings({**m.DEFAULTS,**m.PROFILES["Full access"]}); w=m.make_settings_window(True); w.show(); ok("window names the active profile","Selected now: Full access" in w.now.text(),w.now.text())
w.profiles["Look, don't touch"].click(); ok("after a click on a profile","Selected now: Look, don't touch" in w.now.text() and "Add at least one folder" in w.now.text(),w.now.text()); w.folders.appendPlainText("/x"); ok("folder reminder disappears","Add at least" not in w.now.text())
w.combos["screen"].setCurrentIndex(0); ok("own mixture","your own choice" in w.now.text(),w.now.text()); w.close()
# damaged settings
open(m.SETTINGS,"w").write("{broken"); ok("damaged settings = everything off",m.load_settings()["terminal"]=="off" and not m.describe(m.load_settings()))
# install / uninstall
cfg=m.APP_CONFIG; os.makedirs(os.path.dirname(cfg)); json.dump({"theme":"dark","mcpServers":{"other":{"command":"x"}}},open(cfg,"w"))
D=H+"/Desktop"; os.makedirs(D); open(here+"/bin/xdg-user-dir","w").write("#!/bin/bash\necho "+D+"\n"); os.chmod(here+"/bin/xdg-user-dir",0o755)
I="import sys,importlib.util\nsp=importlib.util.spec_from_file_location('pc',sys.argv[1]);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)\nm.app_must_be_closed=lambda:None\nm.check_before_install=lambda:None\nm.cmd_check=lambda _:None\nr=m.subprocess.run\nm.subprocess.run=lambda a,*k,**w: None if 'settings' in a else r(a,*k,**w)\ngetattr(m,'cmd_'+sys.argv[2])(sys.argv[3:])"
r=subprocess.run([sys.executable,"-c",I,prog,"install"],capture_output=True,text=True); c=json.load(open(cfg)); ok("install",c["theme"]=="dark" and set(c["mcpServers"])=={"other","penguinhands"} and os.path.exists(m.MENU),(c,r.stderr[-300:]))
ok("installer warns when control is off",("STILL OFF" in r.stdout)==(not m.session_minutes()),r.stdout[-200:]); m.switch(False); r=subprocess.run([sys.executable,"-c",I,prog,"install"],capture_output=True,text=True); ok("installer warning shown","STILL OFF" in r.stdout,r.stdout[-200:]); ok("installed copy is identical",open(H+"/.local/bin/penguinhands").read()==open(prog).read()); ok("backup made",any(".backup-" in f for f in os.listdir(os.path.dirname(cfg))))
os.symlink(m.MENU,D+"/penguinhands.desktop"); r=subprocess.run([sys.executable,"-c",I,prog,"uninstall"],capture_output=True,text=True); c=json.load(open(cfg)); ok("uninstall, desktop icon gone too",set(c["mcpServers"])=={"other"} and not os.path.lexists(D+"/penguinhands.desktop"),(c,r.stderr[-300:]))
ok("stop entry removed too",not os.path.exists(m.STOP_MENU)); ok("control is off after uninstall",not m.session_minutes())
subprocess.run([sys.executable,"-c",I,prog,"install"],capture_output=True); e=open(m.STOP_MENU).read(); ok("stop entry runs off","penguinhands off" in e); keep=json.load(open(cfg)); r=subprocess.run([sys.executable,"-c",I,prog,"uninstall","all"],capture_output=True,text=True)
left=[os.path.join(d,f) for d,_,fs in os.walk(H) for f in fs if "penguinhands" in os.path.join(d,f)]; ok("uninstall all leaves nothing behind",not left and set(json.load(open(cfg))["mcpServers"])=={"other"},(left,r.stderr[-300:]))
q=m.time.strftime; m.time.strftime=lambda *a:".backup-same"; json.dump({"mcpServers":{},"n":1},open(cfg,"w")); m.write_config({"mcpServers":{},"n":2}); m.write_config({"mcpServers":{},"n":3}); m.write_config({"mcpServers":{},"n":4}); m.time.strftime=q
ok("backups in the same second are all kept",[json.load(open(cfg+".backup-same"+x))["n"] for x in ("","-2","-3")]==[1,2,3])
E={**os.environ,"XDG_CURRENT_DESKTOP":"KDE","XDG_SESSION_TYPE":"wayland","PATH":"/usr/bin:/bin"}; before=open(cfg).read()
r=subprocess.run([sys.executable,prog,"install"],capture_output=True,text=True,env=E); ok("missing parts: says what to type, changes nothing",r.returncode==1 and "sudo " in r.stderr and "Nothing was changed" in r.stderr and open(cfg).read()==before,r.stderr[-300:]); print("       ",r.stderr.strip().replace("\n"," / "))
r=subprocess.run([sys.executable,prog,"install"],capture_output=True,text=True,env={**E,"XDG_CURRENT_DESKTOP":"GNOME"}); ok("wrong desktop: clear sentence","needs the KDE Plasma desktop" in r.stderr and open(cfg).read()==before,r.stderr[-300:])
T=tempfile.mkdtemp(); open(T+"/systemctl","w").write("#!/bin/sh\necho XDG_CONFIG_DIRS=/home/x/.config/kdedefaults:/etc/xdg\necho XDG_MENU_PREFIX=plasma-\necho \"QT_X=\\$'a b'\"\necho MY_TOKEN=hunter2\n"); os.chmod(T+"/systemctl",0o755); open(T+"/h","w").write(m.HELPER)
r=subprocess.run(["bash",T+"/h","env"],capture_output=True,text=True,env={"PATH":T+":"+os.environ["PATH"],"HOME":T}).stdout.split("\n"); ok("the start helper passes on what KDE programs need, and nothing else","XDG_CONFIG_DIRS=/home/x/.config/kdedefaults:/etc/xdg" in r and "XDG_MENU_PREFIX=plasma-" in r and "QT_X=a b" in r and not any("hunter2" in x for x in r),r)
print(f"\n{n-len(bad)} of {n} passed",bad or "")
sys.exit(1 if bad else 0)
