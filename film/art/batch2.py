import sys,concurrent.futures as cf
from nb3 import call; from char import *
R=['ref/idle_blank.png','ref/canon.png','ref/refuse_blank.png']
PROP="Same head-to-body proportions and same colours as the first reference image."
J={
 'walk_lantern':'walking calmly toward the right in a three-quarter view, mid-step, her right hand raised holding a small green paper-and-metal lantern with a soft pale-green pane, her left arm hugging a dark-green ledger book to her chest, hair and tail trailing behind to the left.',
 'write':'kneeling and leaning forward over a low wooden writing board on the floor, three-quarter view facing right, holding a dark-blue pen in her right hand and writing on a sheet of blank cream paper, concentrated, tail resting behind her on the left.',
 'fold':'sitting on the floor facing the viewer, both hands in front of her carefully folding a small light-blue paper cube, a few finished blue paper cubes next to her knees, tail curling around the cubes.',
 'leap':'leaping up and diving toward the right in a dynamic side view, both arms stretched forward like a dive into water, legs kicked back, hair, apron and whale tail streaming behind her to the left, joyful energetic arc.',
 'swim_down':'swimming straight DOWN under water, body almost vertical and head at the bottom of the picture, arms reaching down in front, legs and whale tail up, long hair floating upward in soft waves.',
 'swim_side':'swimming horizontally toward the right under water like a dolphin, arms relaxed along the body, legs together, whale tail kicking, long hair flowing back to the left in soft waves.',
 'dance':'dancing happily on one foot, facing the viewer, one arm raised high and the other stretched out to the side with an open hand, skirt twirling, hair and whale tail swinging, NO headset and NO controllers.',
 'arms_crossed':'standing with both arms crossed firmly over her chest, body turned slightly to the left, chin up in a sulky proud attitude, tail raised up stiffly behind her.',
 'point':'standing facing the viewer, left hand on her hip, right arm fully stretched out to the right side of the picture pointing with one finger like a presenter, tail relaxed.',
 'hug_mochi':'standing facing the viewer and hugging a round soft white mochi creature the size of her torso with both arms; the mochi has a tiny daisy on its head and a teal fish tail hanging down, and the mochi has two small dot eyes; her tail curls contentedly.',
 'sit_tv':'sitting on the floor in side view facing right, knees up, hugging a round white mochi cushion with a tiny daisy on it, leaning forward with interest as if watching a small television, tail lying on the floor to the left.',
 'sign':'standing facing the viewer, holding up a large completely blank white rectangular cardboard sign with both hands in front of her body just below her chin; the sign is empty with no text.',
 'crouch':'sitting on the floor hugging her knees, small and lonely, front view, head slightly lowered, tail wrapped around her feet, long hair falling around her.',
 'reach_up':'standing on tiptoe in three-quarter view facing right, one arm stretched as high as possible with an open hand to catch something falling gently from above, looking up, hair flowing down.',
 'sleep':'sleeping peacefully lying on her stomach on the floor, head resting sideways on her folded arms facing the viewer, legs out behind, one single whale tail draped behind her, hair spread around.',
 'tail_swing':'spinning around with her back three-quarters to the viewer, her big navy whale tail swinging in a wide powerful arc to the right side like a bat hitting a ball, hair whipping around, arms out for balance.',
}
def go(k):
    m=call(P(J[k],extra=PROP),R,f'gen/{k}',aspect='1:1',size='4K',background='TRANSPARENT'); return k,m['finish'],m['sec']
want=sys.argv[1:] or list(J)
with cf.ThreadPoolExecutor(5) as ex:
    fs={ex.submit(go,k):k for k in want}
    for f in cf.as_completed(fs):
        try: print(*f.result(),flush=True)
        except BaseException as e: print('ERR',fs[f],str(e)[:300],flush=True)
