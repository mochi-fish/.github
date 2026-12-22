from nb3 import call; from char import STYLE; from concurrent.futures import ThreadPoolExecutor
C="Character: an extremely fat, round orange tabby stray cat, shaped like a soft rice cake (mochi): body is one big smooth squashed ball, tiny short legs barely visible under the belly, small rounded ears with pink inside, three darker-orange stripes on the forehead and two on each side, cream-white muzzle, chest and big belly, small pink triangle nose, short thick striped tail, three thin whiskers on each side."
O="Single full-body cat only, no girl, no other character, centred, nothing cropped, comfortable margin on all sides, no text, no props, fully transparent background."
J={
'sit_a':"POSE: sitting facing the viewer, front view, round as a ball, eyes half closed with a smug, sleepy, unbothered look, mouth a tiny calm cat smile.",
'sit_b':"POSE: sitting facing the viewer, front view, round as a ball, two simple solid black tall oval eyes with a small white highlight (the same eye style as the girl in the reference), tiny cat mouth, innocent blank look.",
}
def go(k): return k,call(' '.join([STYLE,"The reference shows the art style only: match its flat shapes, clean edges and simple shading.",C,J[k],O]),['ref/canon.png'],f'gen/cat/{k}',aspect='1:1',size='2K',background='transparent')['saved']
with ThreadPoolExecutor(2) as e: [print(x) for x in e.map(go,J)]
