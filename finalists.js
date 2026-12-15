/* Final of Finalists 2026 — editorial cards backed by club results. */
(function () {
  'use strict';
  // One season story, two supporting details and an editorial sign-off per player.
  // The website and PNG exports read the same content model.
  var stories = {
    'Богдан А': {
      title: 'Весь год на репите', value: 'Три сезона',
      lead: 'Весна, лето и осень — каждый сезонный «Туз» закончился медалью.',
      extras: [['Ещё и кубок', 'Победа в 3-5. Лидерство в рейтинге — тоже его.'], ['Личная классика', 'Любимая рука — ТТ. У пары свой фанат.']],
      joke: 'Уже первый в рейтинге. Осталось убедить в этом колоду.'
    },
    'Семён Ануфриев': {
      title: 'Золото на повторе', value: 'Дубль',
      lead: 'Выиграл 3-8 и 3-9 — два последних многодневных финала сезона.',
      extras: [['С первого трека', 'Год открыл победой в Q-2. Сразу задал тон.'], ['На бис', 'Бронза ФФ-2025 уже есть. Теперь можно выше.']],
      joke: 'Кубки уже узнают его в лицо.'
    },
    'Шурик Шилкин': {
      title: 'Вернулся погромче', value: '19 → 2',
      lead: 'В К-2 превратил девятнадцатый стартовый стек в серебро.',
      extras: [['Ещё один разворот', 'В Six Seven поднялся из глубины до четвёртого места.'], ['Финальный аккорд', 'В 3-9 снова взял серебро. Почти на самой вершине.']],
      joke: 'Пока другие считают фишки, он меняет концовку.'
    },
    'Егор АА 11': {
      title: 'Собрал все металлы', value: 'Полный набор',
      lead: 'Золото Туза Лета, серебро 3-4 и бронза 3-9 — весь пьедестал за сезон.',
      extras: [['Сюжет с поворотом', 'Серебро 3-4 началось с пятнадцатого стека.'], ['Своя классика', 'Любимая рука — 88. Карманная пара с характером.']],
      joke: 'Коллекция собрана. Теперь — за главным кубком года.'
    },
    'Артём SUB': {
      title: 'SUB выходит в топ', value: 'Сразу в пятёрку',
      lead: 'Первое посещение в анкете — этой весной. К концу сезона уже в топ-5 рейтинга.',
      extras: [['Главный хит', 'Бронза Six Seven — первый пьедестал в базе.'], ['Летняя глава', 'В Тузе Лета тоже дошёл до финального стола.']],
      joke: 'В нике SUB. В итогах сезона — совсем другой уровень.'
    },
    'Полина Матыцына': {
      title: 'Серебро с сюжетом', value: '19 → 2',
      lead: 'В Six Seven стартовала с девятнадцатым стеком. Закончила с серебром.',
      extras: [['Лето в медалях', 'Серебро Туза Лета и бронза 3-6 — тоже в коллекции.'], ['Совсем рядом', 'В 3-8 остановилась в одном шаге от пьедестала.']],
      joke: 'Серебро уже знакомо. Можно попробовать другой металл.'
    },
    'Никита Зейн': {
      title: 'Не хватает золота', value: 'Два металла',
      lead: 'Серебро А-2 и бронза 3-5 уже есть. В коллекции осталось место для кубка.',
      extras: [['Осенний заход', 'В Тузе Осени снова приблизился к медалям: четвёртый.'], ['Любимая рука', '65 пик. У красивой комбинации есть свой поклонник.']],
      joke: 'Для полной коллекции осталось самое блестящее.'
    },
    'Немощь': {
      title: 'Ник — плохая подсказка', value: 'До серебра',
      lead: 'В 3-7 прошёл с края финального стола до второго места.',
      extras: [['Без лишнего шума', 'В базе всего пять финалов за сезон. Билет в топ-19 — есть.'], ['Новая глава', 'Восьмое место рейтинга уже говорит громче ника.']],
      joke: 'С таким ником соперники могут расслабиться. Зря.'
    },
    'Михаил Наб': {
      title: 'Начал с медали', value: 'Бронзовый старт',
      lead: 'Первый финал года, Q-2, — и сразу на пьедестал.',
      extras: [['Следующий трек', 'В К-2 снова дошёл далеко: закончил в пятёрке.'], ['Билет на декабрь', 'Завершил рейтинг в девятке лучших игроков.']],
      joke: 'Январская бронза всё ещё помнит дорогу к пьедесталу.'
    },
    'Coach krotovski': {
      title: 'Мастер-класс вживую', value: '17 → 1',
      lead: 'Победу в К-2 забрал с семнадцатым стартовым стеком. Вот это урок.',
      extras: [['К концу громче', 'От 3-8 через Туз Осени к 3-9: каждый раз в топ-6.'], ['Почти ещё медаль', 'Последний многодневный финал закончил четвёртым.']],
      joke: 'Тренер тоже выходит играть. И домашку задаёт фишками.'
    },
    'Роман Лод': {
      title: 'Ни одного пропуска', value: 'Весь сезон',
      lead: 'Сыграл во всех финальных турнирах 2026, которые есть в нашей базе.',
      extras: [['Летний хит', 'В 3-6 дошёл до конца и забрал чемпионский кубок.'], ['Уже рядом', 'Перед этим в Тузе Лета остановился у пьедестала.']],
      joke: 'Если где-то был финал, Роман уже отметил участие.'
    },
    'Jane 007': {
      title: 'Миссия выполнена', value: 'Кубок взят',
      lead: 'В 3-4 второй стартовый стек превратился в чемпионский кубок.',
      extras: [['Лицензия на финал', 'В Q-2 отыграл позиции и добрался до финального стола.'], ['Летнее продолжение', 'В 3-6 снова в шестёрке лучших.']],
      joke: '007. Следующая цель — ещё один трофей.'
    },
    'Ирина Ага': {
      title: 'С края — на вершину', value: '9 → 1',
      lead: 'В Six Seven девятый стартовый стек превратился в чемпионский кубок.',
      extras: [['Успех с продолжением', 'Следом в 3-7 снова в пятёрке лучших.'], ['Первая глава', 'Первое посещение в анкете — январь этого года.']],
      joke: 'На вопрос «Ещё один кубок?» ответ уже есть в нике.'
    },
    'Михаил Козадой': {
      title: 'Знакомый пьедестал', value: '15 → 3',
      lead: 'В 3-7 выбрался с пятнадцатого стартового стека прямо к бронзе.',
      extras: [['Золотой архив', 'В 2025 выиграл КК, АА и Марио. Кубки уже знакомы.'], ['На подходе', 'В А-2 этого сезона остановился прямо у пьедестала.']],
      joke: 'До медали было далеко. Это его не остановило.'
    },
    'Саша Коч': {
      title: 'Всё ближе к золоту', value: 'Шаг до кубка',
      lead: 'Сначала четвёртое место в 3-5. Следом — серебро 3-6.',
      extras: [['Длинный подъём', 'Тот самый заход в 3-5 начался с девятнадцатого стека.'], ['Серебро уже было', 'В Тузе Весны 2025 тоже добрался до второго места.']],
      joke: 'Четвёртое было. Второе было. Можно сразу первое?'
    },
    'Соня Серж': {
      title: 'Любимая пятёрка', value: 'Дважды в топ-5',
      lead: 'Six Seven и Туз Осени закончились одинаково: пятое место.',
      extras: [['Ещё один финал', 'В Тузе Лета тоже добралась до финального стола.'], ['Полный первый год', 'В анкете — декабрь 2025. Теперь свой финал сезона.']],
      joke: 'Пятёрки собраны. Теперь можно собирать тузы.'
    },
    'Макар Аве': {
      title: 'Дистанция решает', value: 'Почти без пауз',
      lead: 'Из всех финальных турниров сезона в базе пропустил только один.',
      extras: [['Самый громкий трек', 'В 3-8 дошёл до пятёрки — лучший результат года.'], ['Летний разгон', 'В Тузе Лета тоже был рядом: шестое место.']],
      joke: 'Колода видит его чаще, чем некоторых родственников.'
    },
    'муся': {
      title: 'Заход с характером', value: 'Выше старта',
      lead: 'В Six Seven поднялся с двенадцатого стека до финального стола.',
      extras: [['Одна история', 'Андрей М и муся — один игрок. Результаты собраны вместе.'], ['Свой билет', 'Дебют в анкете — этой весной. К декабрю уже в топ-19.']],
      joke: 'Финальный стол уже знаком. Пора знакомиться с кубком.'
    },
    'grooveman': {
      title: 'Серебру нужен сиквел', value: 'Снова за кубком',
      lead: 'В прошлом Финале финалистов взял серебро. На этот год есть идея получше.',
      extras: [['Весенний хит', 'Туз Весны 2026 уже закончился чемпионским кубком.'], ['Личная классика', 'Любимая рука — AT буби. У каждого свой грув.']],
      joke: 'Последний билет по рейтингу. Амбиции — на первый приз.'
    },
    'Никита Yellow': {
      title: 'Чемпионский бис', value: 'Корона на месте',
      lead: 'Победитель Финала финалистов 2025 возвращается защищать титул.',
      extras: [['Особый вход', 'Чемпионская квота: его место не зависит от топ-19.'], ['До короны', 'В 2025 дважды брал серебро: в 2-3 и Пивном турнире.']],
      joke: 'Ему не понадобился номер рейтинга. Хватило короны.'
    }
  };
  var colors = [
    ['#c5ff00', '#162909'], ['#ff6a21', '#3b0f06'], ['#a78bfa', '#201042'],
    ['#ff8cc6', '#400d31'], ['#34e5cf', '#063e39']
  ];
  var esc = function (s) { return String(s).replace(/[&<>\"]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[c]; }); };
  function roster(data) {
    var rows = data.rating_seasons['2026'].rows.slice(0, 19).map(function (row, i) { return { name: row.name, rating: row.rating, rank: i + 1 }; });
    rows.push({ name: 'Никита Yellow', rating: null, rank: null });
    return rows;
  }
  function storyFor(name) {
    return stories[name] || { title: 'Твой финал года', value: 'Среди лучших', lead: 'Сезон привёл к главному столу декабря.', extras: [['Билет в финал', 'Место среди лучших игроков рейтинга 2026.'], ['Следующая глава', 'Финал финалистов — впереди.']], joke: 'Рейтинг уже сказал своё слово. Теперь очередь карт.' };
  }
  function render(data) {
    var rows = roster(data);
    var h = '<section class="ff-hero"><span class="ff-eyebrow">неПокер · Циферблат · 19 декабря 2026</span><h1>Год сыгран.<br>Финал впереди.</h1><p>19 лучших по рейтингу. Один действующий чемпион. Один новый трофей.</p><p>Никита Yellow возвращается защищать титул. Семён идёт после двух побед подряд. Богдан привёз первое место рейтинга. Остальным тоже есть что предъявить за столом.</p><a class="ff-jump" href="#ff2026/cards">Знакомимся с участниками ↓</a></section>';
    h += '<p class="note">У каждого свой сюжет сезона. Истории — по результатам турниров, включая однодневные, и анкетам игроков. Архивные достижения подписаны годом. PNG — 1080 × 1920.</p>' +
      '<button class="btn" type="button" id="ff-download-all">Скачать все 20 карточек · ZIP</button>' +
      '<p class="note" role="status" id="ff-status"></p>' +
      '<section class="ff-poster"><h2>Все участники на одной афише</h2>' +
      '<canvas id="ff-poster" width="1600" height="2000" role="img" aria-label="' +
      esc('Финал финалистов, 19 декабря 2026. Участники: ' + rows.map(function (row) { return data.display[row.name] || row.name; }).join(', ')) +
      '"></canvas><button type="button" class="btn" id="ff-poster-download">Скачать афишу · PNG</button>' +
      '<p class="note">1600 × 2000 · все 20 участников</p></section><div class="ff-grid" id="ff-cards">';
    rows.forEach(function (row, i) {
      var story = storyFor(row.name), color = colors[i % colors.length];
      h += '<article class="ff-item"><div class="ff-card" style="--ff-bg:' + color[0] + ';--ff-ink:' + color[1] + '">' +
        '<div class="ff-top"><span>ТВОЙ ПОКЕРНЫЙ ГОД</span><span class="ff-ticket">' + (row.rank ? '#' + row.rank + ' рейтинга' : '★ Чемпион 2025') + '</span></div>' +
        '<h2>' + esc(data.display[row.name] || row.name) + '</h2><p class="ff-title">' + esc(story.title) + '</p>' +
        '<div class="ff-spotlight"><span class="ff-label">МОМЕНТ ГОДА</span><strong>' + esc(story.value) + '</strong><p>' + esc(story.lead) + '</p></div>' +
        '<div class="ff-bonus">' + story.extras.map(function (extra) { return '<div><span class="ff-label">' + esc(extra[0]) + '</span><p>' + esc(extra[1]) + '</p></div>'; }).join('') + '</div>' +
        '<p class="ff-joke">' + esc(story.joke) + '</p><div class="ff-bottom">неПокер ♠ <span>19.12.2026</span></div></div>' +
        '<div class="ff-actions"><a href="#players/id:' + data.player_directory.ids[row.name] + '">Профиль игрока</a><button type="button" class="chip" data-ff-png="' + i + '">Скачать PNG</button></div></article>';
    });
    return h + '</div>';
  }
  function cardBlob(data, index) {
    var row = roster(data)[index], story = storyFor(row.name);
    var cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1920;
    var c = cv.getContext('2d'), palette = colors[index % colors.length], dark = palette[1];
    c.fillStyle = palette[0]; c.fillRect(0, 0, 1080, 1920);
    c.globalAlpha = .09; c.strokeStyle = dark; c.lineWidth = 28;
    for (var i = 0; i < 4; i++) { c.beginPath(); c.arc(1070, 410, 410 - i * 70, 0, Math.PI * 2); c.stroke(); }
    c.globalAlpha = 1; c.fillStyle = dark;
    function text(value, size, weight, x, y, width, line) {
      c.font = weight + ' ' + size + 'px system-ui, sans-serif';
      var words = String(value).split(' '), current = '';
      words.forEach(function (word) {
        var next = current ? current + ' ' + word : word;
        if (c.measureText(next).width > width && current) { c.fillText(current, x, y); y += line; current = word; }
        else current = next;
      });
      c.fillText(current, x, y); return y + line;
    }
    function fitted(value, size, weight, x, y, width) {
      c.font = weight + ' ' + size + 'px system-ui, sans-serif';
      while (c.measureText(value).width > width && size > 22) { size--; c.font = weight + ' ' + size + 'px system-ui, sans-serif'; }
      c.fillText(value, x, y);
    }
    text('ТВОЙ ПОКЕРНЫЙ ГОД', 25, 850, 64, 82, 560, 32);
    fitted(row.rank ? '#' + row.rank + ' РЕЙТИНГА' : '★ ЧЕМПИОН 2025', 25, 800, 720, 82, 300);
    text(data.display[row.name] || row.name, 72, 900, 60, 236, 950, 82);
    text(story.title, 100, 950, 60, 460, 950, 108);
    c.globalAlpha = .10; c.fillStyle = dark; c.fillRect(64, 710, 952, 480); c.globalAlpha = 1;
    text('МОМЕНТ ГОДА', 25, 800, 100, 770, 880, 32);
    fitted(story.value, 76, 900, 96, 872, 880);
    text(story.lead, 40, 650, 100, 958, 875, 54);
    story.extras.forEach(function (extra, i) {
      var y = 1280 + i * 184;
      text(extra[0].toLocaleUpperCase('ru'), 25, 800, 64, y, 950, 32);
      text(extra[1], 38, 600, 64, y + 58, 950, 49);
    });
    text(story.joke, 38, 700, 64, 1690, 950, 50);
    text('неПокер ♠', 30, 850, 64, 1855, 600, 38);
    text('19.12.2026', 28, 700, 820, 1855, 240, 38);
    return new Promise(function (resolve, reject) {
      cv.toBlob(function (blob) {
        if (blob) resolve(blob);
        else reject(new Error('Не удалось создать PNG.'));
      }, 'image/png');
    });
  }
  function saveBlob(blob, filename) {
    var url = URL.createObjectURL(blob), a = document.createElement('a');
    a.href = url; a.download = filename;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
  }
  function posterCanvas(data, canvas) {
    var cv = canvas || document.createElement('canvas');
    cv.width = 1600; cv.height = 2000;
    var c = cv.getContext('2d'), rows = roster(data), lime = '#c5ff00', purple = '#251047';
    c.fillStyle = purple; c.fillRect(0, 0, 1600, 2000);
    c.fillStyle = lime; c.fillRect(0, 0, 1600, 610);
    c.fillStyle = '#251047'; c.globalAlpha = .10;
    for (var i = 0; i < 4; i++) {
      c.beginPath(); c.arc(1580, 30, 470 - i * 75, 0, Math.PI * 2); c.fill();
    }
    c.globalAlpha = 1;
    function text(value, x, y, size, weight, color, width) {
      c.fillStyle = color;
      c.font = weight + ' ' + size + 'px system-ui, sans-serif';
      while (width && c.measureText(value).width > width && size > 22) {
        size--; c.font = weight + ' ' + size + 'px system-ui, sans-serif';
      }
      c.fillText(value, x, y);
    }
    text('неПокер / ЦИФЕРБЛАТ', 80, 90, 32, 800, purple);
    text('ФИНАЛ', 70, 260, 160, 950, purple, 1440);
    text('ФИНАЛИСТОВ', 74, 405, 146, 950, purple, 1440);
    text('19 ДЕКАБРЯ 2026', 80, 520, 52, 850, purple);
    text('19 лучших рейтинга + действующий чемпион', 80, 680, 38, 750, lime, 1440);
    rows.forEach(function (row, i) {
      var column = i < 10 ? 0 : 1, index = i % 10, x = 80 + column * 760, y = 790 + index * 100;
      var label = data.display[row.name] || row.name, badge = row.rank ? String(row.rank).padStart(2, '0') : '★';
      c.fillStyle = row.rank ? '#a78bfa' : lime;
      c.fillRect(x, y - 45, 70, 58);
      text(badge, x + 12, y - 2, 33, 850, purple);
      text(label, x + 92, y, 39, 800, row.rank ? '#f5ecff' : lime, 590);
      c.strokeStyle = '#604879'; c.lineWidth = 1;
      c.beginPath(); c.moveTo(x, y + 32); c.lineTo(x + 680, y + 32); c.stroke();
    });
    text('★ Никита Yellow — победитель Финала финалистов 2025', 80, 1860, 30, 650, '#ff8cc6', 1440);
    text('Год сыгран. Финал впереди.', 80, 1940, 44, 850, lime, 1440);
    return cv;
  }
  function setup(data) {
    var canvas = document.getElementById('ff-poster');
    if (canvas) posterCanvas(data, canvas);
  }
  function status(message) {
    var element = document.getElementById('ff-status');
    if (element) element.textContent = message;
  }
  function zipFiles(files) {
    // PNG is already compressed. ZIP method 0 stores the exact image bytes.
    var table = new Uint32Array(256);
    for (var i = 0; i < 256; i++) {
      var value = i;
      for (var bit = 0; bit < 8; bit++) value = (value >>> 1) ^ ((value & 1) ? 0xedb88320 : 0);
      table[i] = value;
    }
    var parts = [], directory = [], offset = 0, directorySize = 0;
    files.forEach(function (file) {
      var name = new TextEncoder().encode(file.name), bytes = file.bytes, crc = 0xffffffff;
      for (var i = 0; i < bytes.length; i++) crc = (crc >>> 8) ^ table[(crc ^ bytes[i]) & 255];
      crc = (crc ^ 0xffffffff) >>> 0;
      var local = new Uint8Array(30 + name.length), header = new DataView(local.buffer);
      header.setUint32(0, 0x04034b50, true);
      header.setUint16(4, 20, true);
      header.setUint16(12, ((2026 - 1980) << 9) | (12 << 5) | 19, true);
      header.setUint32(14, crc, true);
      header.setUint32(18, bytes.length, true);
      header.setUint32(22, bytes.length, true);
      header.setUint16(26, name.length, true);
      local.set(name, 30);
      var central = new Uint8Array(46 + name.length), entry = new DataView(central.buffer);
      entry.setUint32(0, 0x02014b50, true);
      entry.setUint16(4, 20, true);
      entry.setUint16(6, 20, true);
      entry.setUint16(14, header.getUint16(12, true), true);
      entry.setUint32(16, crc, true);
      entry.setUint32(20, bytes.length, true);
      entry.setUint32(24, bytes.length, true);
      entry.setUint16(28, name.length, true);
      entry.setUint32(42, offset, true);
      central.set(name, 46);
      parts.push(local, bytes);
      directory.push(central);
      offset += local.length + bytes.length;
      directorySize += central.length;
    });
    var end = new Uint8Array(22), record = new DataView(end.buffer);
    record.setUint32(0, 0x06054b50, true);
    record.setUint16(8, files.length, true);
    record.setUint16(10, files.length, true);
    record.setUint32(12, directorySize, true);
    record.setUint32(16, offset, true);
    return new Blob([...parts, ...directory, end], { type: 'application/zip' });
  }
  var archiveBusy = false;
  async function downloadAll(data) {
    if (archiveBusy) return;
    archiveBusy = true;
    var button = document.getElementById('ff-download-all');
    if (button) button.disabled = true;
    try {
      var files = [], rows = roster(data);
      for (var i = 0; i < rows.length; i++) {
        status('Готовим карточки — ' + (i + 1) + ' из ' + rows.length);
        var blob = await cardBlob(data, i);
        files.push({ name: 'ff2026-' + (i + 1) + '.png', bytes: new Uint8Array(await blob.arrayBuffer()) });
      }
      saveBlob(zipFiles(files), 'nepoker-finalists-2026.zip');
      status('Архив с 20 PNG-карточками готов.');
    } catch (error) {
      status('Не удалось собрать архив. Попробуйте ещё раз.');
    } finally {
      archiveBusy = false;
      var current = document.getElementById('ff-download-all');
      if (current) current.disabled = false;
    }
  }
  document.addEventListener('click', function (event) {
    if (event.target.closest('#ff-poster-download')) {
      posterCanvas(window.NEPOKER).toBlob(function (blob) {
        if (!blob) { status('Не удалось создать афишу. Попробуйте ещё раз.'); return; }
        saveBlob(blob, 'nepoker-finalists-2026-poster.png');
        status('Афиша с 20 участниками готова.');
      }, 'image/png');
      return;
    }
    if (event.target.closest('#ff-download-all')) {
      downloadAll(window.NEPOKER);
      return;
    }
    var button = event.target.closest('[data-ff-png]');
    if (button) {
      var index = Number(button.dataset.ffPng);
      cardBlob(window.NEPOKER, index).then(function (blob) {
        saveBlob(blob, 'ff2026-' + (index + 1) + '.png');
        status('PNG карточки готов.');
      }).catch(function () { status('Не удалось создать PNG. Попробуйте ещё раз.'); });
    }
  });
  window.Finalists2026 = { render: render, setup: setup };
})();
