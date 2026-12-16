"""One text-to-image render on the ComfyUI from serve.sh (:8188), for the 2026-11-24 comparison.

Models (settings follow each model's ComfyUI template or the earlier test scripts):
  q2512  Qwen-Image 2512 Q4_K_M GGUF + Lightning 4-step LoRA, 4 steps, cfg 1 (qwen_t2i.py, 2026-11-20). Server: fp32.
  noctq  Noct-Q V4 (Qwen-Image 2.1 merge, int8), 25 steps, cfg 3, CFG split over both GPUs (run_noctq.py). Server: fp16.
  flux3  FLUX 3 Image Klein (distilled) Q8_0 GGUF, 15 steps, er_sde/simple, cfg 1 (image_flux3_klein_distilled_t2i template).
  h3     MiniMax H3-Image int8, 6 steps, euler/simple, cfg 1 (image_minimax_h3_image_t2i template).
flux3 and h3 put the text encoder on GPU 1 (SelectCLIPDevice) and the diffusion model on GPU 0.

While the job runs, nvidia-smi and /proc/meminfo are sampled every 0.5 s; the result line
reports wall time, peak MiB per GPU and peak used system RAM (GiB). The image is copied
into --out. Prints one JSON line per render.

usage: python -I t2i.py MODEL WIDTH HEIGHT SEED NAME PROMPT [--out DIR] [--clip-device gpu:1]
"""
import argparse
import json
import shutil
import subprocess
import threading
import time
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("model", choices=["q2512", "noctq", "flux3", "h3"])
ap.add_argument("width", type=int)
ap.add_argument("height", type=int)
ap.add_argument("seed", type=int)
ap.add_argument("name")
ap.add_argument("prompt")
ap.add_argument("--out", default=".")
ap.add_argument("--port", type=int, default=8188)
ap.add_argument("--clip-device", default="gpu:1")
a = ap.parse_args()

N = lambda c, **k: {"class_type": c, "inputs": k}
W, H, P = a.width, a.height, a.prompt

if a.model == "q2512":
    wf = {
        "1": N("UnetLoaderGGUF", unet_name="qwen-image-2512-Q4_K_M.gguf"),
        "16": N("LoraLoaderModelOnly", model=["1", 0], lora_name="Qwen-Image-2512-Lightning-4steps-V1.0-bf16.safetensors", strength_model=1.0),
        "2": N("ModelSamplingAuraFlow", model=["16", 0], shift=3.1),
        "3": N("CLIPLoader", clip_name="qwen_2.5_vl_7b_fp8_scaled.safetensors", type="qwen_image"),
        "4": N("CLIPTextEncode", clip=["3", 0], text=P),
        "5": N("ConditioningZeroOut", conditioning=["4", 0]),
        "6": N("EmptySD3LatentImage", width=W, height=H, batch_size=1),
        "7": N("KSampler", model=["2", 0], seed=a.seed, steps=4, cfg=1.0, sampler_name="euler", scheduler="simple",
               positive=["4", 0], negative=["5", 0], latent_image=["6", 0], denoise=1.0),
        "8": N("VAELoader", vae_name="qwen_image_vae.safetensors"),
        "9": N("VAEDecode", samples=["7", 0], vae=["8", 0]),
    }
elif a.model == "noctq":
    src = "/home/hm/AI/ComfyUI/models/diffusion_models/NoctQ_V4_workflow.json"
    ui = {n["id"]: n["widgets_values"] for n in json.load(open(src))["nodes"]}
    neg, res = ui[4][1], ui[4][2]
    wf = {
        "1": N("UNETLoader", unet_name=ui[1][0], weight_dtype="default"),
        "11": N("MultiGPU_WorkUnits", model=["1", 0], max_gpus=2),
        "2": N("CLIPLoader", clip_name=ui[2][0], type="qwen_image", device="default"),
        "4": N("TextEncodeQwenImage21", clip=["2", 0], prompt=P, negative_prompt=neg, resolution=res),
        "6": N("EmptyLatentImage", width=W, height=H, batch_size=1),
        "7": N("KSampler", model=["11", 0], seed=a.seed, steps=25, cfg=3.0, sampler_name="euler", scheduler="simple",
               positive=["4", 0], negative=["4", 1], latent_image=["6", 0], denoise=1.0),
        "8": N("VAELoader", vae_name=ui[3][0]),
        "9": N("VAEDecode", samples=["7", 0], vae=["8", 0]),
    }
elif a.model == "flux3":
    wf = {
        "1": N("UnetLoaderGGUF", unet_name="flux-3-image-klein-Q8_0.gguf"),
        "2": N("CLIPLoader", clip_name="qwen3vl_4b_bf16.safetensors", type="flux3", device="default"),
        "12": N("SelectCLIPDevice", clip=["2", 0], device=a.clip_device),
        "4": N("CLIPTextEncode", clip=["12", 0], text=P),
        "5": N("CLIPTextEncode", clip=["12", 0], text=""),
        "6": N("EmptyFlux2LatentImage", width=W, height=H, batch_size=1),
        "7": N("KSampler", model=["1", 0], seed=a.seed, steps=15, cfg=1.0, sampler_name="er_sde", scheduler="simple",
               positive=["4", 0], negative=["5", 0], latent_image=["6", 0], denoise=1.0),
        "8": N("VAELoader", vae_name="flux2-vae.safetensors"),
        "9": N("VAEDecode", samples=["7", 0], vae=["8", 0]),
    }
else:  # h3
    wf = {
        "1": N("UNETLoader", unet_name="minimax_h3_image_pruned_int8_convrot.safetensors", weight_dtype="default"),
        "2": N("CLIPLoader", clip_name="qwen3vl_32b_minimax_h3_int8_convrot.safetensors", type="minimax", device="default"),
        "12": N("SelectCLIPDevice", clip=["2", 0], device=a.clip_device),
        "8": N("VAELoader", vae_name="minimax_h3_image_vae_fp16.safetensors"),
        "4": N("MiniMaxH3ImageConditioning", clip=["12", 0], vae=["8", 0], prompt=P, width=W, height=H),
        "5": N("ConditioningZeroOut", conditioning=["4", 0]),
        "7": N("KSampler", model=["1", 0], seed=a.seed, steps=6, cfg=1.0, sampler_name="euler", scheduler="simple",
               positive=["4", 0], negative=["5", 0], latent_image=["4", 1], denoise=1.0),
        "9": N("VAEDecode", samples=["7", 0], vae=["8", 0]),
    }
wf["10"] = N("SaveImage", images=["9", 0], filename_prefix=a.name)

peak = {"gpu0": 0, "gpu1": 0, "ram_gib": 0.0}
stop = threading.Event()


def sample():
    while not stop.is_set():
        try:
            out = subprocess.run(["nvidia-smi", "--query-gpu=index,memory.used", "--format=csv,noheader,nounits"],
                                 capture_output=True, text=True, timeout=5).stdout
            for line in out.strip().splitlines():
                i, m = (int(x) for x in line.split(","))
                peak[f"gpu{i}"] = max(peak.get(f"gpu{i}", 0), m)
            mem = dict(l.split(":") for l in open("/proc/meminfo"))
            used = (int(mem["MemTotal"].split()[0]) - int(mem["MemAvailable"].split()[0])) / 2**20
            peak["ram_gib"] = max(peak["ram_gib"], round(used, 1))
        except Exception:
            pass
        stop.wait(0.5)


base = f"http://127.0.0.1:{a.port}"
th = threading.Thread(target=sample, daemon=True)
th.start()
req = urllib.request.Request(f"{base}/prompt", json.dumps({"prompt": wf}).encode(), {"Content-Type": "application/json"})
pid = json.load(urllib.request.urlopen(req))["prompt_id"]
t0 = time.time()
while True:
    h = json.load(urllib.request.urlopen(f"{base}/history/{pid}"))
    if pid in h:
        break
    time.sleep(1)
stop.set()
th.join()
st = h[pid]["status"]
files = [i["filename"] for o in h[pid]["outputs"].values() for i in o.get("images", [])]
for f in files:
    shutil.copy(f"/home/hm/AI/ComfyUI/output/{f}", a.out)
res = {"name": a.name, "model": a.model, "size": f"{W}x{H}", "seed": a.seed, "status": st.get("status_str"),
       "seconds": round(time.time() - t0, 1), **peak, "files": files}
print(json.dumps(res), flush=True)
if st.get("status_str") != "success":
    print(json.dumps(st.get("messages"))[-3000:], flush=True)
