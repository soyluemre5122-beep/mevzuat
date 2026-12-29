// node dene.mjs <ilk> <son>
import { Sim, cek } from './sim.js'; const [a, b] = process.argv.slice(2).map(Number);
for (let i = a; i < b; i++) { const p = cek(i), s = new Sim(i, p); while (!s.bitti) s.adim(); console.log(JSON.stringify({ i, kazanan: s.kal[0] && s.kal[1] ? 'yok' : s.kal[0] ? 'ayi' : 'aslan', sure: +s.t.toFixed(1), ayi: s.kal[0], aslan: s.kal[1], ...Object.fromEntries(Object.entries(p).map(([k, v]) => [k, +v.toFixed(2)])) })); }
