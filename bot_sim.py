
from flask import Flask, request
import logging

logging.basicConfig(filename='bot_sim.log', level=logging.INFO, format='%(asctime)s - %(message)s')

app = Flask(__name__)

# Diccionario para almacenar posiciones abiertas
positions = {}

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json
    symbol = data["ticker"]
    action = data["action"]
    side = data["side"]
    qty = float(data.get("qty", 0))
    price = float(data.get("price", 0))
    dynamic_trail = float(data.get("dynamicTrail", 0))

    if action == "entry":
        positions[symbol] = {"side": side, "qty": qty, "entry_price": price, "dynamic_trail": dynamic_trail}
        logging.info(f"ENTRY {side} {symbol} {qty} @ {price} | Trail: {dynamic_trail}")

    elif action == "partial_close":
        if symbol in positions and positions[symbol]["qty"] > 0:
            positions[symbol]["qty"] -= qty
            if positions[symbol]["qty"] <= 0:
                positions.pop(symbol)
                logging.info(f"PARTIAL CLOSE {side} {symbol} fully closed by partial close @ {price}")
            else:
                logging.info(f"PARTIAL CLOSE {side} {symbol} {qty} | Remaining: {positions[symbol]['qty']}")
        else:
            logging.warning(f"PARTIAL CLOSE called for {symbol} but no open position found")

    elif action == "exit":
        if symbol in positions and positions[symbol]["qty"] > 0:
            qty_to_exit = positions[symbol]["qty"]
            logging.info(f"EXIT {side} {symbol} {qty_to_exit} @ {price}")
            positions.pop(symbol)
        else:
            logging.warning(f"EXIT called for {symbol} but no open position found")

    return {"status": "ok", "positions": positions}


if __name__ == "__main__":
    app.run(port=5000)
