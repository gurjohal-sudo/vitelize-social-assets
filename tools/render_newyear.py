"""New Year partner campaign graphics (Dec 2026 to Jan 2027), 1080x1350, webinar v2 design language with a partner footer."""
import json, sys, datetime, pathlib
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).parent.resolve()
PH=HERE/'photos'
TEAL="#4FC3B5"; FIELD="#0C3A36"; INK="#0B1F1D"
CSS=f"""
@font-face{{font-family:J;font-weight:500;src:url(file://{HERE}/fonts_jakarta/plus-jakarta-sans-latin-500-normal.woff2)}}
@font-face{{font-family:J;font-weight:700;src:url(file://{HERE}/fonts_jakarta/plus-jakarta-sans-latin-700-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(file://{HERE}/fonts_jakarta/plus-jakarta-sans-latin-800-normal.woff2)}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{font-family:J,sans-serif;color:#fff;background:{FIELD};position:relative}}
.bg{{position:absolute;inset:0;background-size:cover;background-position:center;filter:grayscale(1) contrast(1.08) brightness(.9)}}
.wash{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(12,58,54,.55) 0%,rgba(12,58,54,.72) 45%,rgba(8,36,33,.96) 100%);mix-blend-mode:normal}}
.tint{{position:absolute;inset:0;background:{FIELD};mix-blend-mode:color;opacity:.75}}
.grain{{position:absolute;inset:0;opacity:.10;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='200' height='200' filter='url(%23n)'/></svg>")}}
.top{{position:absolute;left:64px;right:64px;top:60px;display:flex;justify-content:space-between;align-items:center}}
.top img{{height:46px}}
.eyebrow{{font-weight:700;font-size:21px;letter-spacing:.2em;text-transform:uppercase;color:{TEAL};display:flex;align-items:center;gap:16px}}
.eyebrow:before{{content:"";width:34px;height:3px;background:{TEAL}}}
.main{{position:absolute;left:64px;right:64px}}
h1{{font-weight:800;letter-spacing:-.032em;word-spacing:.05em;line-height:1}}
h1 em{{font-style:normal;color:{TEAL}}}
.sub{{font-weight:500;font-size:34px;line-height:1.35;color:rgba(255,255,255,.86);letter-spacing:-.01em}}
.foot{{position:absolute;left:64px;right:64px;bottom:54px}}
.rail{{display:flex;gap:7px;margin-bottom:20px}}
.rail i{{display:block;height:7px;flex:1;border-radius:2px;background:rgba(255,255,255,.22)}}
.rail i.on{{background:{TEAL}}}
.row{{display:flex;justify-content:space-between;align-items:baseline}}
.row b{{font-weight:800;font-size:25px;letter-spacing:.06em;text-transform:uppercase}}
.row span{{font-weight:700;font-size:25px;letter-spacing:.04em;color:{TEAL}}}
.fine{{margin-top:14px;font-size:14px;color:rgba(255,255,255,.5);font-weight:500;letter-spacing:.02em}}
.num{{white-space:nowrap;font-weight:800;letter-spacing:-.06em;line-height:.8}}
.step{{display:flex;gap:30px;align-items:baseline;padding:30px 0;border-top:2px solid rgba(255,255,255,.18)}}
.step small{{font-weight:800;font-size:30px;color:{TEAL};letter-spacing:.08em;min-width:56px}}
.step div{{font-weight:800;font-size:52px;letter-spacing:-.03em;line-height:1.08}}
.step p{{font-weight:500;font-size:30px;color:rgba(255,255,255,.72);margin-top:8px;letter-spacing:-.005em}}
.light{{background:#F1F5F4;color:{INK}}}
.light h1 em{{color:#0B7A70}}
.light .eyebrow{{color:#0B7A70}} .light .eyebrow:before{{background:#0B7A70}}
.light .sub{{color:#3A4A48}}
.light .rail i{{background:#C9D6D3}} .light .rail i.on{{background:#0B7A70}}
.light .row span{{color:#0B7A70}} .light .fine{{color:#6C7C7A}}
.portrait{{position:absolute;left:0;right:0;top:0;height:760px;background-size:cover;background-position:center top;filter:grayscale(1) contrast(1.12)}}
.pwash{{position:absolute;left:0;right:0;top:0;height:760px;background:linear-gradient(180deg,rgba(8,36,33,.85) 0%,rgba(12,58,54,.1) 28%,rgba(12,58,54,.1) 60%,{FIELD} 100%)}}
.pt{{position:absolute;left:0;right:0;top:0;height:760px;background:{FIELD};mix-blend-mode:color;opacity:.75}}
.chip{{display:inline-block;background:#fff;border-radius:10px;padding:10px 16px}}
.chip img{{height:56px;display:block}}
.opt{{display:flex;gap:26px;align-items:center;padding:28px 0;border-top:2px solid rgba(11,31,29,.14)}}
.opt small{{font-weight:800;font-size:34px;color:#0B7A70;min-width:48px}}
.opt div{{font-weight:800;font-size:56px;letter-spacing:-.03em}}
"""
def rail(days_left,total=15,light=False):
    done=total-days_left
    return '<div class="rail">'+''.join(f'<i class="{"on" if i>=done else ""}"></i>' for i in range(total))+'</div>'
def foot(d,fine=True):
    fn=d.get("fine","Clinical services are provided by licensed clinicians where clinically appropriate. Available in eligible U.S. states.")
    return f'''<div class="foot"><div class="rail">{"".join('<i class="on"></i>' if i<d.get("rail",3) else '<i></i>' for i in range(12))}</div><div class="row"><b>Partner with Vitelize</b><span>Comment PARTNER</span></div>
    <div class="fine">{fn}</div></div>'''
def top(d,light=False):
    logo="logo-white.png"
    return f'<div class="top"><img src="file://{HERE}/{logo}" {"style=filter:brightness(0)saturate(100%);" if False else ""}><div class="eyebrow">{d["eyebrow"]}</div></div>'
def html(d):
    L=d["layout"]; body=""
    if L=="photo":
        body=f'''<div class="bg" style="background-image:url(file://{PH/d["photo"]})"></div><div class="tint"></div><div class="wash"></div><div class="grain"></div>
        <div class="top"><img src="file://{HERE}/logo-white.png"><div class="eyebrow">{d["eyebrow"]}</div></div>
        <div class="main" style="bottom:250px"><h1 style="font-size:{d.get("fs",112)}px">{d["headline"]}</h1>{('<p class="sub" style="margin-top:30px;max-width:900px">'+d["sub"]+'</p>') if d.get("sub") else ""}</div>{foot(d)}'''
    elif L=="stat":
        body=f'''<div class="grain"></div><div class="top"><img src="file://{HERE}/logo-white.png"><div class="eyebrow">{d["eyebrow"]}</div></div>
        <div class="main" style="top:200px"><div class="num" style="font-size:{d.get("nfs",330)}px;color:{TEAL}">{d["big"]}</div>
        <h1 style="font-size:{d.get("fs",74)}px;margin-top:80px">{d["headline"]}</h1>
        <p class="sub" style="margin-top:34px">{d["sub"]}</p><p style="margin-top:26px;font-size:17px;color:rgba(255,255,255,.5);font-weight:500">{d.get("source","")}</p></div>{foot(d)}'''
    elif L=="portrait":
        body=f'''<div class="portrait" style="background-image:url(file://{HERE}/{d["img"]});background-position:{d.get("pos","center 20%")}"></div><div class="pt"></div><div class="pwash"></div><div class="grain"></div>
        <div class="top"><img src="file://{HERE}/logo-white.png"><div class="eyebrow">{d["eyebrow"]}</div></div>
        {('<div style="position:absolute;right:64px;top:640px" class="chip"><img src="file://'+str(HERE)+'/corelogo.png"></div>') if d.get("core") else ""}
        <div class="main" style="top:700px"><div style="font-weight:700;font-size:24px;letter-spacing:.14em;text-transform:uppercase;color:{TEAL};margin-bottom:18px">{d["name"]}</div>
        <h1 style="font-size:{d.get("fs",84)}px">{d["headline"]}</h1><p class="sub" style="margin-top:26px;font-size:30px;max-width:930px">{d["sub"]}</p></div>{foot(d)}'''
    elif L=="steps":
        st="".join(f'<div class="step"><small>{n}</small><div>{t}{("<p>"+s+"</p>") if s else ""}</div></div>' for n,t,s in d["steps"])
        body=f'''<div class="grain"></div><div class="top"><img src="file://{HERE}/logo-white.png"><div class="eyebrow">{d["eyebrow"]}</div></div>
        <div class="main" style="top:190px"><h1 style="font-size:{d.get("fs",100)}px;margin-bottom:46px">{d["headline"]}</h1>{st}</div>{foot(d)}'''
    elif L=="compare":
        left="".join(f'<li>{x}</li>' for x in d["left"]); right="".join(f'<li>{x}</li>' for x in d["right"])
        body=f'''<div class="grain"></div><div class="top"><img src="file://{HERE}/logo-white.png"><div class="eyebrow">{d["eyebrow"]}</div></div>
        <style>.cmp{{display:flex;gap:28px;margin-top:44px}}.col{{flex:1;border-radius:18px;padding:34px 32px}}.col h3{{font-weight:800;font-size:30px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:22px}}
        .col ul{{list-style:none}}.col li{{font-weight:600;font-size:29px;line-height:1.25;padding:13px 0;border-top:1px solid rgba(255,255,255,.14)}}
        .l{{background:rgba(255,255,255,.05)}}.l h3{{color:rgba(255,255,255,.6)}}.l li{{color:rgba(255,255,255,.5);text-decoration:line-through;text-decoration-color:#F16422;text-decoration-thickness:3px}}
        .r{{background:rgba(79,195,181,.14);border:2px solid {TEAL}}}.r h3{{color:{TEAL}}}.r li{{color:#fff}}</style>
        <div class="main" style="top:170px"><h1 style="font-size:{d.get("fs",84)}px">{d["headline"]}</h1>
        <div class="cmp"><div class="col l"><h3>{d["lh"]}</h3><ul>{left}</ul></div><div class="col r"><h3>{d["rh"]}</h3><ul>{right}</ul></div></div></div>{foot(d)}'''
    elif L=="poll":
        opts="".join(f'<div class="opt"><small>{k}</small><div>{v}</div></div>' for k,v in d["opts"])
        body=f'''<div class="light" style="position:absolute;inset:0"></div><div class="top"><img src="file://{HERE}/logo-white.png" style="filter:none;mix-blend-mode:normal;background:{FIELD};padding:8px 14px;border-radius:8px;height:62px"><div class="eyebrow" style="color:#0B7A70"><span style="display:none"></span>{d["eyebrow"]}</div></div>
        <div class="main" style="top:200px;color:{INK}"><h1 style="font-size:{d.get("fs",100)}px;color:{INK};margin-bottom:44px">{d["headline"]}</h1>{opts}</div>{foot(d)}'''
        body=body.replace('<body','<body')
    return f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{"light" if L=="poll" else ""}">{body}</body></html>'
def main(spec,out):
    specs=json.load(open(spec)); out=pathlib.Path(out).resolve(); out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={"width":1080,"height":1350})
        for d in specs:
            f=out/"_t.html"; f.write_text(html(d)); pg.goto(f"file://{f}"); pg.wait_for_timeout(250)
            pg.screenshot(path=str(out/f'{d["id"]}.png')); print(d["id"])
        b.close()
if __name__=="__main__": main(sys.argv[1],sys.argv[2])
