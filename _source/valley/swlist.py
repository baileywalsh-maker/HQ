import re,os
p='/home/claude/hq/sw.js';s=open(p).read()
fs=sorted(f for f in os.listdir('/home/claude/hq/art/x') if '.' in f)
core=[x for x in re.findall(r"'(\./[^']+)'",re.search(r"const ASSETS = \[(.*?)\];",s,re.S).group(1)) if '/art/v/' not in x and '/art/w/' not in x and '/art/x/' not in x] if 'const ASSETS' in s else re.findall(r"'(\./[^']+)'",re.search(r"const CORE = \[(.*?)\];",s,re.S).group(1))
top=lambda l:"["+", ".join(f"'{x}'" for x in l)+"]"
new=f"const CORE = {top(core)};\nconst ART = {top(['./art/x/'+f for f in fs])};\n"
s=re.sub(r"const ASSETS = \[.*?\];\n",lambda m:new,s,flags=re.S) if 'const ASSETS' in s else re.sub(r"const CORE = .*?\];\nconst ART = .*?\];\n",lambda m:new,s,flags=re.S)
open(p,'w').write(s)
