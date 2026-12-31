// 지금 날씨. Open-Meteo(무료, 비상업용, 키 없음)에서 받아 방에 전한다. 실패하면 시간만 반영된다.
(() => {
const URL_ = 'https://api.open-meteo.com/v1/forecast?latitude=37.6&longitude=126.6&current=weather_code,cloud_cover,wind_speed_10m&timezone=Asia%2FSeoul', KEEP = 15 * 60e3;
// WMO 날씨 코드 -> 방에 쓰는 값 (0에서 1)
const amount = (c) => ({ 51: .25, 53: .4, 55: .55, 56: .3, 57: .5, 61: .45, 63: .7, 65: 1, 66: .45, 67: .9, 80: .5, 81: .75, 82: 1, 95: .8, 96: .9, 97: 1, 99: 1 })[c] ?? 0;
const flakes = (c) => ({ 71: .4, 73: .7, 75: 1, 77: .35, 85: .5, 86: 1 })[c] ?? 0;
window.toWeather = (code, cloud = 0, wind = 0) => { const rain = amount(code), snow = flakes(code), fog = code === 45 || code === 48 ? 1 : 0; return { cloud: rain || snow || fog ? 1 : Math.min(1, cloud / 100), rain, snow, fog, thunder: code >= 95 ? 1 : 0, wind: Math.min(1, wind / 45) }; };
const tell = (w, ok) => dispatchEvent(new CustomEvent('weather', { detail: { w, ok } }));
async function get() {
  try {
    let c; try { c = JSON.parse(sessionStorage.weather); } catch {}
    if (!c || Date.now() - c.at > KEEP) {
      const r = await fetch(URL_, { signal: AbortSignal.timeout(8000), referrerPolicy: 'no-referrer' }); if (!r.ok) throw 0;
      const n = (await r.json()).current; if (typeof n?.weather_code !== 'number') throw 0;
      c = { at: Date.now(), code: n.weather_code, cloud: n.cloud_cover ?? 0, wind: n.wind_speed_10m ?? 0 }; try { sessionStorage.weather = JSON.stringify(c); } catch {}
    }
    tell(toWeather(c.code, c.cloud, c.wind), true);
  } catch { tell(null, false); }
}
get(); setInterval(() => document.hidden || get(), KEEP); document.addEventListener('visibilitychange', () => document.hidden || get());
})();
