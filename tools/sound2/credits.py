import json,os; os.chdir('/home/claude/night-survey'); M=json.load(open('sound/sounds.json')); seen={}
for k,m in M.items():
    for t,a,u,l in m['src']: seen.setdefault((t,a,u,l),[]).append(m['t'])
rows=[(t,a.replace('%20',' '),u,l,w) for (t,a,u,l),w in seen.items()]+[('Engineering II Atrium (복도 울림 측정값)','itsmusician / IR-Library','https://github.com/itsmusician/IR-Library','MIT',['실내 소리의 울림'])]
md='# 출처\n\n## 소리\n\n모두 실제 녹음이거나 공개된 게임용 음원이다. 자르기, 음량 맞추기, 앞뒤 다듬기, 실내 울림 더하기만 했다 (`tools/sound2/pack.py`).\nCC0는 표시 의무가 없지만 함께 적는다. CC BY는 만든 사람을 꼭 적어야 하므로 이 표를 지우지 않는다.\n\n| 제목 | 만든 사람 | 조건 | 쓰인 곳 |\n|---|---|---|---|\n'+'\n'.join(f"| [{t.replace('|','/')}]({u}) | {a} | {l} | {', '.join(dict.fromkeys(w))} |" for t,a,u,l,w in sorted(rows,key=lambda r:(r[3]=='CC0',r[0])))+'\n\n## 그 밖\n\n- 사람 몸의 바탕 형체: MakeHuman (CC0)\n- 3D: three.js (MIT), meshoptimizer (MIT)\n- 접속: PeerJS (MIT), MQTT.js (MIT), qrcode-generator (MIT)\n- 글꼴: 송명 (SIL OFL)\n'
open('CREDITS.md','w').write(md); print(len(rows),{r[3] for r in rows})
