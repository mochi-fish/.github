#!/usr/bin/env python3
"""配乐：同一条五音钩子（A D E F# → D）写成一套变奏，外加几段独立氛围。python music.py <名字…>；产出 music/raw/<名>_<种子>.mp3
全部 D 大调、无人声。拿回来后由 music_cut.py 量拍、量调、拉伸、裁到片子的秒数上。"""
import sys,json,os,hashlib,time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'.')
from tts import post
NEG=['vocals','lyrics','singing','spoken word','humming','fade in','long intro','lo-fi hiss','distorted master']
def C(text,sec,pos,neg=(),adh='high'): return {'text':text,'duration_ms':int(sec*1000),'positive_styles':pos+['instrumental','D major'],'negative_styles':NEG+list(neg),'context_adherence':adh}
HOOK='five note hook: A, D, E, F sharp, then a low D'
P={
'suite':[
 C(f'[Main theme, full band hits on beat one, no intro]\n{{{HOOK}, played by bells and strings}}',16,['anime mobile game character trailer music','orchestral and electronic hybrid','heroic, sparkling, slightly over the top','soaring strings and french horns','glockenspiel and harp glissando','taiko and punchy electronic drums','120 BPM','polished wide mix']),
 C('[Same hook, sneaky comedy version]\n{very sparse pizzicato, lots of rests}\n{finger snaps and clarinet join}\n{upright bass groove, cheeky}',24,['playful sneaky pizzicato strings','finger snaps','upright bass','toy piano','bass clarinet','brushed snare','dry close room','mischievous cat burglar','120 BPM'],['epic','big drums'],'medium'),
 C('[Same hook, lone music box]\n{slow, sweet, a little uncanny}',10,['solo music box','sparse','close microphone','nostalgic','gentle','60 BPM'],['drums','bass','strings'],'medium'),
 C('[Same hook, 8-bit chiptune version]',14,['chiptune','NES square wave lead','bouncy arpeggios','light synthwave drums','showroom demo music','120 BPM'],['orchestra'],'medium'),
 C('[Final battle version of the hook, maximum intensity from the first beat]\n{accelerating stabs}\n{sudden dead stop}',12,['anime climax battle music','brass stabs','galloping strings ostinato','electric guitar power chords','double time drums','choir pads without words','rising key tension','150 BPM'],['calm'],'medium'),
 C('[Same hook, solo nylon guitar, late evening]\n{unhurried, ends unresolved}',14,['solo fingerpicked nylon guitar','warm intimate room','cozy','tender','sparse','80 BPM'],['drums','synth','epic'],'medium')],
'star':[
 C('[Deep space, almost nothing]\n{one soft felt piano note every few seconds}',12,['deep space ambient','felt piano','glassy evolving pad','warm sub drone','very slow','lonely and beautiful','vast reverb'],['drums','percussion','beat','arpeggio']),
 C('[Everything thins out to a cold empty hum]',10,['near silence','cold air drone','distant glass resonance','bare','no melody'],['drums','percussion','piano melody','warm strings']),
 C('[Warmth comes back very gently, never resolves]\n{two or three piano notes}',14,['soft warm string pad','felt piano','intimate','tender','very slow','sparse'],['drums','percussion','epic'])],
'hold':[C('[Cheap telephone hold music, already playing]',12,['bland corporate elevator music','general MIDI bossa nova','vibraphone melody','soft synthetic flute','rim click','sterile, cheerful, empty','104 BPM'],['epic','emotional','modern'])],
'carnival':[C('[Blaring jackpot fanfare, starts instantly on beat one]\n{tacky and too loud}',9,['tacky lottery game show fanfare','brassy big band','circus snare rolls','slot machine bells','crash cymbals','150 BPM'],['calm','minimal'])],
'organ':[C('[Colossal pipe organ chord from the first instant, swelling]\n{choir and timpani roll underneath}\n{hangs on the dominant, never resolves}',8,['massive cathedral pipe organ','wordless choir pad','timpani roll','cinematic riser','ultimate ability ready','overwhelming, golden','A7 sus chord building'],['drum beat','calm'])],
'water':[C('[Enormous bright chord blooms on beat one, then everything flows]\n{marimba and harp ripple like water}',12,['liquid crystalline','marimba and harp arpeggios','airy synth pads','soft four on the floor kick','clear, blue, uplifting','melodic deep house meets orchestra','120 BPM'],['dark','aggressive'])],
}
P.update({
'theme':[C(f'[Main theme, full band and choir hit on the very first beat, no intro]\n{{{HOOK}, carried by bells, strings and horns}}\n{{keeps climbing, ends on a big open chord}}',14,['anime gacha game character reveal trailer music','symphonic orchestra with modern electronic drums','heroic, glittering, slightly over the top','soaring violins and french horns','glockenspiel and harp glissandi','deep taiko and tight punchy kick','bright choir pad','120 BPM','wide cinematic master'])],
'sneak':[C('[Sneaky comedy underscore]\n{pizzicato strings tiptoe, lots of rests}\n{finger snaps and bassoon answer}\n{little xylophone giggle}',24,['playful pizzicato strings','finger snaps','upright bass','bassoon and clarinet','xylophone','brushed snare','dry close recording','mischievous cat burglar, light on its feet','cartoon heist','112 BPM'],['epic','synth','sub bass','electronic drums','pads'])],
'chip':[C('[Showroom demo loop, starts instantly]\n{square wave lead, bouncy arpeggio, tiny drums}',14,['pure 8-bit chiptune','NES square and triangle waves','noise channel drums','cheerful arcade attract mode','bitcrushed','126 BPM'],['orchestra','strings','modern bass'])],
'battle':[C('[Climax from the first beat, maximum intensity]\n{brass stabs, galloping strings, electric guitar, choir}\n{everything stops dead}',10,['anime final attack cut-in music','brass stabs','galloping string ostinato','distorted electric guitar power chords','fast double time drums','wordless choir','triumphant','150 BPM'],['calm','breakdown'])],
'guitar':[C('[Late evening, one guitar in a small room]\n{unhurried fingerpicking, never quite resolves}',14,['solo fingerpicked nylon guitar','close warm microphone','soft finger noise','cozy','tender','sparse','76 BPM'],['drums','synth','bass','strings','percussion'])],
})
# 第二版：片子放慢、多了实测纸和「不用全装」，补几段长一点的
P.update({
'count':[C('[Light steady groove, already playing from the first instant]\n{marimba ostinato in even eighth notes, pizzicato bass on one and three}\n{glockenspiel answers every second bar}\n{same energy all the way to the end}',26,['quiz show thinking music','marimba ostinato','pizzicato strings','light shaker','soft upright bass','glockenspiel','dry close recording','curious, tidy, a little smug','continuous','steady 112 BPM'],['epic','big drums','cymbal crash','synth','sad','silence','long pauses','slow build'])],
'tiptoe':[C('[Tiptoe comedy underscore, starts instantly, steady all the way]\n{pizzicato strings and bass clarinet walk on tiptoe}\n{finger snaps on two and four, short cheeky xylophone answers}\n{plenty of air between the notes}',36,['playful pizzicato strings','bass clarinet','finger snaps','upright bass','xylophone','brushed snare','dry close recording','mischievous, sulky, light on its feet','steady 112 BPM'],['epic','synth','sub bass','big drums','cymbal crash'])],
'mirror':[C('[Hall of mirrors, starts instantly]\n{three music boxes play the same little phrase slightly apart, like echoes that do not recognise each other}\n{glass harmonica shimmer underneath}\n{ends hanging}',14,['celesta','music box','glass harmonica','eerie but cute','slow waltz','sparse','wide stereo','90 BPM'],['drums','bass','horror','brass'],'medium')],
'evening':[C('[Late evening, one nylon guitar in a small room, starts instantly]\n{unhurried fingerpicking, warm, simple, even}\n{keeps rolling gently, never quite resolves}',34,['solo fingerpicked nylon guitar','close warm microphone','soft finger noise','cozy','tender','sparse','steady 76 BPM'],['drums','synth','bass','strings','percussion'])],
})
def run(name,seed):
    f=f'music/raw/{name}_{seed}.mp3'
    if os.path.exists(f): return f'{f} 已有'
    t=time.time(); b,h=post('/v1/music?output_format=mp3_48000_320',{'model_id':'music_v2_5','seed':seed,'composition_plan':{'chunks':P[name]}},timeout=400,retries=5,raw=True); open(f,'wb').write(b)
    return f'{f} {len(b)//1024}KB {time.time()-t:.0f}s '+str({k:v for k,v in h.items() if any(x in k.lower() for x in ('cost','credit','song','character'))})
if __name__=='__main__':
    jobs=[(n.split(':')[0],int(s)) for n in sys.argv[1:] for s in (n.split(':')[1] if ':' in n else '1').split(',')]
    with ThreadPoolExecutor(2) as ex:
        for j,r in zip(jobs,ex.map(lambda j:(lambda:run(*j))(),jobs)): print(r,flush=True)
