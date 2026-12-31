# 올리기 전에 돌린다 : 파일마다 지문을 적어 두면, 들어온 기기가 바뀐 것만 새로 받는다
import hashlib,json,glob
F=['index.html','style.css']+sorted(glob.glob('src/*.js'))+['models/bld/map.json']+sorted(glob.glob('models/ghost1/*.glb'))+['models/ghost1/ghost1.json']
json.dump({f:hashlib.sha1(open(f,'rb').read()).hexdigest()[:10] for f in F},open('ver.json','w'),separators=(',',':'))
