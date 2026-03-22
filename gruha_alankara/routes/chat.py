from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from gruha_alankara.app import socketio
from flask_socketio import emit

chat_bp = Blueprint('chat', __name__)

DESIGN_KNOWLEDGE = {
    'styles': {
        'modern': 'Modern design features clean lines, neutral colors, and minimal clutter. It uses materials like glass, steel, and concrete. Perfect for urban homes that value functionality and sophistication.',
        'traditional indian': 'Traditional Indian design celebrates heritage through carved woodwork, rich fabrics like silk and brocade, brass accents, and vibrant colors. Think Rajasthani jaalis, South Indian pillars, and intricate motifs.',
        'minimalist': 'Minimalist design follows "less is more" — monochromatic palettes, clean surfaces, and only essential furniture. Inspired by Japanese wabi-sabi philosophy.',
        'luxury': 'Luxury design combines premium materials (marble, velvet, gold accents), bespoke furniture, and dramatic lighting to create opulent, statement interiors.',
    },
    'rooms': {
        'living room': 'For living rooms, focus on a focal point (TV unit or fireplace), comfortable seating arrangement, good lighting layers, and a unifying rug.',
        'bedroom': 'Bedrooms should prioritize comfort — start with the bed as the anchor, then build storage, lighting, and ambience around it.',
        'kitchen': 'Kitchens need the work triangle (sink, stove, fridge), ample storage, good ventilation, and durable surfaces like granite or quartz.',
        'bathroom': 'Bathrooms benefit from large mirrors, layered lighting, waterproof flooring, and smart storage to avoid clutter.',
    },
    'budget': {
        'low': 'For budgets under ₹1 lakh, focus on paint, lighting upgrades, soft furnishings, and DIY decor. Small changes have big impact!',
        'medium': 'With ₹1-5 lakh, you can invest in quality sofa sets, modular wardrobes, accent lighting, and one or two statement pieces.',
        'high': 'Above ₹5 lakh, consider custom carpentry, imported furniture, smart home integration, and professional installation.',
    }
}

def get_bot_response(message):
    msg = message.lower().strip()

    if any(w in msg for w in ['hello', 'hi', 'hey', 'namaste', 'greet']):
        return "Namaste! 🏡 I'm your Gruha Alankara design assistant. I can help you choose a design style, understand room layouts, plan budgets, or guide you through our redesign process. What would you like to know?"

    if any(w in msg for w in ['modern', 'contemporary']):
        return DESIGN_KNOWLEDGE['styles']['modern'] + " Want to try Modern style for your room?"

    if any(w in msg for w in ['traditional', 'indian', 'rajasthani', 'classical', 'ethnic']):
        return DESIGN_KNOWLEDGE['styles']['traditional indian'] + " Traditional Indian works beautifully for family homes in India."

    if any(w in msg for w in ['minimalist', 'minimal', 'zen', 'japanese']):
        return DESIGN_KNOWLEDGE['styles']['minimalist'] + " Minimalism is trending heavily in Indian urban apartments right now."

    if any(w in msg for w in ['luxury', 'premium', 'royal', 'opulent']):
        return DESIGN_KNOWLEDGE['styles']['luxury'] + " Our Luxury style uses dramatic lighting and premium furniture recommendations."

    if any(w in msg for w in ['style', 'choose', 'which', 'recommend', 'suggest', 'best']):
        return """Great question! Here's a quick guide to choose:

🔹 **Modern** — You love clean lines, neutral colors, functionality
🔹 **Traditional Indian** — You want to celebrate Indian heritage, warmth
🔹 **Minimalist** — You prefer less clutter, calm spaces, simplicity  
🔹 **Luxury** — You want premium, dramatic, statement interiors

Which vibe matches your personality?"""

    if 'living room' in msg:
        return DESIGN_KNOWLEDGE['rooms']['living room']

    if 'bedroom' in msg:
        return DESIGN_KNOWLEDGE['rooms']['bedroom']

    if 'kitchen' in msg:
        return DESIGN_KNOWLEDGE['rooms']['kitchen']

    if 'bathroom' in msg or 'toilet' in msg:
        return DESIGN_KNOWLEDGE['rooms']['bathroom']

    if any(w in msg for w in ['budget', 'cost', 'price', 'money', 'rupee', 'expensive', 'cheap', 'afford']):
        return """Here's a rough budget guide for interior redesign in India:

💰 **Under ₹1 Lakh** — Paint, lighting, soft furnishings, DIY decor
💰 **₹1-5 Lakh** — Quality sofa, modular wardrobe, accent pieces
💰 **₹5-15 Lakh** — Full room transformation with custom furniture
💰 **₹15 Lakh+** — Luxury materials, smart home, premium installations

Your design report will include a detailed budget breakdown. Would you like to start a design?"""

    if any(w in msg for w in ['how', 'use', 'work', 'steps', 'process', 'start', 'begin', 'upload']):
        return """Here's how Gruha Alankara works:

1️⃣ **Upload** your room photo on the Design page
2️⃣ **Choose** your preferred style (Modern, Traditional, etc.)
3️⃣ **Generate** — our AI redesigns your room instantly
4️⃣ **Review** the design, analysis & furniture recommendations
5️⃣ **Iterate** — give feedback to refine the design
6️⃣ **Download** your full PDF report with budget plan

Ready to start? Click "New Design" in the dashboard!"""

    if any(w in msg for w in ['furniture', 'sofa', 'bed', 'table', 'chair', 'wardrobe']):
        return "Every design we generate comes with personalized furniture recommendations prioritized by importance, complete with estimated costs in INR. Upload your room photo to get started and see recommendations tailored to your chosen style!"

    if any(w in msg for w in ['color', 'colour', 'paint', 'palette', 'tone']):
        return """Color palettes by style:

🎨 **Modern**: Whites, greys, black accents, warm wood tones
🎨 **Traditional Indian**: Ochre, deep red, gold, saffron, emerald
🎨 **Minimalist**: Off-white, warm beige, soft sage, natural wood
🎨 **Luxury**: Champagne, deep navy, emerald green, gold accents

The AI will apply your chosen palette during image generation!"""

    if any(w in msg for w in ['report', 'pdf', 'download', 'save']):
        return "After each design generation, a full PDF report is automatically created. It includes: room analysis, design summary, furniture recommendations with costs, budget breakdown, and version history. You can download it directly from the result page!"

    if any(w in msg for w in ['feedback', 'change', 'modify', 'update', 'redo', 'again', 'refine']):
        return "You can refine your design as many times as you want! On the result page, enter feedback like 'make it brighter', 'add more plants', 'change the wall color to blue' — and we'll generate a new version. Each version is saved in your history!"

    if any(w in msg for w in ['thank', 'thanks', 'good', 'great', 'awesome', 'nice', 'helpful']):
        return "You're welcome! 😊 Feel free to ask anything about interior design, styles, budgets, or how to use the platform. Happy designing! 🏡"

    return """I'm here to help with:
• **Choosing a design style** — Modern, Traditional Indian, Minimalist, Luxury
• **Room-specific advice** — Living room, bedroom, kitchen, bathroom
• **Budget planning** — Cost estimates for different styles
• **How to use the platform** — Step-by-step guidance
• **Furniture & color advice** — Style-specific recommendations

What would you like to know?"""

@chat_bp.route('/chat')
@login_required
def chat_page():
    return render_template('chat.html')

@chat_bp.route('/chat/message', methods=['POST'])
@login_required
def chat_message():
    data = request.get_json()
    message = data.get('message', '').strip()
    if not message:
        return jsonify({'error': 'Empty message'}), 400
    response = get_bot_response(message)
    return jsonify({'response': response})

@socketio.on('send_message')
def handle_message(data):
    message = data.get('message', '').strip()
    if message:
        response = get_bot_response(message)
        emit('receive_message', {'message': response, 'sender': 'bot'})
