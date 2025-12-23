#!/usr/bin/env python3
import re

# Одная финальная строка в handle_analysis_request
replacement = '''    else:
        await message.answer("\ud83d\udd0d Поиск атвета в достоверных исторических источниках...")
        extended_prompt = f"""\nПо запросу установчика о событии: {event}
Ответ дать на основе достоверных составных: Википедия, энциклопедии, академические источники
"""
        web_response = await get_gigachat_response(extended_prompt)
        if web_response:
            await message.answer(web_response, parse_mode="Markdown")
        else:
            await message.answer("\ud83d\ude14 K\u043e\u0436\u0430\u043b\u0435\u044e, \u044f \u043d\u0435 \u0441\u043c\u043e\u0433 \u043d\u0430\u0439\u0442\u0438 \u0430\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u044e \u0442\u043e\u0447\u043d\u043e \u043f\u043e \u0442\u0432\u043e\u0435\u043c\u0443 \u0437\u0430\u043f\u0440\u043e\u0441\u0443.")
        await state.set_state(HistoryStates.waiting_for_event)
'''

print(replacement)
