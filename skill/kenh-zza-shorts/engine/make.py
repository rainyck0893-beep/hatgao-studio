"""Usage: python3 make.py <episode_module> <out.mp4> [--seed N] [--small]
Episode module must define SCENES = [(scene_fn, seconds), ...]; optional MOOD = "vui" | "em" and SFX = [(seconds, name), ...].
Writes <out.mp4> (1080x1920, 30fps, music) and, with --small, <out>_720p.mp4 under 3.7 MB for browser upload."""
import subprocess, os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import frame, W, H, FPS
import core, json
mod = importlib.import_module(sys.argv[1].replace('.py', ''))
out = sys.argv[2]
seed = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 1
work = os.path.splitext(out)[0] + '_parts'
os.makedirs(work, exist_ok=True)
parts = []
core.NHAT_KY_CHU = []      # ĐX11: ghi hộp chữ
t_dau = 0.0
for i, (fn, d) in enumerate(mod.SCENES):
    name = os.path.join(work, f'part{i+1}.mp4'); tmp = os.path.join(work, f'tmp_part{i+1}.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                          '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for k in range(int(round(d * FPS))):
        core.T_HIEN_TAI = t_dau + k / FPS
        p.stdin.write(frame(fn, k / FPS, d).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit('render failed: scene %d' % (i + 1))
    os.replace(tmp, name); parts.append(os.path.abspath(name)); print('scene', i + 1, 'ok', flush=True)
    t_dau += d
total = sum(d for _, d in mod.SCENES)
with open(os.path.splitext(out)[0] + '_chu.json', 'w', encoding='utf-8') as fp:
    json.dump(core.NHAT_KY_CHU, fp, ensure_ascii=False)
lst = os.path.join(work, 'list.txt')
open(lst, 'w').write(''.join(f"file '{x}'\n" for x in parts))
silent = os.path.join(work, 'video_noaudio.mp4'); wav = os.path.join(work, 'music.wav')
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', silent])
subprocess.check_call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'music.py'), str(total), str(seed), wav,
                       getattr(mod, 'MOOD', 'em')])
if getattr(mod, 'SFX', None):
    import sfx
    sfx.mix_into(wav, mod.SFX)
tmp = out + '.tmp.mp4'
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                       '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp])
os.replace(tmp, out); print('done', out)
if '--small' in sys.argv:
    small = os.path.splitext(out)[0] + '_720p.mp4'
    vbit = int((3.2 * 8 * 1024 * 1024 / total - 96000) / 1000)
    base = ['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{vbit}k']
    subprocess.check_call(base + ['-pass', '1', '-an', '-f', 'mp4', '-passlogfile', os.path.join(work, 'p'), os.devnull])
    subprocess.check_call(base + ['-pass', '2', '-passlogfile', os.path.join(work, 'p'), '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', small + '.tmp.mp4'])
    os.replace(small + '.tmp.mp4', small); print('small', small, os.path.getsize(small))
