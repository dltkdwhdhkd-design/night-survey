W=$1;shift; H=$1;shift; cd /home/claude/gh; timeout 500 python3 shot.py ${W}x${H} ${Q:-high} "$@" 2>&1 | tail -12; python3 - $W $H "$@" <<'P'
import sys; from PIL import Image
W,H=int(sys.argv[1]),int(sys.argv[2]); k=[a.split(':')[0] for a in sys.argv[3:]]; c=Image.new('RGB',(W*len(k),H)); [c.paste(Image.open(f's_{x}.png').convert('RGB'),(W*i,0)) for i,x in enumerate(k)]; c.save('c.png')
P
