#!/usr/bin/env python3
"""Build a Google Flow Image prompt pack from the validated visual storyboard."""
import argparse, csv, json, re
from pathlib import Path
STYLE = ("Use the attached approved recurring Stickman reference as the exact character: large white round head with thick black outline, simple black oval eyes and a small mouth, short neck, black stick limbs, simple blue T-shirt. Keep head shape, face, proportions, line thickness and design identical. Clean 2D hand-drawn cartoon, bold outlines, charcoal environment, restrained gold/red accents, soft shadows. Draw the environment in the same 2D style. No 3D or photorealism.")
NO_TEXT = ("No text, letters, captions, subtitles, numbers, logos, watermarks, unverified charts, extra limbs, distorted hands, character redesign, or busy background. Leave negative space for titles and verified data to be added during editing.")
def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:48] or "scene"
def build_prompt(topic, scene):
    excerpt = re.sub(r"\\s+", " ", str(scene.get("excerpt", ""))).strip()
    focus = str(scene.get("focus", "main idea")).strip()
    label = str(scene.get("label", "documentary scene")).strip()
    kind = str(scene.get("type", "concept"))
    if kind == "document":
        direction = "Show a stylized, non-legible paper trail; do not invent readable text or present it as an authentic original."
    elif kind == "timeline":
        direction = "Use blank timeline markers only; dates and labels will be verified and typeset in editing."
    elif kind == "photo":
        direction = "Create an editorial illustration, not a fake historical photograph or purported archival evidence."
    else:
        direction = "Use one clear visual metaphor, one dominant focal object, and the Stickman reacting or demonstrating."
    return ("Create ONE 16:9 horizontal illustration for a Spanish financial documentary.\n"
    f"Episode: {topic}\nScene {int(scene.get('index', 0)):03d}: {label}\n"
    f"Narration context (visual guidance only): {excerpt}\nMain visual focus: {focus}.\n"
    f"Scene direction: {direction}\n"
    "Composition: clear medium-wide shot, strong foreground/background separation, readable silhouette, cinematic framing suitable for slow pan/zoom. Keep the recurring Stickman visible and interacting with the focal object when appropriate.\n"
    f"{STYLE}\n{NO_TEXT}")
def create_pack(storyboard_path, output_dir, max_scenes=40):
    if not storyboard_path.is_file(): raise FileNotFoundError(f"Storyboard not found: {storyboard_path}")
    data=json.loads(storyboard_path.read_text(encoding="utf-8")); scenes=data.get("scenes",[])
    if not isinstance(scenes,list) or not scenes: raise ValueError("Storyboard has no scenes.")
    if len(scenes)>max_scenes: raise ValueError(f"Storyboard has {len(scenes)} scenes; exceeds max {max_scenes}.")
    topic=str(data.get("topic","Financial documentary")).strip()
    output_dir.mkdir(parents=True,exist_ok=True); prompt_dir=output_dir/"prompts"; prompt_dir.mkdir(parents=True,exist_ok=True)
    rows=[]; md=[f"# Flow Image Prompt Pack — {topic}","",f"{len(scenes)} scenes | 1 image per prompt | 16:9 horizontal","",
      "## Before generating","1. Use the standard Image prompt box, not Agent media generation.",
      "2. Attach the approved Stickman reference.","3. Select 16:9 and one output.",
      "4. Generate only scenes with meaningful visual changes.","5. Maximum one prompt correction per scene; do not retry in loops.",
      "6. Add verified text, figures and logos during editing.","","Prompts are based on subtitles and are not fact verification.",""]
    for pos,scene in enumerate(scenes,1):
        idx=int(scene.get("index",pos)); name=f"{idx:03d}_{slug(str(scene.get('label','scene')))}"
        prompt=build_prompt(topic,scene)
        (prompt_dir/f"{name}.txt").write_text(prompt+"\n",encoding="utf-8")
        rows.append({"scene_id":f"{idx:03d}","filename":name,"start_seconds":scene.get("start",""),
          "scene_type":scene.get("type",""),"label":scene.get("label",""),"focus":scene.get("focus",""),
          "source_excerpt":scene.get("excerpt",""),"prompt_file":f"prompts/{name}.txt","generation_status":"manual_pending"})
        md += [f"## {idx:03d} — {scene.get('label','Scene')}","",
          f"Time: {scene.get('start',0)} seconds. Attach the character reference and paste prompts/{name}.txt in Flow.",
          "","~~~text",prompt,"~~~",""]
    with (output_dir/"scene_manifest.csv").open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    (output_dir/"PROMPTS_FLOW.md").write_text("\n".join(md),encoding="utf-8")
    manifest={"episode":topic,"scene_count":len(rows),"image_generation":"manual_in_google_flow",
      "flow_credit_estimate":0,"reference_image_required":True,
      "note":"Prompt planning only. No Flow API/UI generation is performed.",
      "outputs":["PROMPTS_FLOW.md","scene_manifest.csv","prompts/"]}
    (output_dir/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Prepared {len(rows)} Flow image prompts in {output_dir}"); return manifest
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--storyboard",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True); p.add_argument("--max-scenes",type=int,default=40)
    a=p.parse_args(); create_pack(a.storyboard,a.output_dir,a.max_scenes)
if __name__=="__main__": main()
