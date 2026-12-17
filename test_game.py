"""Run python3 test_game.py with Node installed."""
import json
import subprocess
import unittest
from engine import new_game, play, undo, hint

units=[]
for i in range(9):
    units += [list(range(9*i,9*i+9)),list(range(i,81,9)),
              [27*(i//3)+3*(i%3)+j+9*k for j in range(3) for k in range(3)]]
peers=[set().union(*(u for u in units if i in u))-{i} for i in range(81)]


def solutions(board,limit=2):
    # Independent solver using sets rather than bit masks.
    choices=set(range(1,10))
    selected=-1
    for i,v in enumerate(board):
        if not v:
            values=set(range(1,10))-{board[j] for j in peers[i]}
            if not values: return 0
            if selected==-1 or len(values)<len(choices):
                selected=i
                choices=values
                if len(values)==1: break
    if selected==-1:
        return int(all(len({board[j] for j in u})==9 for u in units))
    total=0
    for v in choices:
        board[selected]=v
        total+=solutions(board,limit-total)
        board[selected]=0
        if total>=limit: return total
    return total


def browser(code):
    return json.loads(subprocess.check_output(["node","--input-type=module","-e",code]))


class SudokuTests(unittest.TestCase):
    def test_uniqueness_and_parity(self):
        seeds=[1,1899,2147483646]+[1+999983*k for k in range(1,48)]
        games=[[level,seed] for level in range(3) for seed in seeds]
        results=browser("""import {new_game} from './dist/engine.mjs';
            console.log(JSON.stringify(%s.map(([l,s])=>new_game(l,s))));"""%json.dumps(games))
        self.assertEqual(len(results),150)
        for (level,seed),web in zip(games,results):
            g=new_game(level,seed)
            self.assertEqual(web,g)
            self.assertEqual(solutions(g["given"].copy()),1)
            self.assertTrue(all({g["answer"][i] for i in u}==set(range(1,10)) for u in units))
            self.assertTrue(all(not v or v==g["answer"][i] for i,v in enumerate(g["given"])))
            self.assertFalse(g["given"][g["selected"]])
            self.assertTrue(0<=81-g["given"].count(0)-[41,33,27][level]<=4)

    def test_gameplay(self):
        g=new_game(0,1899)
        self.assertEqual(play(g,0,5,False),"given")
        for i,n in ((-1,1),(81,3),(50,10),(63,-1)):
            self.assertEqual(play(g,i,n,False),"blocked")
        self.assertFalse(undo(g))
        for i,n,p,result in [(39,9,True,"note"),(40,1,False,"mistake"),(40,1,False,"same"),
                             (40,0,False,"erased"),(40,9,False,"correct")]:
            self.assertEqual(play(g,i,n,p),result)
        self.assertEqual(g["notes"][39],0)
        self.assertTrue(undo(g))
        self.assertEqual(g["notes"][39],512)
        self.assertEqual(g["mistakes"],1)
        self.assertEqual(hint(g),"correct")
        self.assertEqual(g["cells"][40],9)
        self.assertEqual(play(g,40,7,True),"occupied")
        for _ in range(39): hint(g)
        self.assertTrue(g["won"])
        self.assertEqual(g["hints"],40)
        self.assertFalse(undo(g))
        self.assertEqual(g["cells"],g["answer"])
        self.assertEqual(play(g,40,1,False),"blocked")

    def test_move_parity(self):
        web=browser("""import {new_game,play,undo,hint} from './dist/engine.mjs';
            let g=new_game(2,995);
            for(let i=0;i<180;i++){
              play(g,i%81,i%10,i%3===1);
              if(i%7===4)undo(g);
              if(i%12===4)hint(g);
            }
            console.log(JSON.stringify(g));""")
        g=new_game(2,995)
        for i in range(180):
            play(g,i%81,i%10,i%3==1)
            if i%7==4: undo(g)
            if i%12==4: hint(g)
        self.assertEqual(web,g)

if __name__=="__main__":
    unittest.main(verbosity=2)
