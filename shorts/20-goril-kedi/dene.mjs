// node dene.mjs <ilk> <son>  → her tohum için ayar ve sonuç (JSON satırları)
import { Sim, cek } from './sim.js'; const [a, b] = process.argv.slice(2).map(Number);
for (let i = a; i < b; i++) { const p = cek(i), s = new Sim(i, p); while (!s.bitti) s.adim(); console.log(JSON.stringify({ i, kazanan: s.gorilKalan ? 'goril' : 'kedi', sure: +s.t.toFixed(1), goril: s.gorilKalan, kedi: s.kediKalan, ...Object.fromEntries(Object.entries(p).map(([k, v]) => [k, +v.toFixed(2)])) })); }
