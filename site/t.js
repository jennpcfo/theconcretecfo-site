/* Anonymous, first-party usage counts for theconcretecfo.com, and the Meta Pixel when it is on.

   - Events go to /api/event on this same site with navigator.sendBeacon. No cookies, nothing
     sent to anyone else, and never a name, email, phone or answer: only the event name, the
     page, a few labels (props), a random id for this browser tab's visit (sid), and the ad
     tags (utm_*, fbclid) the visitor arrived with. If sending fails, nothing happens.
   - Ad tags: on any page, utm_* and fbclid in the address are kept for the visit
     (sessionStorage) and added to every link to /check, so the lead form can save them.
   - Meta Pixel: loaded only when config.js has a pixelId. Empty pixelId = nothing from Facebook.

   Events: page_view, book_call_clicked {page, button} (any booking link, button = its
   data-cta), and from /check: check_started, check_step_<n>, example_viewed, lead_submitted,
   results_viewed. */
(function () {
  var W = window, D = document;
  var cfg = W.CFO_CONFIG || {};
  var TAGS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'fbclid'];

  function store(k, v) {
    try {
      if (v === undefined) return W.sessionStorage.getItem(k);
      W.sessionStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }

  /* Ad tags: from this page's address if it has any, otherwise from earlier in the visit. */
  var tags = {};
  try {
    var q = new URLSearchParams(W.location.search);
    q.forEach(function (v, k) {
      if (/^utm_[a-z0-9_]+$/i.test(k) || k === 'fbclid') tags[k] = String(v).slice(0, 300);
    });
  } catch (e) {}
  if (Object.keys(tags).length) store('cfo_utm', JSON.stringify(tags));
  else { try { tags = JSON.parse(store('cfo_utm') || '{}') || {}; } catch (e) { tags = {}; } }

  function utm() {
    var out = {};
    TAGS.forEach(function (k) { out[k] = ''; });
    for (var k in tags) if (Object.prototype.hasOwnProperty.call(tags, k)) out[k] = tags[k];
    return out;
  }

  /* A random id for this visit, kept only for this browser tab. */
  var sid = store('cfo_sid');
  if (!sid) {
    try { sid = W.crypto.randomUUID(); }
    catch (e) { sid = Date.now().toString(36) + Math.random().toString(36).slice(2, 10); }
    store('cfo_sid', sid);
  }

  function track(name, props) {
    try {
      var body = JSON.stringify({
        name: String(name), page: W.location.pathname, props: props || {},
        sid: sid, utm: utm(), ts: new Date().toISOString()
      });
      var sent = false;
      if (navigator.sendBeacon) sent = navigator.sendBeacon('/api/event', new Blob([body], {type: 'application/json'}));
      if (!sent && W.fetch) {
        W.fetch('/api/event', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: body, keepalive: true})
          .catch(function () {});
      }
    } catch (e) {}
  }

  /* Meta Pixel: the standard snippet, only when a pixel id is set in config.js. */
  var pixel = String(cfg.pixelId || '').trim();
  if (pixel && /^[0-9]+$/.test(pixel)) {
    /* eslint-disable */
    !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
    n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
    n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
    t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(W,D,'script',
    'https://connect.facebook.net/en_US/fbevents.js');
    /* eslint-enable */
    /* No automatic button and page scanning: the privacy page promises Meta never gets answers, names, emails or
       phones, so only PageView, Lead and BookCallClicked go to Meta, and nothing from the form. */
    W.fbq('set', 'autoConfig', false, pixel);
    W.fbq('init', pixel);
    W.fbq('track', 'PageView');
  } else {
    pixel = '';
  }
  function fb() {
    if (!pixel || !W.fbq) return;
    try { W.fbq.apply(null, arguments); } catch (e) {}
  }

  /* Carry the ad tags to the free check. */
  var qs = '';
  try {
    var p = new URLSearchParams();
    for (var k in tags) if (Object.prototype.hasOwnProperty.call(tags, k) && tags[k]) p.set(k, tags[k]);
    qs = p.toString();
  } catch (e) {}
  if (qs) {
    var links = D.querySelectorAll('a[href="/check"]');
    for (var i = 0; i < links.length; i++) links[i].setAttribute('href', '/check?' + qs);
  }

  /* Booking clicks, on any page, including buttons drawn later (the check's results). */
  D.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href^="https://calendar.app.google/"]') : null;
    if (!a) return;
    var props = {page: W.location.pathname, button: a.getAttribute('data-cta') || 'other'};
    track('book_call_clicked', props);
    fb('trackCustom', 'BookCallClicked', props);
  }, true);

  W.CFO = {track: track, utm: utm, fb: fb};

  var ref = '';
  try { if (D.referrer) ref = new URL(D.referrer).hostname; } catch (e) {}
  track('page_view', {ref: ref});
})();
