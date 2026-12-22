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
('foil',1.2,3,f'Peeling a thin gold foil sticker off a surface, crisp metallic crinkling curl, close, {N}',.75),
('crayon',1.2,3,f'Wax crayon drawing one quick firm line on rough paper, waxy scratch, close, {N}',.75),
('crayonlong',2.4,2,f'Wax crayon scribbling several strokes on rough paper, waxy, playful, close, {N}',.7),
('bowl',1.2,2,f'Ceramic rice bowl sliding across a wooden table and stopping with a soft clink, {N}',.7),
('ricefall',1.6,2,f'Handful of dry rice grains scattering and bouncing on a hard floor, close, {N}',.75),
('slot',1.6,2,f'Slot machine reels spinning fast with mechanical ticking then stopping with a clunk, {N}',.65),
('printer',1.0,2,f'Small thermal receipt printer printing one short receipt, buzzing then stop, {N}',.7),
('typebell',.9,2,f'Vintage typewriter carriage return bell, one single ding, {N}',.7),
('typer',1.6,2,f'Vintage typewriter typing clear separate keys, dry, close, {N}',.7),
('band',1.6,3,f'Thick rubber band being stretched tighter and tighter, creaking squeaky tension, {N}',.75),
('twang',.8,3,f'Rubber band snapping back with a loud comic boing twang, {N}',.7),
('duck',.5,3,f'Rubber duck toy squeaked once, short cute squeak, {N}',.75),
('bat',.9,2,f'Baseball bat hitting the ball hard, one crisp wooden crack, open air, {N}',.7),
('leadsnap',.5,3,f'Pencil lead breaking with a tiny sharp snap on paper, very close, {N}',.75),
('drape',1.4,2,f'Huge heavy velvet theatre curtain dropping to the stage floor, deep cloth thump with whoosh, {N}',.65),
('rings',1.2,2,f'Heavy curtain yanked off its metal rail, rings rattling and flying away, {N}',.65),
('wheels',1.8,1,f'Small suitcase rolling on a wooden floor then stopping, {N}',.7),
('chain',1.4,1,f'Heavy iron chains rattling once after a gate slams, {N}',.65),
('wave',3,2,f'Big ocean wave crashing in and rushing water filling a room, {N}',.6),
('wind',4,1,f'Strong stylish wind gust blowing through long hair and cloth fluttering, {N}',.6),
('stringpull',.8,2,f'Four thin metal wires pulled taut at once, tight metallic zing, {N}',.65),
('stringcut',.7,2,f'Tight metal wires snapping and going slack, short twang, {N}',.65),
('page_big',1.0,2,f'A giant book page turning over with a gust of air, {N}',.65),
('tick2',.5,2,f'Single tick of an old mechanical stopwatch, close, dry, {N}',.75),
('lampbuzz',4,1,f'Quiet desk lamp electrical hum in a large empty silent hall, {N}',.55),
('pencil',4,1,f'Pencil writing slowly on paper in a very quiet room, close, {N}',.7),
('confetti',1.2,1,f'Party popper pop with paper confetti fluttering, small, {N}',.65),
('tearcal',1.0,2,f'Tearing off one page of a wall calendar in one clean pull, {N}',.7),
('roomcold',8,1,f'Large empty cold white room tone, faint air conditioning, silence, seamless, {N}',.5),
('tailslap',.5,2,f'Soft big plush tail patting a wooden floor once, gentle flap, {N}',.7),
('waterdrop',.8,2,f'Single water drop falling into still water with a small echo, {N}',.7),
('tank',8,1,f'Small home aquarium with a soft bubbling air pump, close, calm, seamless, {N}',.6),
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
