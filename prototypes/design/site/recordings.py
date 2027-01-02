"""Cuts every recording for the website at 320 kbit/s from its lossless file: python3 recordings.py PROJECT_FILES OUT [NAME…]   (names: only these)
OUT/parsifal/SCENE/VERSION/mix-320/N.mp3 and bar-times.json, as they stand in R2 (bucket orchestrabuddy-media). A new recording is a new VERSION here, never an overwrite."""
import concurrent.futures as cf, math, pathlib, shutil, subprocess, sys
M = 'study-mode/'; S = M + 'scenes/'
# name on the artifact page: (scene, version, lossless file, seconds in a piece, where the sound ends if the file goes on)
R = {'orch7v': ('prelude', 'v11', M + 'Parsifal Prelude Orchestra v11 (lossless).flac', 20, 688.25), 'piano3v': ('prelude-piano', 'v3', M + 'Parsifal Prelude Piano v3 (lossless).flac', 20, 0),
 'open2': ('act1-p007', 'v2', S + 'act1-p007/mix.flac', 80, 0), 'morningv': ('act1-p008', 'v1', S + 'act1-p008/mix.flac', 80, 0), 'storyv': ('act1-p022', 'v1', S + 'act1-p022/mix.flac', 80, 0),
 'swan': ('act1-p040', 'v1', S + 'act1-p040/mix.flac', 80, 0), 'walk4v': ('act1-p056', 'v4', M + 'Walk to the Grail castle v4 (lossless).flac', 80, 0), 'amfortas': ('act1-p068', 'v1', S + 'act1-p068/mix.flac', 80, 0),
 'grail': ('grail-nehmet-hin', 'v1', S + 'grail-nehmet-hin/mix.flac', 80, 0), 'close': ('act1-p089', 'v1', S + 'act1-p089/mix.flac', 80, 0),
 **{s: (s, 'v1', S + s + '/mix.flac', 80, 0) for s in ('act2-p094', 'act2-p117', 'act2-p133', 'act2-p147', 'act2-p163', 'act2-p175', 'act2-p189')}}
def folder(n): s, v, *_ = R[n]; return f'parsifal/{s}/{v}/'
if __name__ == '__main__':
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); jobs = []
    for n, (s, v, f, size, end) in R.items():
        if sys.argv[3:] and n not in sys.argv[3:]: continue
        d = out / folder(n) / 'mix-320'; d.mkdir(parents=True, exist_ok=True); f = src / f
        t = end or float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
        b = src / S / s / 'bar-times.json'
        if b.exists(): shutil.copy(b, d.parent)
        for i in range(math.ceil((t - .06) / size)):
            a = max(0, i * size - .05); jobs.append(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ss', str(a), '-t', str(min(size + .1, t - a)), '-c:a', 'libmp3lame', '-b:a', '320k', d / f'{i}.mp3'])
    list(cf.ThreadPoolExecutor(4).map(lambda c: subprocess.run(c, check=True), jobs)); print(len(jobs), 'pieces')
