from nb3 import call; from char import STYLE, CHAR, BLANK; from concurrent.futures import ThreadPoolExecutor
C="Character: exactly the same extremely fat round orange tabby cat as in the first reference image (same colours, same stripes, same cream muzzle and belly, same blush, same half-closed smug brown eyes with flat lids, same tiny cat smile, same tail)."
O="Single cat only, no girl, centred, nothing cropped, comfortable margin on all sides, no text, no props, fully transparent background."
J={
'flop':(' '.join([STYLE,C,"POSE: lying flat on its back like a melted rice cake, seen from the side and slightly above, huge round cream belly pointing up, four tiny legs sticking up in the air, head on the left, eyes closed in two happy curved lines, tongue tip out, completely unwilling to move.",O]),['gen/cat/sit_a.png'],'3:2'),
'walk':(' '.join([STYLE,C,"POSE: walking slowly to the right, side view, head turned slightly towards the viewer, belly almost dragging on the floor, tiny legs mid-step, tail up.",O]),['gen/cat/sit_a.png'],'3:2'),
'hold':(' '.join([STYLE,CHAR,"POSE: standing, front view, with both arms wrapped around the belly of the extremely fat orange tabby cat from the first reference and lifting it with great effort in front of her chest; the cat hangs down like a heavy soft bag, its tiny legs dangling, its half-closed smug eyes looking at the viewer; the cat is almost as wide as she is; her knees are slightly bent under the weight. The cat's head is below her chin and does not cover her face at all.",BLANK,"The cat keeps its own face.","Only the girl and the cat, centred, nothing cropped, comfortable margin on all sides, no text, fully transparent background."]),['gen/cat/sit_a.png','ref/canon.png','ref/idle_blank.png'],'1:1'),
}
def go(k): p,r,a=J[k]; return k,call(p,r,f'gen/cat/{k}',aspect=a,size='2K' if k!='hold' else '4K',background='transparent')['saved']
with ThreadPoolExecutor(3) as e: [print(x) for x in e.map(go,J)]
