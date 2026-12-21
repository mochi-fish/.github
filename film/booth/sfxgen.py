"""批量音效。python sfxgen.py [名字前缀…] 只补缺的；每条做 n 个版本"""
import json, sys, os, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
D='sfx'; os.makedirs(D,exist_ok=True)
N='no music, no voice'
S=[ # 名字, 秒, 版本数, 提示词, 贴合度
('type',5,2,f'Someone typing slowly on a soft mechanical keyboard, clear separate individual key presses, close microphone, dry quiet room, {N}',.7),
('enter',.6,2,f'One single firm press of the enter key on a mechanical keyboard, close dry, {N}',.7),
('clap',1,2,f'Movie clapperboard snapping shut, one single sharp dry wooden clap, close microphone, {N}',.6),
('swish',.6,3,f'Very short fast light air swish, quick cartoon hand swipe, clean, {N}',.6),
('whoosh',.9,3,f'Fast clean cinematic whoosh passing by left to right, motion graphics transition, {N}',.6),
('whooshbig',1.4,2,f'Huge deep heavy cinematic whoosh with low rumble, object flying past the camera, {N}',.6),
('slam',1.4,3,f'Massive cinematic impact hit with tight punch and deep sub bass, title slam, short tail, {N}',.6),
('thud',.7,2,f'Heavy soft object dropped onto the floor, short solid thud with low body, dry, {N}',.6),
('bonk',.6,2,f'Funny cartoon bonk, wooden hollow knock on the head, short, {N}',.6),
('slap',.6,2,f'Wet big fish tail slapping hard once on a surface, single sharp slap, {N}',.6),
('crack',1.2,2,f'Glass cracking slowly, tense creaking spreading cracks in thick glass, no shatter yet, {N}',.7),
('shatter',2.2,3,f'Large window glass shattering explosively at once, bright shards flying and falling, {N}',.6),
('page',.7,3,f'Single quick paper page turn, crisp close recording, {N}',.7),
('rip',.9,2,f'Tearing one sheet of paper quickly in one motion, close, {N}',.7),
('crumple',1.1,2,f'Crumpling a sheet of paper into a ball, close, {N}',.7),
('stamp',.6,2,f'Rubber stamp pressed hard once on paper on a wooden desk, single thump, {N}',.6),
('machine',3,1,f'Factory stamping press repeating in steady mechanical rhythm, two hits per second, {N}',.5),
('pen',1.6,2,f'Ink pen writing quickly on paper, scratchy scribble, close, {N}',.7),
('splash',2.2,2,f'A person diving into deep water, big splash then muffled underwater bubbles, {N}',.6),
('emerge',1.6,2,f'Breaking through the water surface from below, splash and dripping water, {N}',.6),
('underwater',10,1,f'Deep calm underwater ambience, soft low rumble, slow distant bubbles, seamless, {N}',.5),
('bubbles',2.4,2,f'Cluster of small air bubbles rising quickly underwater, playful, {N}',.6),
('river',8,1,f'Gentle wide river flowing, smooth water stream, calm, seamless, {N}',.5),
('meow',1,3,f'One short cute chubby cat meow, curious and lazy, close, {N}',.7),
('purr',4,1,f'Close recording of a cat purring contentedly, {N}',.7),
('rewind',1.4,2,f'VHS tape rewinding fast, high pitched whirring chatter then click, {N}',.6),
('tapestop',1,2,f'Tape stop effect, sound slowing down and dropping in pitch until it stops, {N}',.6),
('scratch',.8,2,f'Vinyl record needle scratch, abrupt music interruption, {N}',.6),
('glitch',.7,3,f'Short digital glitch burst, broken data stutter, {N}',.6),
('error',.7,2,f'Soft computer error buzz, access denied, short two tone low beep, {N}',.6),
('gate',1.4,2,f'Heavy metal gate slamming shut and locking, short, {N}',.6),
('unlock',.8,2,f'Small lock clicking open, satisfying precise mechanical click, {N}',.6),
('riser',2.4,2,f'Tense cinematic riser building up quickly to a sudden stop, airy synth noise sweep, {N}',.5),
('subdrop',2,2,f'Deep sub bass drop falling down in pitch, powerful, clean, {N}',.5),
('shimmer',2.2,3,f'Magical soft shimmer sparkle, glassy tiny bells rising, warm and gentle, {N}',.6),
('ding',1.2,2,f'One single soft warm bell chime, tiny glass bell, gentle, long clean tail, {N}',.6),
('sand',2.6,2,f'Fine dry sand pouring and trickling away softly, close, {N}',.6),
('night',12,1,f'Quiet bedroom at night, faint computer fan hum, very distant city, far crickets through the window, seamless, {N}',.5),
('notify',2.6,2,f'Flood of many overlapping phone message notification pops arriving faster and faster, {N}',.5),
('shutter',.6,1,f'Camera shutter single click, {N}',.6),
('suitcase',1.2,2,f'Old leather suitcase latches snapping closed, two quick metal clicks, {N}',.6),
('run',1.6,2,f'Fast light cartoon running footsteps of a small character on wooden floor, {N}',.6),
('servo',1.6,2,f'Small robot joints booting up, soft servo motors and electronic hum, {N}',.5),
('blip',.5,3,f'Tiny soft friendly user interface pop, single short, clean, {N}',.6),
('box',.5,2,f'Small solid plastic toy block clicking into place on another block, single satisfying snap, {N}',.7),
('crowd',5,1,f'Busy small crowd chatter murmuring indistinct in a room, playful, no clear words, no music',.5),
]
def one(a):
    n,d,i,t,p=a; o=f'{D}/{n}{i}.mp3'
    if os.path.exists(o): return (o,'有',0)
    b=json.dumps({'text':t,'duration_seconds':max(.5,d),'prompt_influence':p,'model_id':'eleven_text_to_sound_v3'}).encode()
    for k in range(4):
        try:
            x=urllib.request.urlopen(urllib.request.Request('https://api.us.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192',data=b,headers={'Content-Type':'application/json'}),timeout=120); open(o,'wb').write(x.read()); return (o,'ok',int(x.headers.get('Character-Cost') or 0))
        except urllib.error.HTTPError as e:
            m=e.read().decode(errors='replace')[:200]
            if e.code in (429,500,502,503): time.sleep(3+3*k); continue
            return (o,f'HTTP {e.code} {m}',0)
        except Exception as e: time.sleep(3)
    return (o,'失败',0)
J=[(n,d,i+1,t,p) for n,d,k,t,p in S for i in range(k) if len(sys.argv)<2 or any(n==a for a in sys.argv[1:])]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,J))
print(len(R),'条，花费',sum(r[2] for r in R)); [print(*r) for r in R if r[1] not in ('ok','有')]
