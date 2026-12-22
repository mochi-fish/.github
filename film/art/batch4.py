import sys,concurrent.futures as cf
from nb3 import call; from char import *
R=['ref/idle_blank.png','ref/canon.png','ref/refuse_blank.png']
PROP="Same head-to-body proportions, same head size, same colours and same whale tail (on the left side of the picture) as the first reference image. She has exactly ONE whale tail and exactly two arms."
J={
 'shout':'standing facing the viewer straight on, shouting indignantly with her whole body: feet planted wide apart, knees slightly bent, upper body and head thrust forward toward the viewer, both arms thrown straight down and out to the sides of her skirt with tightly clenched fists, shoulders raised, apron and skirt flaring outward from the force, ears pinned back, hair locks swinging outward, whale tail raised up stiffly behind her on the left. Her hands are far away from the apron.',
 'diary':'standing facing the viewer, protectively hugging a closed thick teal hardcover diary flat against her chest with BOTH arms crossed over it, the book is upright, about as tall as her torso, plain teal cover with cream page edges and no text, no lock, no picture on it; one hand grips the top corner of the book and the other hand grips the lower edge; shoulders hunched, body turned slightly away as if saying you cannot have it.',
 'scrawl':'standing facing the viewer, her right arm (on the LEFT side of the picture) raised to shoulder height and stretched out to the left, gripping a thick blue wax crayon with a plain white paper wrapper in her closed fist like a small child does: the fingers and the thumb clearly wrap around the crayon, the blue crayon tip points to the upper left as if she is writing on an invisible wall beside her; her other hand is on her hip.',
 'tug':'three-quarter view facing left, pulling hard: both arms stretched out in front of her toward the lower LEFT of the picture at waist height, the two closed fists stacked one behind the other as if gripping a rope, but do NOT draw any rope; her whole body leans back to the right with all her weight, feet braced on the ground, skirt and hair swinging, whale tail stretched out to the right for balance.',
}
def go(k):
    n,*v=k.split('#'); m=call(P(J[n],extra=PROP),R,'gen/'+(n if not v else n+'_'+v[0]),aspect='1:1',size='4K',background='TRANSPARENT'); return k,m['finish'],m['sec']
want=sys.argv[1:] or list(J)
with cf.ThreadPoolExecutor(4) as ex:
    fs={ex.submit(go,k):k for k in want}
    for f in cf.as_completed(fs):
        try: print(*f.result(),flush=True)
        except BaseException as e: print('ERR',fs[f],str(e)[:300],flush=True)
