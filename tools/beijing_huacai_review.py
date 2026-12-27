"""Build the internal BJ05 inspection page. Links to local evidence, never copies photos."""
from pathlib import Path
from html import escape
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/beijing_city/huacai"


def page():
    checks=json.loads((OUT/"checks.json").read_bytes())
    trial=json.loads((OUT/"trial.json").read_bytes())
    photo=(ROOT/trial["registered"]).resolve()
    if not photo.is_relative_to(ROOT/"refs") or not photo.is_file():
        raise ValueError("Expected a local reference")
    if not all((OUT/"still"/(name+".png")).exists() for name in checks["views"]):
        raise ValueError("Missing camera still")
    labels={"Approach":"驶近 · Y 10962","Seam":"接缝前 · Y 10994","ApproachSignal":"路口前 · Y 11036",
            "Exit":"越过路口 · Y 11101","Return":"对向回看华彩中心"}
    def frame(name,url):
        return f'<figure><a href="{escape(url)}"><img src="{escape(url)}" alt="{escape(name)}"></a><figcaption>{escape(name)}</figcaption></figure>'
    drive="".join(frame(label,"still/"+name+".png") for name,label in labels.items())
    main=frame("原街景 · WJ_03_axis · 2023 年 1 月",photo.as_uri())+frame("同登记机位 · 358.31° · 水平视场估计 86°","still/Ref_WJ_03_axis.png")
    clip='<video controls muted playsinline preload="metadata" poster="still/Seam.png" src="huacai.mp4"></video>' if (OUT/"huacai.mp4").exists() else ""
    text=f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>广顺北大街 · 华彩北接</title>
<style>body{{background:#0e2025;color:#eef5f2;font:16px/1.7 "Microsoft YaHei",sans-serif;max-width:1180px;margin:auto;padding:30px}}
a{{color:#8ce2c8}}h1{{font-size:28px;margin:16px 0 2px}}h2{{font-size:20px;margin:26px 0 6px}}p,figcaption{{color:#bdd2d2}}section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,425px),1fr));gap:16px}}img,video{{width:100%;border-radius:7px;display:block}}video{{max-width:896px;margin:auto}}figure{{margin:0}}figcaption{{font-size:14px;margin-top:3px}}article{{margin:20px 0;padding:14px;background:#18373d;border-radius:8px}}</style>
<a href="../index.html">← 北京工作台</a>　·　<a href="../../beijing_local/BJ04.html#wj-huacai-Ref_WJ_03_facade">南段旧版</a>　·　<a href="checks.json">静态检查原始记录</a>
<h1>望京华彩中心 → 广顺北大街与望京北路</h1>
<p>沿北行内侧车道观察 148 米，视高 1.65 米。车辆和行人静止，只有相机移动。关闭旧南段补景后，加载原始核心几何和独立北段。远景仅用于显示。</p>
{clip}
<article>检查了 {checks['ground']:,} 个路面点和 {checks['clearance']} 条净空射线，异常 {checks['count']}。包含路面端点和格界两侧，未测试 UE 碰撞、通行规则或实机帧时间。</article>
<h2>登记图与建模</h2><section>{main}</section>
<p>重点比较信号横臂、斑马线、左侧住宅层次、右侧斜角玻璃楼和中央绿化岛。车道宽度、建筑层高、灯杆及站位距离有估算，仍须第二实景点校正。原图仅供内部目视。</p>
<h2>路面接缝和转角</h2><section>{drive}</section>
<p>项目局部平面坐标，米。底图 <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors · ODbL</a>，Geofabrik 北京提取包。</p></html>"""
    (OUT/"index.html").write_text(text,"utf8")


if __name__=="__main__":
    page()
