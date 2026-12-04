/* Brand data for the Direct emulator (insta/index.html). Prices, breeds and sizes come from ../data/data.js
   (generated from bot/config.json), so Direct answers with the same numbers as the site calculator and the bot. */
window.BRAND = {
  name: 'Wegroom',
  handle: 'wegroom_minsk',
  initials: 'W',
  category: 'Груминг-салон',
  rating: '5.0 на Яндекс.Картах · 166 отзывов',
  address: 'Минск, ул. Михаила Савицкого 12',
  phoneTel: '+375293065512',
  links: { back: '../', calc: '../site/', bot: '../bot/' },
  priceServices: ['complex', 'haircut', 'deshed', 'hygiene'],
  text: { hello: 'Здравствуйте! ' },
  demo: {
    start: '21:36',
    client: { name: 'Хозяйка шпица (демо)', handle: 'spitz.owner.demo', initials: 'Х' }
  },
  quick: ['Сколько стоит стрижка моего шпица?', 'А йорка?', 'Где вы находитесь?', 'Есть окно в субботу?'],
  hard: 'Можно прийти с двумя собаками сразу?',
  replies: ['Уточню у грумеров и напишу вам сегодня 🙌', 'Сверю расписание и отвечу здесь через 10 минут.'],
  stats: { answered: 14, handed: 1 }
};
