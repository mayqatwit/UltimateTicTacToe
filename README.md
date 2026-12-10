To run the program, you must download the required modules, so you must set up your enviroment as follows:

```
python -m venv .venv
source .venv/bin/activate # or whatever your shell's activation script is
pip install -r requirements.txt
```
To then run the main program, simply run :
```
python main.py
```

Currently, this will start a game against an agent with a depth of 5. For your turn, it will show you all available moves (board, space). Input your move as two space seperated integers. The agent will then make a move, and play will contiunue until the game is over. 

If you would like to recreate the calculations from our report, all of the code is there it is just commented out. Uncomment them and run them if you would like to see how the performance may differ for your machine.