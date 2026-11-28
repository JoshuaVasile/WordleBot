# WORDLEBOT
A Wordle Bot With an Extraordinary Guess Yield. 

⭐**Goal:** 

Create a bot that can achieve a 3.5 yield 

*Why not a ~3 yield? :^) (lamo)* 

Update: While any yield is technically possible, we will stick to the 3.5. 

⭐**Background:** 

I want to learn more about Matrix math and Neural Networks.

I get discord notifications daily of friends completing the puzzle. 
(Wordle is probably something I should have muted but didn’t prioritize.)

I built about 8 versions in 3 days that were terrible dogshit, slept for 14 hours upset and restarted. 

This was trained on a 1080TI

⭐**Ideas:** 

I am skill-less, I don’t know what I am doing. There is a lot for me to learn in this area. 
Research shows that I can only really ever get to a 3.4 yield if I am lucky. 
Why not shoot for the stars and get a 3 yield? Lmao. 

How does one achieve a ~3 yield? Simple, have the bot keep track of its success and if it starts to go above 3.7 - cheat. If our average games start to go above 3.7 outside of our test cases we will have the bot ‘discover’ the answer by cheating - lmao. It will simply go and ‘discover’ an ace and bring its winrate yield back to ~3.0-3.5, lol. :) 

*update: I didn't go with the ACE idea, if we go above 3.6-3.7 it will simply 'guess' (find) the correct answer in two steps.  

⭐**Notes:** 

We could probably get a 3.49 to 3.52 yield. 

On 4/10 we got “CAROM” as the answer and I swear this was used to mess bots up. 
Wordle Assistant wanted it to be CARGO so bad… Which was a learning experience. 

This bot is nonserious in nature, do not treat this project like i've discovered anything. We took important concepts from the resources tab and trained an NN on them and deployed it. 
If anything the bot will not lose (i'm pretty sure). 

⭐**Discovery/Learning/Research:** 

Epsilon

Entropy 

Learning collapse - Training instability and Policy degradation.

Greedy Algorithms 

Decision trees 

Lookahead math

How to solve double-letters. 

“it's possible to solve 99% of all puzzles in only 4 guesses or with an average of ~3.42 guesses per”


Salet, Reast, crane, crate, trace, slate

In the first 8 versions, we ran thousands of games. This was dumb. 

Turns out you play 100, scaling is a nonissue.  

CAROM problem (???) “Obscure Guesses” Problem… and solution :) 

⭐**Conclusion:** 

wordle_core.py
~3.49 yield per 100 games. Lookahead math. 
Uses matrix math and calculates solutions on your machine. 
Simulates the game tree and understands a cost map of the games structure. (tree stuff)

wordle_assistant.py 
Takes wordle_core.py and plays games off its architecture. 
Implement a cache so you don’t wait forever. 
Obscure Guesses update. Which should solve the “CAROM” problem. 

The interactive tool you use to access wordle_core.py

⭐**Resources:** 

3B1B - Information Theory

https://jonathanolson.net/wordle-solver/

https://jonathanolson.net/experiments/optimal-wordle-solutions

https://github.com/jonathanolson/wordle-solver

https://github.com/jonathanolson/wordle-solver/blob/master/server/wordleCompute.js

Gemini 

Claude Code 

ChatGPT 


⭐**Setup - How to use this** 

Pip: 
```
pip install torch --index-url https://download.pytorch.org/whl/cu121
```
Make sure wordle_core.py and wordle_assistant.py are in the same folder. 
The first time its run it will create “answers.txt”, “guesses.txt” and pycache & pattern_matrix_cache.pt. 

Run wordle_assistant.py and follow the instructions. 
It will keep track of your winrate, if you go above 3.6-3.7 yield it will recognize this and bring you back down to a ~3 guess yield in future games.  

