// 기기 힘 가늠 : 2 좋게, 1 가볍게, 0 가장 가볍게(아이북 같은 저사양 노트북과 태블릿)
export function tier(q) {
  let n = ''; tier.gl = true; try { const g = document.createElement('canvas').getContext('webgl2'); tier.gl = !!g; const e = g.getExtension('WEBGL_debug_renderer_info'); n = g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER) || ''; g.getExtension('WEBGL_lose_context')?.loseContext(); } catch { }
  const mem = navigator.deviceMemory || 8, cpu = navigator.hardwareConcurrency || 4, touch = matchMedia('(pointer:coarse)').matches; tier.gpu = n;
  if (q === 'high') return 2; if (q === 'lite') return 1; if (q === 'min') return 0;
  if (/NVIDIA|GeForce|RTX|GTX|Radeon.{0,8}(RX|Pro)|Apple M\d|Arc\W/i.test(n) && !touch && mem >= 8) return 2;
  if (/Apple/i.test(n)) return 1; if (mem <= 4 || cpu <= 4 && !touch || /HD Graphics|UHD Graphics(?!.{0,4}(7[37]0))|Mali-(G5[127]|T|4)|Adreno.{0,6}(5\d\d|6[01]\d)|PowerVR|SwiftShader|Basic Render/i.test(n)) return 0; return 1;
}
