"""Capture a page as a tall high-res screenshot + bounding boxes of key phrases.
usage: python -I capture.py <url> <out.png> <phrase> [<phrase> ...]
"""
import json, sys
from playwright.sync_api import sync_playwright

url, out, phrases = sys.argv[1], sys.argv[2], sys.argv[3:]
JS = """
(phrases) => {
  const res = {};
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const nodes = []; let n; while ((n = walker.nextNode())) nodes.push(n);
  for (const p of phrases) {
    const low = p.toLowerCase();
    for (const node of nodes) {
      const t = node.textContent; const i = t.toLowerCase().indexOf(low);
      if (i < 0) continue;
      const r = document.createRange(); r.setStart(node, i); r.setEnd(node, i + p.length);
      const rects = [...r.getClientRects()].map(b => ({x: b.x + scrollX, y: b.y + scrollY, w: b.width, h: b.height}));
      if (rects.length && rects[0].w > 0) { res[p] = rects; break; }
    }
  }
  return res;
}
"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge")
    ctx = b.new_context(viewport={"width": 900, "height": 1600}, device_scale_factor=2,
                        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36")
    pg = ctx.new_page()
    pg.goto(url, wait_until="commit", timeout=120000); pg.wait_for_selector("body", timeout=90000)
    pg.wait_for_timeout(9000)
    # decline / close consent banners and popups, most privacy-preserving first
    for label in ["Reject all", "Reject", "Decline", "Only necessary", "Necessary only", "Reject additional cookies", "No thanks", "Close", "×"]:
        try:
            btn = pg.get_by_role("button", name=label, exact=False).first
            if btn.is_visible(timeout=500): btn.click(timeout=1500); pg.wait_for_timeout(600)
        except Exception: pass
    pg.add_style_tag(content="[id*=cookie-banner],[class*=cookie-banner],[id*=onetrust],[class*=cc-window],iframe[src*=doubleclick],ins.adsbygoogle{display:none!important}")
    print("title:", pg.title())
    pg.evaluate("""() => {
      for (const el of [...document.querySelectorAll('body *')]) {
        const cs = getComputedStyle(el);
        if ((cs.position === 'fixed' || cs.position === 'sticky') ) {
          const r = el.getBoundingClientRect();
          if (r.width * r.height > innerWidth * innerHeight * 0.25 || +cs.zIndex > 1000) el.remove();
        }
      }
      for (const el of [document.documentElement, document.body]) { el.style.overflow='visible'; el.style.filter='none'; }
      document.querySelectorAll('[style*=blur],[class*=blur]').forEach(e=>e.style.filter='none');
    }""")
    pg.wait_for_timeout(800)
    boxes = pg.evaluate(JS, phrases)
    h = pg.evaluate("document.documentElement.scrollHeight")
    pg.set_viewport_size({"width": 900, "height": min(h, 9000)})
    pg.wait_for_timeout(800)
    import base64
    cdp = ctx.new_cdp_session(pg)
    data = cdp.send("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True, "clip": {"x":0,"y":0,"width":900,"height":min(h,9000),"scale":2}})["data"]
    open(out, "wb").write(base64.b64decode(data))
    json.dump({"url": url, "width": 900, "scale": 2, "boxes": boxes}, open(out + ".json", "w"), indent=1)
    print(out, "height", h, "found", list(boxes.keys()), "missing", [p for p in phrases if p not in boxes])
    b.close()
