/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* DipMapper dive conditions (24.9.49): seven days of waves and wind for a dive or snorkel site and the latest water temperature.
   Requests go through dm-compliance.js: waves from NOAA WAVEWATCH III (PacIOOS ERDDAP, public domain), water temperature from
   NOAA Coral Reef Watch (public domain), wind and rain from MET Norway (CC BY 4.0). Rule-of-thumb verdict per day, wetsuit advice.
   Forecasts are model values, not measurements; underwater visibility is not forecast by any public model and is not shown. */
(function (W) {
  var D = document, H = 36e5;
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function n(v) { return typeof v === 'number' && isFinite(v) ? v : null; }
  function dir(d) { return d == null ? '' : ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'][Math.round(((d % 360) + 360) % 360 / 45) % 8]; }
  function cache(k, v) {
    try {
      if (v === undefined) { var c = JSON.parse(sessionStorage.getItem(k) || 'null'); return c && Date.now() - c.t < 3 * H ? c : null; }
      sessionStorage.setItem(k, JSON.stringify({ t: Date.now(), v: v }));
    } catch (e) { return null; }
  }
  function get(u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  function suit(t) {
    if (t == null) return '';
    if (t < 10) return 'drysuit or 7 mm with hood and gloves';
    if (t < 16) return '7 mm wetsuit, hood and gloves';
    if (t < 20) return '7 mm or semi-dry';
    if (t < 24) return '5 mm wetsuit';
    if (t < 27) return '3 mm wetsuit';
    return '3 mm shorty or a rash vest';
  }
  /* rule of thumb from waves and wind only – currents, surge and visibility are not part of it */
  function verdict(kind, wave, wind, gust) {
    var w = wave == null ? 0 : wave, g = gust == null ? wind || 0 : gust;
    if (kind === 'snorkel') return w <= 0.6 && (wind || 0) <= 20 ? 2 : w <= 1.0 && (wind || 0) <= 30 ? 1 : 0;
    return w <= 1.2 && g <= 40 ? 2 : w <= 2.0 && g <= 55 ? 1 : 0;
  }
  var VL = ['Rough', 'Fair', 'Good'], VC = ['dcV0', 'dcV1', 'dcV2'];
  function byDay(time, vals, fn) {
    var o = {}; if (!time || !vals) return o;
    time.forEach(function (t, i) { var v = vals[i]; if (v == null || !isFinite(v)) return; var d = String(t).slice(0, 10); (o[d] = o[d] || []).push(v); });
    Object.keys(o).forEach(function (d) { o[d] = fn(o[d]); }); return o;
  }
  function vecDir(a) { var x = 0, y = 0; a.forEach(function (d) { x += Math.cos(d * Math.PI / 180); y += Math.sin(d * Math.PI / 180); }); return (Math.atan2(y, x) * 180 / Math.PI + 360) % 360; }
  function render(box, cfg, sea, wx, at) {
    var live = box.querySelector('.dcLive');
    var wd = (wx && wx.daily) || {}, sd = (sea && sea.daily) || {}, sh = (sea && sea.hourly) || {}, wh = (wx && wx.hourly) || {};
    var days = (wd.time || sd.time || []).slice(0, 7);
    if (!days.length) { live.innerHTML = '<p class="dcNote">The forecast services did not answer just now – the season and sightings below still apply. Try again in a few minutes.</p>'; return; }
    var wave = {}, per = byDay(sh.time, sh.wave_period, function (a) { return Math.max.apply(0, a); });
    (sd.time || []).forEach(function (d, i) { var v = n(sd.wave_height_max[i]); if (v !== null) wave[d] = v; });
    var hasSea = Object.keys(wave).length > 0;
    var wdir = byDay(wh.time, wh.wind_direction_10m, vecDir);
    var wi = {}; (wd.time || []).forEach(function (d, i) { wi[d] = i; });
    var cards = days.map(function (d, k) {
      var i = wi[d], wv = hasSea && d in wave ? wave[d] : null, pp = d in per ? per[d] : null;
      var wind = i != null && wd.wind_speed_10m_max ? n(wd.wind_speed_10m_max[i]) : null, gust = i != null && wd.wind_gusts_10m_max ? n(wd.wind_gusts_10m_max[i]) : null;
      var rain = i != null && wd.precipitation_sum ? n(wd.precipitation_sum[i]) : null;
      var day = new Date(d + 'T12:00:00Z').toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', timeZone: 'UTC' });
      var ok = wv !== null && wind !== null;
      var vs = ok ? verdict(cfg.k, wv, wind, gust) : null, vd = ok ? verdict(cfg.k === 'snorkel' ? 'dive' : 'snorkel', wv, wind, gust) : null;
      return '<li class="dcD' + (k === 0 ? ' dcNow' : '') + '"><b>' + (k === 0 ? 'Today' : E(day)) + '</b>' +
        (wv !== null ? '<span class="dcT"><i>Waves</i> ' + wv.toFixed(1) + ' m</span>' + (pp !== null ? '<span><i>Period</i> ' + Math.round(pp) + ' s</span>' : '') : (hasSea ? '<span><i>Waves</i> –</span>' : '')) +
        (wind !== null ? '<span><i>Wind</i> ' + Math.round(wind) + (gust !== null ? '–' + Math.round(gust) : '') + ' km/h ' + (d in wdir ? dir(wdir[d]) : '') + '</span>' : '') +
        (rain !== null && rain >= 1 ? '<span><i>Rain</i> ' + Math.round(rain) + ' mm</span>' : '') +
        (vs !== null ? '<em class="' + VC[vs] + '">' + (cfg.k === 'snorkel' ? 'Snorkel' : 'Dive') + ': ' + VL[vs] + '</em><em class="' + VC[vd] + ' dcSec">' + (cfg.k === 'snorkel' ? 'Boat dive' : 'Snorkel') + ': ' + VL[vd] + '</em>' : '') + '</li>';
    }).join('');
    var t0 = sea && sea.current ? n(sea.current.sea_surface_temperature) : null, head = '';
    if (t0 !== null) head += '<p class="dcSuit"><b>Water about ' + t0.toFixed(0) + ' °C</b> at the surface (latest satellite analysis) – usually ' + E(suit(t0)) + '. Deeper water is often colder below a thermocline.</p>';
    if (!hasSea) head += '<p class="dcNote">' + (cfg.sea === 0 ? 'Fresh water: sea wave and sea-temperature models do not apply here, so only the weather above it is shown.' : 'No wave model covers this water (a very sheltered bay or inland water), so waves and sea temperature are not shown – only the weather above it.') + '</p>';
    live.innerHTML = head + '<ol class="dcDays">' + cards + '</ol><p class="dcNote">' + (hasSea ? 'Verdicts are a rule of thumb from waves and wind only (' + (cfg.k === 'snorkel' ? 'snorkel: good up to 0.6 m waves and 20 km/h wind' : 'boat dive: good up to 1.2 m waves and 40 km/h gusts') + '); currents, surge and visibility are not included. ' : '') +
      'Forecast fetched ' + new Date(at).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) + '; from day 4 onwards forecasts are less certain.</p>';
  }
  function go(box) {
    if (box._dc) return; box._dc = 1;
    var cfg; try { cfg = JSON.parse(box.getAttribute('data-dc')); } catch (e) { return; }
    var q = 'latitude=' + cfg.la.toFixed(3) + '&longitude=' + cfg.lo.toFixed(3), key = 'dm_dc_' + q;
    var c = cache(key);
    if (c) return render(box, cfg, c.v.s, c.v.w, c.t);
    Promise.all([
      cfg.sea === 0 ? Promise.resolve(null) : get('https://marine-api.open-meteo.com/v1/marine?' + q + '&daily=wave_height_max&hourly=wave_height,wave_period&current=sea_surface_temperature&forecast_days=7&timezone=auto').catch(function () { return null; }),
      get('https://api.open-meteo.com/v1/forecast?' + q + '&daily=wind_speed_10m_max,wind_gusts_10m_max,precipitation_sum&hourly=wind_direction_10m&forecast_days=7&timezone=auto').catch(function () { return null; })
    ]).then(function (r) { if (r[0] || r[1]) cache(key, { s: r[0], w: r[1] }); render(box, cfg, r[0], r[1], Date.now()); });
    if (!W.DMTide && cfg.tv && !D.querySelector('script[src^="/dm-tide.js"]')) { var s = D.createElement('script'); s.src = '/dm-tide.js?v=' + cfg.tv; s.defer = true; D.head.appendChild(s); }
  }
  function init() {
    var L = D.querySelectorAll('.dmDiveC');
    if (!L.length) return;
    if ('IntersectionObserver' in W) {
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); go(e.target); } }); }, { rootMargin: '400px' });
      [].forEach.call(L, function (b) { io.observe(b); });
    } else [].forEach.call(L, go);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})(window);
