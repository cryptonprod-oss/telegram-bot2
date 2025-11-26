import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram import ReplyKeyboardMarkup, KeyboardButton
from PIL import Image, ImageDraw, ImageFont

BOT_TOKEN = "8247302431:AAGF4akjR5d603jnjRZqRpw_RdSRVAKr8Mc"


class ProfessionalFiller:
    def __init__(self):
        self.template_path = "template.jpg"

    def create_document(self, line1, line2, line3):
        try:
            template = Image.open(self.template_path)
            draw = ImageDraw.Draw(template)

            # 🎯 ЖИРНЫЙ ШРИФТ:
            try:
                font = ImageFont.truetype("arialbd.ttf", 14)  # Жирный Arial
            except:
                try:
                    font = ImageFont.truetype("arial.ttf", 11)  # Обычный Arial (запасной)
                except:
                    font = ImageFont.load_default()

            text_color = (30, 30, 30)

            draw.text((288, 225), line1, fill=text_color, font=font)
            draw.text((288, 305), line2, fill=text_color, font=font)
            draw.text((288, 520), line3, fill=text_color, font=font)

            return template

        except Exception as e:
            print(f"Ошибка: {e}")
            return None


template_filler = ProfessionalFiller()


# 🎯 КЛАВИАТУРА С КНОПКОЙ
def get_main_keyboard():
    keyboard = [
        [KeyboardButton("📝 Заполнить заявление")],
        [KeyboardButton("ℹ️ Помощь")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start - показывает кнопку"""
    await update.message.reply_text(
        "📋 Бот для заполнения заявлений\n\n"
        "Нажми кнопку ниже чтобы начать:",
        reply_markup=get_main_keyboard()
    )


async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатия кнопки"""
    text = update.message.text

    if text == "📝 Заполнить заявление":
        await update.message.reply_text(
            "⚡ Отправь ТРИ строки через | :\n\n"
            "🔹 Пример:\n"
            "Иванов Иван Иванович 15.03.1990 | 17.11.2025 14:30 Иванов Иван Иванович | Иванов Иван Иванович 15.03.1990",
            reply_markup=get_main_keyboard()
        )

    elif text == "ℹ️ Помощь":
        await update.message.reply_text(
            "📝 Как использовать бот:\n\n"
            "1. Нажми 'Заполнить заявление'\n"
            "2. Отправь 3 строки через |\n"
            "3. Получи готовый документ!\n\n"
            "Формат:\n"
            "ФИО Дата_рождения | Дата_события Время ФИО | ФИО Дата_рождения",
            reply_markup=get_main_keyboard()
        )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений с данными"""
    try:
        text = update.message.text.strip()

        # Если это команда кнопки - пропускаем
        if text in ["📝 Заполнить заявление", "ℹ️ Помощь"]:
            return

        if '|' in text:
            parts = [part.strip() for part in text.split('|')]
        else:
            parts = [part.strip() for part in text.split('\n') if part.strip()]

        if len(parts) == 3:
            line1, line2, line3 = parts

            await update.message.reply_text("🔄 Создаю документ...")

            result_image = template_filler.create_document(line1, line2, line3)

            if result_image:
                output_path = f"result_{update.message.chat_id}.jpg"
                result_image.save(output_path, quality=95)

                with open(output_path, 'rb') as photo:
                    await update.message.reply_photo(
                        photo,
                        caption=f"✅ Документ готов!\n\n"
                                f"1. {line1}\n"
                                f"2. {line2}\n"
                                f"3. {line3}",
                        reply_markup=get_main_keyboard()
                    )

                try:
                    os.remove(output_path)
                except:
                    pass
            else:
                await update.message.reply_text(
                    "❌ Ошибка при создании документа",
                    reply_markup=get_main_keyboard()
                )

        else:
            await update.message.reply_text(
                "❌ Нужно ТРИ строки через |\n\n"
                "🔹 Пример:\n"
                "Иванов Иван Иванович 15.03.1990 | 17.11.2025 14:30 Иванов Иван Иванович | Иванов Иван Иванович 15.03.1990",
                reply_markup=get_main_keyboard()
            )

    except Exception as e:
        await update.message.reply_text(
            f"❌ Ошибка: {e}",
            reply_markup=get_main_keyboard()
        )


def main():
    application = Application.builder().token(BOT_TOKEN).build()

    # Обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", start))

    # Обработчик кнопок
    application.add_handler(MessageHandler(filters.Text(["📝 Заполнить заявление", "ℹ️ Помощь"]), handle_button))

    # Обработчик обычного текста
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("🤖 Бот запущен с жирным шрифтом и кнопками!")
    application.run_polling()


def main():
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", start))
    application.add_handler(MessageHandler(filters.Text(["📝 Заполнить заявление", "ℹ️ Помощь"]), handle_button))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    application.run_polling()


if __name__ == "__main__":
    main()