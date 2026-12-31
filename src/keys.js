// 키 설정 : 할 일마다 키 하나. 화살표와 엔터는 늘 함께 듣는다
export const ACTS = [['up', '앞으로', 'KeyW'], ['down', '뒤로', 'KeyS'], ['left', '왼쪽', 'KeyA'], ['right', '오른쪽', 'KeyD'], ['run', '달리기', 'ShiftLeft'], ['act', '문 열기, 만지기, 숨기', 'KeyE'], ['use', '장비 쓰기', 'KeyF'], ['put', '장비 놓기', 'KeyG'], ['throw', '장비 던지기', 'KeyQ'], ['torch', '손전등', 'KeyT'], ['note', '수첩', 'KeyJ'], ['s1', '장비 1', 'Digit1'], ['s2', '장비 2', 'Digit2'], ['s3', '장비 3', 'Digit3']];
const ALSO = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', ShiftRight: 'run', Space: 'act', Enter: 'act', NumpadEnter: 'act', Tab: 'note' }, NM = { Space: '스페이스', ShiftLeft: 'Shift', ShiftRight: '오른쪽 Shift', Enter: '엔터', NumpadEnter: '숫자판 엔터', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', Backquote: '`', Minus: '-', Equal: '=', BracketLeft: '[', BracketRight: ']', Semicolon: ';', Quote: "'", Comma: ',', Period: '.', Slash: '/', Backslash: '\\', CapsLock: 'Caps Lock', Tab: 'Tab', Backspace: '지우기' };
export const label = c => NM[c] || c.replace(/^Key|^Digit/, '').replace('Numpad', '숫자판 ');
export class Keys {
  constructor(opt) { this.opt = opt; this.build(); }
  code(a) { return this.opt.keys?.[a] || ACTS.find(k => k[0] === a)[2]; } name(a) { return label(this.code(a)); }
  build() { this.map = { ...ALSO }; for (const [a] of ACTS) this.map[this.code(a)] = a; }
  // 브라우저가 쓰는 키(Esc, Ctrl, Alt, F1~F12)는 받지 않는다. 이미 쓰는 키면 서로 바꾼다
  set(a, c) { if (/^(Escape|Control|Alt|Meta|F\d|ContextMenu|Lang|Convert|NonConvert|KanaMode|HanguL)/i.test(c) || !c) return false; const k = this.opt.keys ||= {}, o = ACTS.find(q => q[0] !== a && this.code(q[0]) === c); if (o) k[o[0]] = this.code(a); k[a] = c; this.build(); return true; }
  reset() { delete this.opt.keys; this.build(); }
}
