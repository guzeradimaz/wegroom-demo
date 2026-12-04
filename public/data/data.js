/* Сгенерировано из bot/config.json: python -m wegroom_bot.sync_public. Не править руками. */
window.WG = {
 "_comment": "Единый источник данных: калькулятор на сайте, бот, эмуляторы. Цены, размеры, коэффициенты и интервалы - ПРИМЕРНЫЕ (демо), заменить на реальный прайс салона. После правки: python -m wegroom_bot.sync_public",
 "business": {
  "name": "Wegroom",
  "niche": "груминг-салон",
  "city": "Минск",
  "address": "ул. Михаила Савицкого 12",
  "phone": "+375 29 306-55-12",
  "phone_tel": "+375293065512",
  "phone_note": "администратор, WhatsApp / Viber / Telegram",
  "instagram": "https://instagram.com/wegroom_minsk",
  "instagram_handle": "wegroom_minsk",
  "whatsapp": "https://wa.me/375293065512",
  "viber": "viber://chat?number=%2B375293065512",
  "telegram": "https://t.me/+375293065512",
  "rating": {
   "value": "5.0",
   "reviews": 166,
   "ratings": 239,
   "source": "Яндекс.Карты",
   "fresh": "октябрь-ноябрь 2026"
  },
  "maps": {
   "yandex": "https://yandex.by/maps/?text=Wegroom%20%D0%9C%D0%B8%D1%85%D0%B0%D0%B8%D0%BB%D0%B0%20%D0%A1%D0%B0%D0%B2%D0%B8%D1%86%D0%BA%D0%BE%D0%B3%D0%BE%2012%20%D0%9C%D0%B8%D0%BD%D1%81%D0%BA"
  }
 },
 "booking": {
  "url": "https://n1169472.yclients.ru/"
 },
 "links": {
  "calculator": "https://guzerchuk.site/demo/wegroom/site/#calc",
  "_note": "В продакшене calculator - адрес сайта салона, например https://wegroom.by/#calc"
 },
 "currency": "BYN",
 "price_note": "Цены примерные (демо). Точную цену грумер называет после осмотра: зависит от состояния шерсти и поведения питомца.",
 "price_factors": [
  "Размер и вес питомца",
  "Тип и длина шерсти, подшёрсток",
  "Колтуны и состояние шерсти",
  "Поведение: если питомец нервничает, работа идёт дольше"
 ],
 "sizes": [
  {
   "id": "xs",
   "name": "Мини",
   "hint": "до 5 кг"
  },
  {
   "id": "s",
   "name": "Малая",
   "hint": "5-10 кг"
  },
  {
   "id": "m",
   "name": "Средняя",
   "hint": "10-25 кг"
  },
  {
   "id": "l",
   "name": "Крупная",
   "hint": "25-40 кг"
  },
  {
   "id": "xl",
   "name": "Гигант",
   "hint": "от 40 кг"
  }
 ],
 "coats": [
  {
   "id": "smooth",
   "name": "Короткая",
   "hint": "мопс, чихуахуа, лабрадор",
   "k": 0.85
  },
  {
   "id": "double",
   "name": "С подшёрстком",
   "hint": "шпиц, корги, хаски",
   "k": 1.15
  },
  {
   "id": "long",
   "name": "Длинная",
   "hint": "йорк, ши-тцу, мальтезе",
   "k": 1.0
  },
  {
   "id": "curly",
   "name": "Кудрявая",
   "hint": "пудель, бишон, мальтипу",
   "k": 1.15
  },
  {
   "id": "wire",
   "name": "Жёсткая",
   "hint": "шнауцер, вест-хайленд",
   "k": 1.2
  }
 ],
 "services": [
  {
   "id": "complex",
   "name": "Комплекс",
   "short": "комплекс",
   "desc": "мытьё, сушка, стрижка, когти, уши, гигиена",
   "coat": true,
   "price": {
    "xs": [
     55,
     70
    ],
    "s": [
     65,
     85
    ],
    "m": [
     85,
     110
    ],
    "l": [
     110,
     150
    ],
    "xl": [
     150,
     200
    ]
   }
  },
  {
   "id": "haircut",
   "name": "Стрижка",
   "short": "стрижка",
   "desc": "стрижка по породе или под машинку",
   "coat": true,
   "not_for": [
    "smooth"
   ],
   "price": {
    "xs": [
     45,
     60
    ],
    "s": [
     55,
     70
    ],
    "m": [
     70,
     90
    ],
    "l": [
     90,
     120
    ],
    "xl": [
     120,
     160
    ]
   }
  },
  {
   "id": "hygiene",
   "name": "Гигиена",
   "short": "гигиена",
   "desc": "когти, уши, глаза, лапы и интимная зона",
   "coat": false,
   "price": {
    "xs": [
     30,
     35
    ],
    "s": [
     35,
     45
    ],
    "m": [
     45,
     55
    ],
    "l": [
     55,
     70
    ],
    "xl": [
     70,
     90
    ]
   }
  },
  {
   "id": "deshed",
   "name": "Экспресс-линька",
   "short": "экспресс-линька",
   "desc": "мытьё, вычёсывание подшёрстка, сушка",
   "coat": true,
   "price": {
    "xs": [
     40,
     50
    ],
    "s": [
     50,
     65
    ],
    "m": [
     65,
     85
    ],
    "l": [
     85,
     115
    ],
    "xl": [
     115,
     150
    ]
   }
  },
  {
   "id": "nails",
   "name": "Когти",
   "short": "когти",
   "desc": "стрижка и подпил когтей",
   "coat": false,
   "price": {
    "xs": [
     15,
     15
    ],
    "s": [
     15,
     20
    ],
    "m": [
     20,
     20
    ],
    "l": [
     20,
     25
    ],
    "xl": [
     25,
     30
    ]
   }
  }
 ],
 "extras": [
  {
   "id": "mats",
   "name": "Колтуны",
   "desc": "разбор или выстригание, зависит от объёма",
   "price": {
    "xs": [
     10,
     20
    ],
    "s": [
     15,
     25
    ],
    "m": [
     20,
     35
    ],
    "l": [
     30,
     50
    ],
    "xl": [
     40,
     70
    ]
   }
  },
  {
   "id": "parasites",
   "name": "Обработка от паразитов",
   "desc": "блохи, клещи",
   "price": {
    "xs": [
     10,
     15
    ],
    "s": [
     10,
     15
    ],
    "m": [
     15,
     20
    ],
    "l": [
     15,
     25
    ],
    "xl": [
     20,
     30
    ]
   }
  }
 ],
 "breeds": [
  {
   "id": "spitz",
   "name": "Шпиц",
   "size": "xs",
   "coat": "double",
   "weeks": 6,
   "keys": [
    "шпиц",
    "померан",
    "spitz",
    "pomeranian"
   ]
  },
  {
   "id": "yorkie",
   "name": "Йоркширский терьер",
   "size": "xs",
   "coat": "long",
   "weeks": 6,
   "keys": [
    "йорк",
    "york"
   ]
  },
  {
   "id": "maltese",
   "name": "Мальтезе",
   "size": "xs",
   "coat": "long",
   "weeks": 5,
   "keys": [
    "мальтез",
    "мальтийск",
    "maltese"
   ]
  },
  {
   "id": "maltipoo",
   "name": "Мальтипу",
   "size": "s",
   "coat": "curly",
   "weeks": 5,
   "keys": [
    "мальтипу",
    "maltipoo"
   ]
  },
  {
   "id": "toypoodle",
   "name": "Той-пудель",
   "size": "xs",
   "coat": "curly",
   "weeks": 5,
   "keys": [
    "той пудел",
    "той-пудел",
    "тойпудел",
    "toy poodle"
   ]
  },
  {
   "id": "minipoodle",
   "name": "Пудель малый / миниатюрный",
   "size": "s",
   "coat": "curly",
   "weeks": 5,
   "keys": [
    "малый пудел",
    "миниатюрн",
    "карликов"
   ]
  },
  {
   "id": "poodle",
   "name": "Пудель большой",
   "size": "l",
   "coat": "curly",
   "weeks": 6,
   "keys": [
    "пудел",
    "poodle",
    "королевск"
   ]
  },
  {
   "id": "bichon",
   "name": "Бишон фризе",
   "size": "s",
   "coat": "curly",
   "weeks": 5,
   "keys": [
    "бишон",
    "bichon"
   ]
  },
  {
   "id": "shihtzu",
   "name": "Ши-тцу",
   "size": "s",
   "coat": "long",
   "weeks": 6,
   "keys": [
    "ши тцу",
    "ши-тцу",
    "шитцу",
    "shih"
   ]
  },
  {
   "id": "lhasa",
   "name": "Лхаса апсо",
   "size": "s",
   "coat": "long",
   "weeks": 6,
   "keys": [
    "лхаса",
    "lhasa"
   ]
  },
  {
   "id": "pekingese",
   "name": "Пекинес",
   "size": "s",
   "coat": "long",
   "weeks": 6,
   "keys": [
    "пекин",
    "pekingese"
   ]
  },
  {
   "id": "papillon",
   "name": "Папийон",
   "size": "xs",
   "coat": "long",
   "weeks": 8,
   "keys": [
    "папийон",
    "папильон",
    "papillon"
   ]
  },
  {
   "id": "cavalier",
   "name": "Кавалер-кинг-чарльз-спаниель",
   "size": "s",
   "coat": "long",
   "weeks": 8,
   "keys": [
    "кавалер",
    "кинг чарльз",
    "cavalier"
   ]
  },
  {
   "id": "cocker",
   "name": "Кокер-спаниель",
   "size": "m",
   "coat": "long",
   "weeks": 6,
   "keys": [
    "кокер",
    "спаниел",
    "cocker"
   ]
  },
  {
   "id": "minischnauzer",
   "name": "Цвергшнауцер",
   "size": "s",
   "coat": "wire",
   "weeks": 8,
   "keys": [
    "цвергшнауцер",
    "цверг",
    "миниатюрный шнауцер"
   ]
  },
  {
   "id": "schnauzer",
   "name": "Миттельшнауцер",
   "size": "m",
   "coat": "wire",
   "weeks": 8,
   "keys": [
    "миттельшнауцер",
    "миттель",
    "шнауцер",
    "schnauzer"
   ]
  },
  {
   "id": "giantschnauzer",
   "name": "Ризеншнауцер",
   "size": "l",
   "coat": "wire",
   "weeks": 8,
   "keys": [
    "ризеншнауцер",
    "ризен"
   ]
  },
  {
   "id": "westie",
   "name": "Вест-хайленд-уайт-терьер",
   "size": "s",
   "coat": "wire",
   "weeks": 8,
   "keys": [
    "вест",
    "westie",
    "хайленд"
   ]
  },
  {
   "id": "scottie",
   "name": "Скотч-терьер",
   "size": "s",
   "coat": "wire",
   "weeks": 8,
   "keys": [
    "скотч",
    "скоттиш",
    "scottie"
   ]
  },
  {
   "id": "jackrussell",
   "name": "Джек-рассел-терьер",
   "size": "s",
   "coat": "smooth",
   "weeks": 10,
   "keys": [
    "джек",
    "рассел",
    "jack russell"
   ]
  },
  {
   "id": "chihuahua",
   "name": "Чихуахуа",
   "size": "xs",
   "coat": "smooth",
   "weeks": 10,
   "keys": [
    "чихуа",
    "chihuahua"
   ]
  },
  {
   "id": "toyterrier",
   "name": "Той-терьер",
   "size": "xs",
   "coat": "smooth",
   "weeks": 10,
   "keys": [
    "той терьер",
    "той-терьер",
    "тойтерьер"
   ]
  },
  {
   "id": "frenchie",
   "name": "Французский бульдог",
   "size": "s",
   "coat": "smooth",
   "weeks": 8,
   "keys": [
    "француз",
    "бульдог",
    "frenchie"
   ]
  },
  {
   "id": "pug",
   "name": "Мопс",
   "size": "s",
   "coat": "smooth",
   "weeks": 8,
   "keys": [
    "мопс",
    "pug"
   ]
  },
  {
   "id": "dachshund",
   "name": "Такса",
   "size": "s",
   "coat": "smooth",
   "weeks": 10,
   "keys": [
    "такс",
    "dachshund"
   ]
  },
  {
   "id": "beagle",
   "name": "Бигль",
   "size": "m",
   "coat": "smooth",
   "weeks": 10,
   "keys": [
    "бигл",
    "beagle"
   ]
  },
  {
   "id": "corgi",
   "name": "Вельш-корги",
   "size": "m",
   "coat": "double",
   "weeks": 8,
   "keys": [
    "корги",
    "corgi"
   ]
  },
  {
   "id": "sheltie",
   "name": "Шелти",
   "size": "m",
   "coat": "double",
   "weeks": 8,
   "keys": [
    "шелти",
    "sheltie"
   ]
  },
  {
   "id": "aussie",
   "name": "Австралийская овчарка",
   "size": "m",
   "coat": "double",
   "weeks": 8,
   "keys": [
    "аусси",
    "австралийск",
    "aussie"
   ]
  },
  {
   "id": "samoyed",
   "name": "Самоед",
   "size": "l",
   "coat": "double",
   "weeks": 8,
   "keys": [
    "самоед",
    "samoyed"
   ]
  },
  {
   "id": "husky",
   "name": "Сибирский хаски",
   "size": "l",
   "coat": "double",
   "weeks": 8,
   "keys": [
    "хаски",
    "husky"
   ]
  },
  {
   "id": "akita",
   "name": "Акита-ину",
   "size": "l",
   "coat": "double",
   "weeks": 10,
   "keys": [
    "акита",
    "akita"
   ]
  },
  {
   "id": "shepherd",
   "name": "Немецкая овчарка",
   "size": "l",
   "coat": "double",
   "weeks": 8,
   "keys": [
    "немецк",
    "овчарк"
   ]
  },
  {
   "id": "golden",
   "name": "Золотистый ретривер",
   "size": "l",
   "coat": "double",
   "weeks": 8,
   "keys": [
    "золотист",
    "голден",
    "ретривер",
    "golden"
   ]
  },
  {
   "id": "labrador",
   "name": "Лабрадор",
   "size": "l",
   "coat": "smooth",
   "weeks": 10,
   "keys": [
    "лабрадор",
    "labrador"
   ]
  },
  {
   "id": "bernese",
   "name": "Бернский зенненхунд",
   "size": "xl",
   "coat": "double",
   "weeks": 8,
   "keys": [
    "берн",
    "зенненхунд"
   ]
  },
  {
   "id": "newfoundland",
   "name": "Ньюфаундленд",
   "size": "xl",
   "coat": "double",
   "weeks": 8,
   "keys": [
    "ньюф",
    "newfoundland"
   ]
  },
  {
   "id": "other",
   "name": "Другая порода / метис",
   "size": null,
   "coat": null,
   "weeks": 8,
   "keys": [
    "метис",
    "дворн",
    "другая"
   ]
  }
 ],
 "popular": [
  "spitz",
  "yorkie",
  "maltipoo",
  "toypoodle",
  "shihtzu",
  "minischnauzer",
  "corgi",
  "other"
 ],
 "pet": {
  "ages": [
   {
    "id": "puppy",
    "name": "до 1 года"
   },
   {
    "id": "young",
    "name": "1-3 года"
   },
   {
    "id": "adult",
    "name": "4-7 лет"
   },
   {
    "id": "senior",
    "name": "8+ лет"
   }
  ],
  "flags": [
   {
    "id": "dryer",
    "name": "Боится фена",
    "icon": "💨",
    "warn": true
   },
   {
    "id": "clipper",
    "name": "Боится машинки",
    "icon": "✂️",
    "warn": true
   },
   {
    "id": "bites",
    "name": "Может укусить",
    "icon": "⚠️",
    "warn": true
   },
   {
    "id": "allergy",
    "name": "Аллергия",
    "icon": "🩹",
    "warn": true,
    "ask": true
   },
   {
    "id": "health",
    "name": "Болезни, операции",
    "icon": "🩺",
    "warn": true,
    "ask": true
   },
   {
    "id": "first",
    "name": "Первый груминг",
    "icon": "🐣",
    "warn": false
   }
  ]
 },
 "reminder": {
  "snooze_days": 7,
  "default_weeks": 8,
  "_note": "Интервал берётся из breeds[].weeks; для «другой породы» - default_weeks"
 },
 "timezone": "Europe/Minsk"
};
