set -e; cd /home/claude/gh; O=/home/claude/night-survey/models/ghost1; pk(){ (cd /tmp/t3; npx gltfpack -i /home/claude/gh/out/ghost1$1.glb -o $O/ghost1$1.glb -cc -kn -ke -km -kv -vpf -vtf -vn 10 >/dev/null); }
[ "$1" = robe ] && python3 robe.py 120 2>&1 | tail -1; python3 hairtex.py; python3 parts.py | grep bones; [ "$2" = ao ] && python3 ao.py 2>&1 | grep -c . ; python3 glb.py | tail -1; cp out/*.webp out/ghost1.json $O/; pk ""
if [ "$1" = lite ]; then export LITE=1; python3 parts.py | grep bones; python3 glb.py | tail -1; pk -lite; fi
