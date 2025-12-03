from flask import Flask, render_template, request
import random

app = Flask(__name__)

# Card suits, ranks, and values
suits = ["Hearts", "Diamonds", "Clubs", "Spades"]
ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
values = {"2":2,"3":3,"4":4,"5":5,"6":6,"7":7,"8":8,"9":9,"10":10,"J":10,"Q":10,"K":10,"A":11}

def create_deck():
    """Creates and shuffles a deck of 52 cards"""
    deck = [(rank, suit) for suit in suits for rank in ranks]
    random.shuffle(deck)
    return deck

def hand_value(hand):
    """Calculates the total value of a hand, adjusting Aces"""
    total = sum(values[card[0]] for card in hand)
    aces = sum(1 for card in hand if card[0] == "A")
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
    return total

# Global game state
game_state = {}

def bot_play(state):
    """Bot hits until reaching 17 or higher"""
    while hand_value(state["bot"]) < 17:
        state["bot"].append(state["deck"].pop())

@app.route("/", methods=["GET", "POST"])
def home():
    global game_state

    if request.method == "POST":
        action = request.form.get("action")
        
        if action == "hit":
            # Player hits
            game_state["user"].append(game_state["deck"].pop())
            if hand_value(game_state["user"]) > 21:
                # Player busted → Bot plays to reveal cards
                bot_play(game_state)
                game_state["message"] = "You busted! Bot 1 wins!"
        
        elif action == "stay":
            # Player stays → Bot plays
            bot_play(game_state)
            user_total = hand_value(game_state["user"])
            bot_total = hand_value(game_state["bot"])
            
            if bot_total > 21:
                game_state["message"] = "Bot 1 busted! You win!"
            elif user_total > bot_total:
                game_state["message"] = "You win!"
            elif user_total < bot_total:
                game_state["message"] = "Bot 1 wins!"
            else:
                game_state["message"] = "It's a tie!"
    
    else:
        # New game
        deck = create_deck()
        user = [deck.pop(), deck.pop()]
        bot = [deck.pop(), deck.pop()]
        game_state = {"deck": deck, "user": user, "bot": bot, "message": ""}

    return render_template("index.html", game=game_state, hand_value=hand_value)

if __name__ == "__main__":
    app.run(debug=True)
