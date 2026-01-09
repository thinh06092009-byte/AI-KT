import os
from flask import Flask, render_template, request, jsonify, Response
from groq import Groq

app = Flask(__name__)

# 👉 DÙNG BIẾN MÔI TRƯỜNG (AN TOÀN)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = "Bạn là trợ lý AI Gen Z, nói chuyện thẳng, dễ hiểu."

history = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    global history
    user_msg = request.json.get("message")

    history.append({"role": "user", "content": user_msg})
    history = history[:1] + history[-10:]

    def stream():
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=history,
            stream=True
        )

        full_reply = ""
        for chunk in completion:
            if chunk.choices and chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                full_reply += text
                yield text

        history.append({"role": "assistant", "content": full_reply})

    return Response(stream(), mimetype="text/plain")

@app.route("/reset", methods=["POST"])
def reset():
    global history
    history = [{"role": "system", "content": SYSTEM_PROMPT}]
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
