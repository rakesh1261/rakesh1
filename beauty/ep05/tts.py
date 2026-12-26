# Kokoro-82M (Apache-2.0) offline Hindi voice. Usage: tts.py model.onnx voices_dir voice speed
# Weights: npm kokoro-q8-shards (join parts); voices: npm kokoro-js package/voices/*.bin
import sys, os, json, numpy as np, onnxruntime as ort, soundfile as sf
from kokoro_onnx.tokenizer import Tokenizer
model, vdir, voice, speed = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
LINES = [
 ["फ्लेक्स से छुटकारा चाहिए?", "पहले बताओ, डैंड्रफ है, या सिर्फ ड्राई स्कैल्प?"],
 ["दोनों का इलाज अलग है।", "आज चार सच,", "और चौथा आपके शैम्पू का है।"],
 ["पहला सच: छोटे, सूखे, सफ़ेद फ्लेक्स,", "ये ड्राई स्कैल्प हो सकता है।", "बड़े, चिपचिपे, पीले फ्लेक्स, ये डैंड्रफ।"],
 ["दूसरा: डैंड्रफ पे भारी तेल?", "स्कैल्प के यीस्ट की पार्टी हो सकती है!"],
 ["तीसरा: गरम पानी बंद।", "गुनगुना पानी, स्कैल्प को कम सुखाएगा।"],
 ["चौथा: एंटी डैंड्रफ शैम्पू,", "स्कैल्प पे पाँच मिनट रखो, फिर धो लो।"],
 ["दो से चार हफ्ते में फ़र्क दिख सकता है।", "नया शैम्पू? पैच टेस्ट पहले।", "अगली हेयर वॉश से पहले सेव करो,", "और ब्यूटीवाली दीदी को फॉलो करो।"],
]
tok = Tokenizer(); s = ort.InferenceSession(model)
V = np.fromfile(f"{vdir}/{voice}.bin", dtype=np.float32).reshape(-1, 1, 256)
names = [i.name for i in s.get_inputs()]
d = f"src/{voice}"; os.makedirs(d, exist_ok=True); tot = 0
for i, l in enumerate(LINES):
    for j, p in enumerate(l):
        ph = tok.phonemize(p, "hi").replace("r.", "ɽ"); ids = tok.tokenize(ph)
        a = s.run(None, {names[0]: np.array([[0, *ids, 0]], np.int64), names[1]: V[len(ids)], names[2]: np.array([speed], np.float32)})[0].ravel()
        w = np.where(np.abs(a) > 0.01 * 1.0)[0]; a = a[max(0, w[0]-600): w[-1]+1200]
        sf.write(f"{d}/l{i}_{j}.wav", a, 24000); tot += len(a)/24000
        print(i, j, ph, round(len(a)/24000, 2), "peak", round(float(np.abs(a).max()), 2))
print(voice, "speech seconds", round(tot, 2))
