# -*- coding: utf-8 -*-
"""카드1+카드2 연결본 만들기 (y2k-card 폴더에서 실행: python src/build_linked.py)
linked/ = 카드1(site/) 을 맨 위에, 카드2(card2/site/) 를 linked/card2/ 에 복사.
미리보기: cd linked && python -m http.server 8000"""
import shutil, os, subprocess, sys
subprocess.run([sys.executable,'src/make_lcd_thumbs.py'],check=True)
if os.path.exists('linked'): shutil.rmtree('linked')
shutil.copytree('site','linked',ignore=shutil.ignore_patterns('layers.json','word.png'))
shutil.copytree('card2/site','linked/card2',ignore=shutil.ignore_patterns('layers.json','word.png'))
print('ok')
