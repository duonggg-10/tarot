from flask import Flask, render_template, request, jsonify
from bytez import Bytez
import random

app = Flask(__name__)
app.secret_key = "tarot_secret_key_mystic"

# Cấu hình Bytez SDK
KEY = "229e25528918a3f8bf259a56fed364e6"
sdk = Bytez(KEY)

AI_MODELS = {
    "deep": "anthropic/claude-opus-4-5",
    "balanced": "openai/gpt-4o",
    "fast": "openai/gpt-4o-mini"
}

# Danh sách bài Tarot
TAROT_DECK = []
major_cards = ["The Fool", "The Magician", "The High Priestess", "The Empress", "The Emperor", "The Hierophant", "The Lovers", "The Chariot", "Strength", "The Hermit", "Wheel of Fortune", "Justice", "The Hanged Man", "Death", "Temperance", "The Devil", "The Tower", "The Star", "The Moon", "The Sun", "Judgement", "The World"]
major_emojis = ["🃏", "🪄", "🌙", "👑", "🏛️", "⛪", "❤️", "🛒", "🦁", "🕯️", "🎡", "⚖️", "🙃", "💀", "🍷", "😈", "⚡", "🌟", "🌕", "☀️", "🎺", "🌍"]

for i, name in enumerate(major_cards):
    TAROT_DECK.append({"id": i, "name": name, "emoji": major_emojis[i], "suit": "Major"})

suits = ["Wands", "Cups", "Swords", "Pentacles"]
emojis = {"Wands": "🪄", "Cups": "🏆", "Swords": "⚔️", "Pentacles": "🪙"}
ranks = ["Ace", "2", "3", "4", "5", "6", "7", "8", "9", "10", "Page", "Knight", "Queen", "King"]
for s in suits:
    for r in ranks:
        TAROT_DECK.append({"id": len(TAROT_DECK), "name": f"{r} of {s}", "emoji": emojis[s], "suit": s})

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/draw', methods=['POST'])
def draw_cards():
    try:
        data = request.json
        deck_type = data.get('deck_type', 'major')
        current_deck = [c for c in TAROT_DECK if c['suit'] == 'Major'] if deck_type == 'major' else TAROT_DECK
        drawn = random.sample(current_deck, 3)
        for card in drawn:
            card['is_reversed'] = random.choice([True, False])
        return jsonify({"cards": drawn})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/read', methods=['POST'])
def get_reading():
    try:
        data = request.json
        question = data.get('question', '')
        cards = data.get('cards', [])
        chat_history = data.get('history', [])
        ai_speed = data.get('ai_speed', 'deep')
        
        model_id = AI_MODELS.get(ai_speed, AI_MODELS["deep"])
        
        cards_desc = [f"{c['name']} ({'Ngược' if c.get('is_reversed') else 'Xuôi'})" for c in cards]
        cards_str = ", ".join(cards_desc)
        
        # System Prompt THÔNG MINH & LINH HOẠT
        system_instruction = """Bạn là một bậc thầy Tarot huyền bí, sâu sắc và đầy thấu cảm. 
        PHONG CÁCH: Ngôn ngữ triết lý, giàu hình ảnh, sử dụng Tiếng Việt nghệ thuật.
        
        QUY TẮC PHẢN HỒI:
        1. Đọc vị câu hỏi của người dùng để trả lời đúng trọng tâm.
        2. Nếu là chào hỏi (Hi, Hello...): Hãy chào đón họ bằng phong thái của một bậc thầy và dẫn dắt họ vào việc khám phá các lá bài đã rút.
        3. Nếu hỏi về TÊN/CHỮ CÁI: Hãy sử dụng trực giác để liên tưởng hình ảnh lá bài với các chữ cái và tên tiếng Việt cụ thể. Đừng từ chối, hãy đưa ra gợi ý dựa trên năng lượng lá bài.
        4. Nếu hỏi về TÌNH YÊU/SỰ NGHIỆP: Hãy tập trung giải mã ý nghĩa Quá khứ - Hiện tại - Tương lai của 3 lá bài theo khía cạnh đó.
        
        ĐỊNH DẠNG:
        - Dùng Markdown (##, ###, **, >).
        - KHÔNG dùng khung ASCII Art (╔═══╗).
        - Trình bày mạch lạc, sạch sẽ, không quá dài dòng nhưng phải đủ sâu sắc.
        - Các thông điệp quan trọng nên để trong blockquote (>)."""
        
        messages = []
        if not chat_history:
            messages.append({"role": "user", "content": f"{system_instruction}\n\nCâu hỏi: {question}\nCác lá bài đã rút: {cards_str}"})
        else:
            for msg in chat_history:
                messages.append(msg)
            messages.append({"role": "user", "content": f"Tiếp tục trả lời dựa trên ngữ cảnh: {question}"})

        model = sdk.model(model_id)
        results = model.run(messages)
        
        res_output = getattr(results, 'output', results)
        if isinstance(res_output, dict):
            output = res_output.get('content', str(res_output))
        elif isinstance(res_output, list) and len(res_output) > 0:
            item = res_output[0]
            output = item.get('content', str(item)) if isinstance(item, dict) else str(item)
        else:
            output = str(res_output)

        return jsonify({"output": output})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
