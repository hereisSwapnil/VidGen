"""Insert hand-selected thinking pauses in uncompressed PCM16 speech. No retiming."""
import argparse
import json
import wave
import math
from pathlib import Path
from array import array
import sys


def edit(source, plan, output):
    if sys.byteorder != 'little':
        raise ValueError('Requires little endian PCM')
    with wave.open(str(source),'rb') as w:
        if w.getsampwidth()!=2:
            raise ValueError('Supply 16-bit PCM WAV')
        rate,channels=w.getframerate(),w.getnchannels()
        data=array('h',w.readframes(w.getnframes()))
    parts=[]
    cursor=0
    radius=round(rate*.008)*channels
    for pos,extra in plan:
        cut=round(pos*rate)*channels
        if not (cursor+radius<cut<len(data)-radius and 0<extra<=10 and math.isfinite(extra)):
            raise ValueError(f'Check cut order, duration and bounds at {pos}')
        if max(map(abs,data[cut-radius:cut+radius]))>520:
            raise ValueError(f'Check by ear and select a quiet gap near {pos}')
        for j in range(radius):
            gain=(j//channels)/(radius//channels)
            for idx in (cut+j,cut-1-j):
                data[idx]=round(data[idx]*gain)
        parts.extend([data[cursor:cut].tobytes(),bytes(2*channels*round(extra*rate))])
        cursor=cut
    parts.append(data[cursor:].tobytes())
    with output.open('xb') as stream, wave.open(stream,'wb') as w:
        w.setparams((channels,2,rate,0,'NONE','not compressed'))
        w.writeframes(b''.join(parts))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('source','plan','output'):
        cli.add_argument(name,type=Path)
    args=cli.parse_args()
    edit(args.source,json.loads(args.plan.read_text()),args.output)
