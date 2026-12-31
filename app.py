
import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

WEBHOOK = os.environ.get("DISCORD_WEBHOOK")
SECRET = os.environ.get("API_SECRET")

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "service": "Discord Checkout"
    })

@app.route("/pedido", methods=["POST"])
def pedido():

    if not SECRET or not WEBHOOK:
        return jsonify({"erro": "Servidor não configurado"}), 503

    if request.headers.get("Authorization") != f"Bearer {SECRET}":
        return jsonify({"erro": "Não autorizado"}), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"erro": "Dados inválidos"}), 400

    numero = str(data.get("numero", "Não informado"))[:100]
    total = str(data.get("total", "Não informado"))[:100]
    status = str(data.get("status", "Não informado"))[:100]
    produtos = data.get("produtos", [])

    if not isinstance(produtos, list) or len(produtos) > 15:
        return jsonify({"erro": "Lista de produtos inválida"}), 400

    itens = []

    for p in produtos:
        if not isinstance(p, dict):
            return jsonify({"erro": "Produto inválido"}), 400

        nome = str(p.get("nome", "Produto"))[:100]
        qtd = p.get("quantidade", 1)

        if not isinstance(qtd, int) or qtd < 1:
            return jsonify({"erro": "Quantidade inválida"}), 400

        itens.append(f"• {nome} — {qtd}x")

    embed = {
        "title": "🛒 Novo pedido recebido",
        "color": 3447003,
        "fields": [
            {"name": "Pedido", "value": numero},
            {"name": "Produtos", "value": "\n".join(itens)[:1000] or "Não informado"},
            {"name": "Total", "value": total},
            {"name": "Status", "value": status}
        ]
    }

    try:
        r = requests.post(
            WEBHOOK,
            json={"embeds": [embed]},
            timeout=10
        )
        r.raise_for_status()
    except requests.RequestException:
        return jsonify({"erro": "Falha ao enviar notificação"}), 502

    return jsonify({"sucesso": True}), 200
