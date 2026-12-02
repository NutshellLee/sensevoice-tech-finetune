import json, soundfile as sf
from funasr import AutoModel
files = ['ref-8s.wav', 'ref-32k.wav', 'ref-head.wav', 'ref-clean.wav']
m = AutoModel(model='iic/SenseVoiceSmall', device='cpu', disable_update=True)
out = []
for f in files:
    p = r'D:/Study/voice-samples/' + f
    try:
        info = sf.info(p)
        r = m.generate(input=p, cache={}, language='zh', use_itn=False, batch_size_s=60)
        out.append({'file': f, 'sr': info.samplerate, 'dur': round(info.duration,2), 'text': r[0]['text']})
    except Exception as e:
        out.append({'file': f, 'error': str(e)[:80]})
json.dump(out, open(r'D:/Study/asr-finetune/tmp/ref-check2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
