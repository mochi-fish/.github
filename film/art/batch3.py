import sys,concurrent.futures as cf
from nb3 import call; from char import *
R=['ref/idle_blank.png','ref/canon.png','ref/mochi.jpg']
PROP="Same head-to-body proportions and same colours as the first reference image."
MO="The mochi-fish must match the third reference: a big, smooth, plump, completely FACELESS pure white blob (no eyes, no mouth, no arms) with a two-lobed bright teal fish tail, each lobe with one darker teal stroke, and a white daisy with a yellow centre lying on it."
J={
 'hug_mochi':(R,'standing facing the viewer, hugging the big white mochi-fish in front of her chest with both arms, its teal tail sticking out to the right side; her own whale tail curls contentedly on the left. '+MO),
 'sit_tv':(R,'kneeling in seiza on the floor in side view facing right, legs fully folded under and completely covered by her long navy skirt, leaning forward with interest, hugging the white mochi-fish on her lap, whale tail lying on the floor to the left. '+MO),
 'crouch':(['ref/idle_blank.png','ref/canon.png','ref/refuse_blank.png'],'sitting sideways on the floor facing right with her long navy skirt spread out on the ground covering her legs completely, only the tips of the shoes peeking out, arms wrapped around her own knees through the skirt, head lowered and small, lonely mood, whale tail curled around her on the ground.'),
}
def go(k):
    r,p=J[k]; m=call(P(p,extra=PROP),r,f'gen/{k}',aspect='1:1',size='4K',background='TRANSPARENT'); return k,m['finish'],m['sec']
with cf.ThreadPoolExecutor(3) as ex:
    fs={ex.submit(go,k):k for k in (sys.argv[1:] or J)}
    for f in cf.as_completed(fs):
        try: print(*f.result(),flush=True)
        except BaseException as e: print('ERR',fs[f],str(e)[:300],flush=True)
