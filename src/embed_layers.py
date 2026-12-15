# -*- coding: utf-8 -*-
"""site/layers.json 내용을 site/index.html 의 `const LAY=...;` 줄에 다시 넣는다. (프로젝트 루트에서 실행)"""
import json
p='site/index.html'; s=open(p,encoding='utf-8').read()
a=s.index("const LAY="); b=s.index(";\n",a)
s=s[:a]+"const LAY="+json.dumps(json.load(open('site/layers.json',encoding='utf-8')))+s[b:]
open(p,'w',encoding='utf-8').write(s); print('ok')
