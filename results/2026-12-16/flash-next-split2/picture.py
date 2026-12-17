import base64, io, json, sys, time, urllib.request
from PIL import Image, ImageDraw, ImageFont
im = Image.new("RGB", (384, 256), "white"); dr = ImageDraw.Draw(im)
dr.ellipse((30, 60, 160, 190), fill="red")
try:
    f = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 90)
except Exception:
    f = ImageFont.load_default()
dr.text((210, 70), "47", fill="blue", font=f)
buf = io.BytesIO(); im.save(buf, "PNG"); b64 = base64.b64encode(buf.getvalue()).decode()

body={"messages":[{"role":"user","content":[{"type":"text","text":"What shape is on the left, what colour is it, and what number is on the right? One short sentence."},{"type":"image_url","image_url":{"url":"data:image/png;base64,"+b64}}]}],"max_tokens":2000,"reasoning_effort":"low"}
t=time.time(); r=json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{sys.argv[1]}/v1/chat/completions",json.dumps(body).encode(),{"Content-Type":"application/json"}),timeout=600))
print("PICTURE", round(time.time()-t,1), "s:", r["choices"][0]["message"]["content"][:200])
