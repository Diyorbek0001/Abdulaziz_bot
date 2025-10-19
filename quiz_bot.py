import json
import random
import sys
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Load questions from JSON
def load_questions(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            questions = json.load(f)
    except Exception as e:
        print(f"Error loading JSON file: {e}", file=sys.stderr)
        return []
    return questions

# Bot state
user_states = {}
questions = load_questions('questions.json')
print(f"Loaded {len(questions)} questions from questions.json.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not questions:
        await update.message.reply_text("No quiz questions found. Please check your JSON file.")
        return
    await update.message.reply_text(
        "Welcome to the Quiz Bot!\nChoose mode:",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Ordered", callback_data='mode_ordered')],
            [InlineKeyboardButton("Random", callback_data='mode_random')]
        ])
    )

async def mode_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    mode = query.data.split('_')[1]
    user_id = query.from_user.id
    if not questions:
        await query.edit_message_text("No quiz questions available.")
        return
    user_states[user_id] = {
        'mode': mode,
        'index': 0,
        'order': list(range(len(questions)))
    }
    if mode == 'random':
        random.shuffle(user_states[user_id]['order'])
    await send_question(query, user_id)

async def send_question(query, user_id):
    state = user_states[user_id]
    idx = state['order'][state['index']]
    q = questions[idx]
    options = [q['right']] + q['wrongs']
    options = [str(opt) for opt in options if isinstance(opt, str) and opt.strip()]
    random.shuffle(options)
    # Store options for answer checking
    state['current_options'] = options
    keyboard = [[InlineKeyboardButton(opt, callback_data=f'answer_{i}')] for i, opt in enumerate(options)]
    await query.edit_message_text(
        f"{q['question']}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    state = user_states.get(user_id)
    if not state or 'current_options' not in state:
        await query.edit_message_text("Please start the quiz with /start.")
        return
    idx = state['order'][state['index']]
    q = questions[idx]
    selected_idx = int(query.data.split('_', 1)[1])
    selected = state['current_options'][selected_idx]
    if selected == q['right']:
        msg = f"✅ Correct!\nQuestion: {q['question']}"
    else:
        msg = f"❌ Wrong!\nQuestion: {q['question']}\nCorrect answer: {q['right']}"
    state['index'] += 1
    if state['index'] < len(questions):
        await query.edit_message_text(msg)
        next_idx = state['order'][state['index']]
        next_q = questions[next_idx]
        options = [next_q['right']] + next_q['wrongs']
        options = [str(opt) for opt in options if isinstance(opt, str) and opt.strip()]
        random.shuffle(options)
        state['current_options'] = options
        keyboard = [[InlineKeyboardButton(opt, callback_data=f'answer_{i}')] for i, opt in enumerate(options)]
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text=next_q['question'],
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await query.edit_message_text(msg + "\nQuiz finished!")
        user_states.pop(user_id)

if __name__ == '__main__':
    TOKEN = '7418682055:AAFz1Au-nRMs8PmEt5k26uR5htsvYQcopow'
    print("Starting Telegram Quiz Bot...")
    try:
        app = Application.builder().token(TOKEN).build()
        app.add_handler(CommandHandler('start', start))
        app.add_handler(CallbackQueryHandler(mode_select, pattern='^mode_'))
        app.add_handler(CallbackQueryHandler(answer, pattern='^answer_'))
        app.run_polling()
    except Exception as e:
        print(f"Bot failed to start: {e}", file=sys.stderr)
