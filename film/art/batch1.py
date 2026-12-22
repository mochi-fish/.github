import sys,concurrent.futures as cf,json
from nb3 import call; from char import *
R=['ref/canon.png','ref/dsh_crop.png','ref/sessionless_crop.png']
J={
 'refuse_blank':(['ref/canon.png'],'Edit this exact image: remove the two black eyes, the two eyebrows and the mouth, and fill those spots with the same flat skin colour. Keep absolutely everything else pixel-identical: same pose, same size, same position, same colours, both pink blush ovals stay. Transparent background.'),
 'idle_blank':(R,P('standing relaxed, facing the viewer straight on, feet together, both hands loosely clasped in front of her apron, tail curling out to the left side of the picture.')),
 'back_sit':(R,P('seen from BEHIND, sitting on the ground with her legs folded to one side, looking slightly up into the distance; we see the back of her head, long hair flowing down, the back of the headband, the big white apron bow at her waist, and her whale tail resting on the ground to the right.',blank=False)),
 'sleep_blank':(R,P('curled up asleep on her side like a small sleeping animal, knees tucked up, hugging her own whale tail like a pillow, head resting on it, hair spread softly around her, face toward the viewer.')),
}
def go(k):
    refs,p=J[k]; m=call(p,refs,f'gen/{k}',aspect='1:1',size='4K',background='TRANSPARENT'); return k,m['saved'],m['finish'],m['sec']
with cf.ThreadPoolExecutor(4) as ex:
    for f in cf.as_completed([ex.submit(go,k) for k in J]):
        try: print(*f.result(),flush=True)
        except BaseException as e: print('ERR',str(e)[:300],flush=True)
