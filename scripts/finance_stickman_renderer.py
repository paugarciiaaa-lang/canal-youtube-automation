#!/usr/bin/env python3
"""Render a finance documentary as a consistent 2D stickman explainer.

The source MP4 supplies narration/audio only. Generated vector scenes replace the
stock footage; the SRT is burned in again for readable, synchronized captions.
No market-share, cost or price figure is drawn unless it is explicitly verified
and added by an editor to the source narration.
"""
from __future__ import annotations

import argparse
import math
import re
import shutil
import subprocess
from pathlib import Path


W, H, FPS = 1920, 1080, 30
BG = (12, 16, 25)
WHITE = (244, 246, 250)
MUTED = (143, 154, 171)
GOLD = (246, 190, 58)
RED = (239, 76, 82)
BLUE = (61, 154, 224)
GREEN = (83, 201, 145)

SCENES = {
    "glasses": ("EL NEGOCIO DE LAS GAFAS", GOLD),
    "factory": ("QUIÉN FABRICA", BLUE),
    "brands": ("MARCAS Y PROPIEDAD", GOLD),
    "price": ("PRECIO Y COSTE", RED),
    "market": ("PODER DE MERCADO", RED),
    "supply": ("LA CADENA OCULTA", BLUE),
    "money": ("EL DINERO QUE PAGAS", GREEN),
    "generic": ("INDUSTRIAS EN LA SOMBRA", GOLD),
}

def classify_scene(text: str) -> str:
    t = text.casefold()
    if any(w in t for w in ("gafas", "óptica", "optica", "lentes", "montura", "ray-ban", "oakley")):
        return "glasses"
    if any(w in t for w in ("fábrica", "fabricación", "fabricar", "manufactura", "producción", "produce")):
        return "factory"
    if any(w in t for w in ("marca", "marcas", "grupo", "propiet", "matriz", "adquiri", "compra")):
        return "brands"
    if any(w in t for w in ("precio", "coste", "costo", "margen", "dólares", "euros", "$")):
        return "price"
    if any(w in t for w in ("monopol", "mercado", "competencia", "cuota", "controla", "domin")):
        return "market"
    if any(w in t for w in ("proveedor", "cadena", "distribu", "suministro", "intermedi")):
        return "supply"
    if any(w in t for w in ("dinero", "pagar", "consumidor", "beneficio", "ingreso", "ganancia")):
        return "money"
    return "generic"

def parse_srt(path: Path) -> list[dict]:
    raw = path.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        timing = next((line for line in lines if "-->" in line), None)
        if not timing:
            continue
        a, b = [part.strip().split()[0] for part in timing.split("-->", 1)]
        def seconds(stamp):
            h, m, s = stamp.replace(",", ".").split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
        text = " ".join(lines[lines.index(timing) + 1:])
        if text:
            cues.append({"start": seconds(a), "end": seconds(b), "text": text})
    if not cues:
        raise ValueError(f"No se han encontrado subtítulos en {path}")
    return cues

def probe_duration(video: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    duration = float(out)
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError(f"Duración inválida: {duration}")
    return duration

def load_font(size: int, bold: bool = False):
    from PIL import ImageFont
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def draw_stickman(d, x=1450, y=620, scale=1.0, pose=0):
    s = scale
    ink = WHITE
    def p(a, b): return (int(x + a*s), int(y + b*s))
    # Head, body, limbs: clean, consistent line-art character.
    d.ellipse((x-70*s, y-245*s, x+70*s, y-105*s), outline=ink, width=max(5,int(12*s)))
    d.ellipse((x-25*s, y-190*s, x-10*s, y-175*s), fill=ink)
    d.ellipse((x+10*s, y-190*s, x+25*s, y-175*s), fill=ink)
    d.arc((x-27*s,y-170*s,x+27*s,y-135*s),10,170,fill=ink,width=max(3,int(6*s)))
    d.line((p(0,-105),p(0,125)),fill=ink,width=max(5,int(12*s)))
    sway = 45*math.sin(pose*0.7)*s
    d.line((p(0,-55),p(-95,-5+sway),p(-145,55+sway)),fill=ink,width=max(5,int(12*s)),joint="curve")
    d.line((p(0,-55),p(95,-5-sway),p(150,-80-sway)),fill=ink,width=max(5,int(12*s)),joint="curve")
    d.line((p(0,125),p(-65,245),p(-100,300)),fill=ink,width=max(5,int(12*s)),joint="curve")
    d.line((p(0,125),p(65,245),p(110,300)),fill=ink,width=max(5,int(12*s)),joint="curve")
    d.line((p(-100,300),p(-155,300)),fill=ink,width=max(5,int(12*s)))
    d.line((p(110,300),p(165,300)),fill=ink,width=max(5,int(12*s)))

def draw_glasses(d, cx, cy, scale=1.0):
    s=scale
    for x in (cx-125*s,cx+25*s):
        d.rounded_rectangle((x,cy-65*s,x+105*s,cy+35*s),radius=int(24*s),outline=GOLD,width=max(5,int(14*s)))
    d.line((cx-20*s,cy-25*s,cx+25*s,cy-25*s),fill=GOLD,width=max(5,int(12*s)))
    d.line((cx-125*s,cy-35*s,cx-185*s,cy-55*s),fill=GOLD,width=max(4,int(10*s)))
    d.line((cx+130*s,cy-35*s,cx+190*s,cy-55*s),fill=GOLD,width=max(4,int(10*s)))

def draw_factory(d, cx, cy):
    d.rectangle((cx-300,cy-20,cx+300,cy+220),outline=BLUE,width=12)
    d.polygon([(cx-300,cy-20),(cx-160,cy-130),(cx-20,cy-20),(cx+120,cy-130),(cx+300,cy-20)],outline=BLUE)
    for x in (cx-220,cx-70,cx+80,cx+220):
        d.rectangle((x,cy+55,x+70,cy+135),outline=WHITE,width=8)
    d.rectangle((cx+210,cy-280,cx+280,cy-20),outline=RED,width=10)
    d.ellipse((cx+190,cy-330,cx+300,cy-270),outline=MUTED,width=6)

def draw_scene(path: Path, index: int, total: int, kind: str, topic: str):
    from PIL import Image, ImageDraw
    im=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(im)
    # Subtle grid and the channel's recurring visual language.
    for x in range(0,W,100): d.line((x,0,x,H),fill=(20,27,39),width=1)
    for y in range(0,H,100): d.line((0,y,W,y),fill=(20,27,39),width=1)
    d.rectangle((0,0,W,12),fill=GOLD)
    d.text((100,70),"INDUSTRIAS EN LA SOMBRA  /  FINANZAS",font=load_font(28,True),fill=MUTED)
    label,color=SCENES[kind]
    d.text((100,145),label,font=load_font(54,True),fill=color)
    d.line((100,225,W-100,225),fill=(54,66,84),width=3)
    # Main illustration: one visual metaphor per beat, no unsupported numeric claims.
    cx,cy=850,570
    if kind=="glasses":
        draw_glasses(d,cx,cy,1.25)
        d.text((cx-250,cy+145),"DISEÑO  ·  MARCA  ·  MONTURA",font=load_font(26,True),fill=WHITE)
    elif kind=="factory":
        draw_factory(d,cx,cy)
    elif kind=="brands":
        for j in range(4):
            x=300+j*340
            d.rounded_rectangle((x,380,x+250,570),radius=22,outline=GOLD if j==0 else MUTED,width=6)
            d.text((x+90,440),f"{j+1}",font=load_font(52,True),fill=WHITE)
        d.line((420,610,1500,610),fill=RED,width=8)
        d.polygon([(1500,610),(1450,580),(1450,640)],fill=RED)
        d.rounded_rectangle((700,690,1200,820),radius=24,outline=GOLD,width=7)
        d.text((810,730),"MISMO GRUPO",font=load_font(32,True),fill=GOLD)
    elif kind=="price":
        d.polygon([(cx-220,cy-180),(cx+180,cy-180),(cx+300,cy-60),(cx+300,cy+170),(cx-220,cy+170)],outline=RED)
        d.ellipse((cx+190,cy-135,cx+230,cy-95),outline=WHITE,width=8)
        d.text((cx-150,cy-60),"PRECIO",font=load_font(62,True),fill=WHITE)
        d.text((cx-120,cy+45),"≠ COSTE",font=load_font(54,True),fill=GOLD)
    elif kind=="market":
        d.rectangle((cx-280,cy+90,cx-160,cy+220),fill=BLUE)
        d.rectangle((cx-90,cy-20,cx+30,cy+220),fill=GOLD)
        d.rectangle((cx+100,cy-180,cx+220,cy+220),fill=RED)
        d.line((cx-350,cy+220,cx+350,cy+220),fill=WHITE,width=8)
        d.text((cx-250,cy+270),"COMPETENCIA",font=load_font(30,True),fill=MUTED)
    elif kind=="supply":
        nodes=[(cx-300,cy),(cx-100,cy),(cx+100,cy),(cx+300,cy)]
        for x,y in nodes:
            d.ellipse((x-55,y-55,x+55,y+55),outline=BLUE,width=8)
        for (x1,y1),(x2,y2) in zip(nodes,nodes[1:]):
            d.line((x1+55,y1,x2-55,y2),fill=GOLD,width=8)
        d.text((cx-330,cy+110),"ORIGEN  →  FÁBRICA  →  MARCA  →  TIENDA",font=load_font(26,True),fill=WHITE)
    elif kind=="money":
        for j in range(5):
            y=cy+120-j*45
            d.rounded_rectangle((cx-270,y,cx+180,y+36),radius=16,outline=GREEN,width=7)
        d.text((cx-170,cy-160),"€  €  €",font=load_font(72,True),fill=GREEN)
    else:
        draw_factory(d,cx-120,cy+50)
        draw_glasses(d,cx+400,cy-20,.55)
    # Character stands on the right, consistently recognizable across episodes.
    draw_stickman(d,x=1550,y=750,scale=.72,pose=index)
    d.text((100,950),f"ESCENA {index+1:03d}  /  {total:03d}",font=load_font(22,True),fill=MUTED)
    d.text((100,990),"ILUSTRACIÓN 2D · NO ES IMAGEN DOCUMENTAL",font=load_font(20,True),fill=(105,116,132))
    im.save(path)

def escape_filter_path(path: Path) -> str:
    return str(path.resolve()).replace("\\","\\\\").replace(":","\\:").replace("'","\\'")

def build_command(video: Path, srt: Path, images: list[Path], durations: list[float], output: Path):
    args=["ffmpeg","-y","-i",str(video)]
    for image,duration in zip(images,durations):
        args += ["-loop","1","-framerate",str(FPS),"-t",f"{duration:.6f}","-i",str(image)]
    filters=[]; labels=[]
    for i,duration in enumerate(durations):
        label=f"scene{i}"
        filters.append(
            f"[{i+1}:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},zoompan=z='min(zoom+0.00012,1.07)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
            f"trim=duration={duration:.6f},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[{label}]"
        )
        labels.append(f"[{label}]")
    filters.append("".join(labels)+f"concat=n={len(images)}:v=1:a=0[base]")
    style="FontName=DejaVu Sans,FontSize=25,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=3,Shadow=0,Alignment=2,MarginV=58"
    filters.append(f"[base]subtitles='{escape_filter_path(srt)}':force_style='{style}'[vout]")
    args += ["-filter_complex",";".join(filters),"-map","[vout]","-map","0:a:0",
             "-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",
             "-c:a","aac","-b:a","192k","-t",f"{sum(durations):.3f}","-movflags","+faststart",str(output)]
    return args

def render(video: Path, srt: Path, topic: str, output: Path, scene_seconds: float=8.0):
    for path in (video,srt):
        if not path.is_file(): raise FileNotFoundError(path)
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise RuntimeError("FFmpeg y FFprobe deben estar instalados.")
    cues=parse_srt(srt); duration=probe_duration(video)
    count=max(1,math.ceil(duration/scene_seconds))
    durations=[min(scene_seconds,duration-i*scene_seconds) for i in range(count)]
    images=[]
    with __import__("tempfile").TemporaryDirectory(prefix="finance-stickman-") as temp:
        folder=Path(temp)
        for i,seg in enumerate(durations):
            start=i*scene_seconds; end=start+seg
            excerpt=" ".join(c["text"] for c in cues if c["start"]<end and c["end"]>start)
            kind=classify_scene(topic+" "+excerpt)
            image_path=folder/f"scene-{i:04d}.png"
            draw_scene(image_path,i,count,kind,topic)
            images.append(image_path)
        output.parent.mkdir(parents=True,exist_ok=True)
        cmd=build_command(video,srt,images,durations,output)
        print(f"Render financiero Stickman 2D: {count} escenas | {duration/60:.1f} min | 1080p")
        subprocess.run(cmd,check=True)
    return output

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video",type=Path,required=True)
    parser.add_argument("--srt",type=Path,required=True)
    parser.add_argument("--topic",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--scene-seconds",type=float,default=8.0)
    args=parser.parse_args()
    render(args.video,args.srt,args.topic,args.output,args.scene_seconds)

if __name__=="__main__":
    main()
