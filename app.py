#!/usr/bin/env python3
"""Record live HLS streams into segmented MP4 files with hourly rotation and reconnects."""
import argparse, shutil, subprocess, time
from pathlib import Path

def require(x):
    if shutil.which(x) is None: raise SystemExit(f'Missing required binary: {x}')

def build(url, out_pattern, segment_seconds):
    return ['ffmpeg','-hide_banner','-y','-rw_timeout','15000000','-i',url,'-c','copy','-f','segment','-segment_time',str(segment_seconds),'-reset_timestamps','1',out_pattern]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('url'); p.add_argument('output_dir'); p.add_argument('--segment-seconds',type=int,default=3600); p.add_argument('--max-retries',type=int,default=0); p.add_argument('--dry-run',action='store_true')
    a=p.parse_args(); require('ffmpeg'); Path(a.output_dir).mkdir(parents=True, exist_ok=True)
    cmd=build(a.url, str(Path(a.output_dir)/'segment_%Y%m%d_%H%M%S.mp4'), a.segment_seconds)
    print(' '.join(cmd))
    if a.dry_run: return
    retries=0
    while True:
        rc=subprocess.call(cmd)
        if rc==0: break
        retries += 1
        if a.max_retries and retries>a.max_retries: raise SystemExit(rc)
        time.sleep(5)

if __name__ == '__main__': main()
