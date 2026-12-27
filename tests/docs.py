# The guide, the front page and the changelog must name the checksum of exactly this program, or nobody could install it
import sys,os,re,hashlib
here=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); prog=os.path.abspath(sys.argv[1]); bad=[]
real=hashlib.sha256(open(prog,"rb").read()).hexdigest(); ver=re.search(r'^VERSION = "(.+)"',open(prog).read(),re.M)[1]; rd=lambda p:open(os.path.join(here,p)).read()
def ok(t,c): print("  "+("ok  " if c else "FAIL"),t); c or bad.append(t)
for p in ("README.md","docs/EASY-GUIDE.md"):
    ok(p+": the install step has the right checksum",re.findall(r'echo "([0-9a-f]{64})  \$HOME/penguinhands\.py" \| sha256sum -c && python3 ~/penguinhands\.py install',rd(p))==[real])
top=rd("CHANGELOG.md").split("\n## ")[1]; ok("CHANGELOG.md: this version is on top",top.startswith(ver+" ")); ok("CHANGELOG.md: right checksum",real in top)
for d in ["."]+["docs"]:
    for f in os.listdir(os.path.join(here,d)):
        if f.endswith(".md"):
            for link in re.findall(r'\]\((?!https?:|#|mailto:)([^)#]+)',rd(os.path.join(d,f))): ok(f"{f}: link {link}",os.path.exists(os.path.join(here,d,link)))
print("FAILED" if bad else "passed"); sys.exit(1 if bad else 0)
