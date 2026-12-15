/* Final of Finalists 2026 — editorial cards backed by club results. */
(function () {
  'use strict';
  var stories = {
    'Богдан А': ['Первый по сезону', 'Пять призовых мест в 13 финалах 2026 года.', 'Уже первый в рейтинге. Осталось убедить в этом колоду.'],
    'Семён Ануфриев': ['Ещё один кубок?', 'Победитель Q-2, 3-8 и 3-9. Два последних многодневных финала — два золота.', 'Кубки уже узнают его в лицо.'],
    'Шурик Шилкин': ['Хозяин камбеков', 'В К-2 поднялся с 19-го стека до серебра. В 3-9 — снова второе место.', 'В этот раз таблица вполне может закончиться его именем.'],
    'Егор АА 11': ['Туз на лето', 'Выиграл Туз Лета, взял серебро 3-4 и бронзу 3-9.', 'Лето закончилось. Туз остался.'],
    'Артём SUB': ['Пятёрка рейтинга', 'Восемь финалов в 2026-м. Лучший результат — бронза Six Seven.', 'В нике SUB, в рейтинге — TOP-5.'],
    'Полина Матыцына': ['Медали по порядку', 'Серебро Туза Лета, бронза 3-6 и серебро Six Seven.', 'Две серебряные медали уже намекают на смену металла.'],
    'Никита Зейн': ['Серебро, бронза…', 'Второе место в А-2 и третье в 3-5.', 'Для полной коллекции осталось самое блестящее.'],
    'Немощь': ['Ник против цифр', 'Серебро 3-7 и восьмая строчка рейтинга 2026.', 'С таким ником соперники могут расслабиться. Зря.'],
    'Михаил Наб': ['Бронза на старте', 'Начал год с третьего места в Q-2. Сейчас — девятый в рейтинге.', 'Январская бронза всё ещё помнит дорогу к пьедесталу.'],
    'Coach krotovski': ['Тренерский ход', 'Победитель К-2. В последнем финале 3-9 остановился на четвёртом месте.', 'Тренер тоже выходит играть. И домашку задаёт фишками.'],
    'Роман Лод': ['Летний чемпион', 'Выиграл 3-6 и сыграл во всех 13 финальных турнирах 2026 из нашей базы.', 'Если где-то был финал, Роман уже отметил участие.'],
    'Jane 007': ['Лицензия на кубок', 'Победитель 3-4. Девять финальных выступлений в 2026 году.', '007. Цель — ещё один трофей.'],
    'Ирина Ага': ['Золото Six Seven', 'Победила в Six Seven, начав финал с девятым стеком.', 'На вопрос «Ещё один кубок?» ответ уже есть в нике.'],
    'Михаил Козадой': ['Пьедестал из глубины', 'В 3-7 превратил 15-й стартовый стек в третье место.', 'До пьедестала было двенадцать позиций. Дошёл.'],
    'Саша Коч': ['Один шаг до золота', 'Серебро 3-6 и четвёртое место в 3-5.', 'Четвёртое было. Второе было. Можно сразу первое?'],
    'Соня Серж': ['Пятёрка дважды', 'Пятое место в Six Seven и ещё одно пятое — в Тузе Осени.', 'Пятёрки собраны. Теперь можно собирать тузы.'],
    'Макар Аве': ['Дистанция решает', 'Двенадцать финалов в 2026 году. Лучший результат — пятое место в 3-8.', 'Колода видит его чаще, чем некоторых родственников.'],
    'муся': ['Один профиль. Топ-19', 'Четыре финала в 2026-м. Лучший результат — седьмое место в Six Seven.', 'Андрей М и муся теперь за одним столом. На одном стуле.'],
    'grooveman': ['Последний билет', 'Выиграл Туз Весны. В Финале финалистов 2025 взял серебро.', 'Девятнадцатый билет. Чемпионские амбиции без очереди.'],
    'Никита Yellow': ['Корона на месте', 'Победитель Финала финалистов 2025. Возвращается защищать титул.', 'Ему не понадобился номер рейтинга. Хватило короны.']
  };
  var colors = [
    ['#c5ff00', '#162909'], ['#ff6a21', '#3b0f06'], ['#a78bfa', '#201042'],
    ['#ff8cc6', '#400d31'], ['#34e5cf', '#063e39']
  ];
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
  function roster(data) {
    var season = data.rating_seasons['2026'];
    var rows = season.rows.slice(0, 19).map(function (row, i) { return { name: row.name, rating: row.rating, rank: i + 1 }; });
    rows.push({ name: 'Никита Yellow', rating: null, rank: null });
    return rows;
  }
  function details(data, name) {
    var player = data.players[name] || {}, list = player.list || [];
    var tournaments = new Map(data.tournaments.map(function (t, i) { return [t.id, { year: t.year, order: i }]; }));
    var runs = list.filter(function (r) { return tournaments.get(r.t)?.year === 2026; })
      .sort(function (a, b) { return tournaments.get(a.t).order - tournaments.get(b.t).order; });
    var facts = [], tables = runs.filter(function (r) { return r.place <= 9; }).length;
    if (runs.length) {
      facts.push('Топ-9 в 2026: ' + tables + ' из ' + runs.length + ' выступлений (' + Math.round(tables / runs.length * 100) + '%).');
      facts.push('Последние ' + Math.min(3, runs.length) + ' выступления: ' + runs.slice(-3).map(function (r) { return r.short + ' — ' + r.place + '-е'; }).join('; ') + '.');
    }
    var comeback = runs.filter(function (r) { return r.delta > 0 && r.stack_rank > 0; }).sort(function (a, b) { return b.delta - a.delta; })[0];
    if (comeback) facts.push('Камбэк 2026: ' + comeback.short + ', ' + comeback.stack_rank + '-й стек → ' + comeback.place + '-е место (+' + comeback.delta + ' позиций).');
    var previous = list.find(function (r) { return r.t === 'FF25'; });
    var past = list.filter(function (r) { return tournaments.get(r.t)?.year === 2025; }).sort(function (a, b) { return a.place - b.place; });
    if (previous) facts.push('Финал финалистов 2025: ' + previous.place + '-е место.');
    else if (past.length) facts.push('Лучшее место в базе за 2025: ' + past[0].place + '-е, ' + past[0].short + '.');
    else if (runs.length) {
      var best = runs.slice().sort(function (a, b) { return a.place - b.place; })[0];
      facts.push('Лучшее место 2026: ' + best.place + '-е из ' + best.of + ', ' + best.short + '.');
    }
    var passport = player.passport || {};
    if (passport.first && /^\d{4}-\d{2}-\d{2}$/.test(passport.first)) facts.push('Первое посещение по анкете: ' + passport.first.split('-').reverse().join('.') + '.');
    if (passport.hand) facts.push('Любимая рука по анкете: ' + passport.hand + '.');
    return { runs: runs, facts: facts };
  }
  function render(data) {
    var rows = roster(data);
    var h = '<section class="ff-hero"><span class="ff-eyebrow">неПокер · Циферблат · 19 декабря 2026</span><h1>Год сыгран.<br>Финал впереди.</h1><p>19 лучших по рейтингу. Один действующий чемпион. Один новый трофей.</p><p>Никита Yellow возвращается защищать титул. Семён идёт после двух побед подряд. Богдан привёз первое место рейтинга. Остальным тоже есть что предъявить за столом.</p><a class="ff-jump" href="#ff2026/cards">Знакомимся с участниками ↓</a></section>';
    h += '<p class="note">Состав по рейтингу 2026 и чемпионской квоте. Статистика карточек — финальные турниры 2026, включая однодневные. Факты 2025 года подписаны отдельно. Анкетные сведения — из профилей игроков. Каждый PNG — 1080 × 1920.</p>' +
      '<button class="btn" type="button" id="ff-download-all">Скачать все 20 карточек · ZIP</button>' +
      '<p class="note" role="status" id="ff-status"></p>' +
      '<section class="ff-poster"><h2>Все участники на одной афише</h2>' +
      '<canvas id="ff-poster" width="1600" height="2000" role="img" aria-label="' +
      esc('Финал финалистов, 19 декабря 2026. Участники: ' + rows.map(function (row) { return data.display[row.name] || row.name; }).join(', ')) +
      '"></canvas><button type="button" class="btn" id="ff-poster-download">Скачать афишу · PNG</button>' +
      '<p class="note">1600 × 2000 · все 20 участников</p></section><div class="ff-grid" id="ff-cards">';
    rows.forEach(function (row, i) {
      var story = stories[row.name], info = details(data, row.name), runs = info.runs;
      var medals = runs.filter(function (r) { return r.place <= 3; }).length, color = colors[i % colors.length];
      if (!story) story = ['Твой финал года', 'Место среди 19 лучших игроков рейтинга 2026.', 'Рейтинг уже сказал своё слово. Теперь очередь карт.'];
      h += '<article class="ff-item"><div class="ff-card" style="--ff-bg:' + color[0] + ';--ff-ink:' + color[1] + '">' +
        '<div class="ff-kicker">ФИНАЛ ФИНАЛИСТОВ / 2026</div><div class="ff-rank">' + (row.rank ? '#' + row.rank : '★') + '</div>' +
        '<p class="ff-role">' + (row.rank ? 'МЕСТО В РЕЙТИНГЕ' : 'ДЕЙСТВУЮЩИЙ ЧЕМПИОН') + '</p>' +
        '<h2>' + esc(data.display[row.name] || row.name) + '</h2><p class="ff-title">' + esc(story[0]) + '</p>' +
        '<div class="ff-stats"><div><b>' + (row.rating ?? '2025') + '</b><span>' + (row.rating ? 'очков рейтинга' : 'год чемпионства') + '</span></div><div><b>' + runs.length + '</b><span>финалов в 2026</span></div><div><b>' + medals + '</b><span>призовых в 2026</span></div></div>' +
        '<p class="ff-fact">' + esc(story[1]) + '</p><ul class="ff-details">' + info.facts.map(function (fact) { return '<li>' + esc(fact) + '</li>'; }).join('') + '</ul><p class="ff-joke">' + esc(story[2]) + '</p><div class="ff-bottom">неПокер ♠ <span>19.12.2026</span></div></div>' +
        '<div class="ff-actions"><a href="#players/id:' + data.player_directory.ids[row.name] + '">Профиль игрока</a><button type="button" class="chip" data-ff-png="' + i + '">Скачать PNG</button></div></article>';
    });
    return h + '</div>';
  }
  function cardBlob(data, index) {
    var row = roster(data)[index], story = stories[row.name] || ['Твой финал года', 'В числе лучших по рейтингу 2026.', 'Следующий ход — за тобой.'];
    var info = details(data, row.name);
    var cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1920;
    var c = cv.getContext('2d'), palette = colors[index % colors.length], dark = palette[1];
    c.fillStyle = palette[0]; c.fillRect(0, 0, 1080, 1920);
    c.globalAlpha = .12; c.fillStyle = dark;
    for (var i = 0; i < 4; i++) { c.beginPath(); c.arc(1070, 150 + i * 120, 420 - i * 55, 0, Math.PI * 2); c.fill(); }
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
    text('ФИНАЛ ФИНАЛИСТОВ / 2026', 25, 800, 64, 74, 950, 32);
    text(row.rank ? '#' + row.rank : '★', 230, 900, 52, 330, 960, 240);
    text(row.rank ? 'МЕСТО В РЕЙТИНГЕ' : 'ДЕЙСТВУЮЩИЙ ЧЕМПИОН', 25, 800, 64, 395, 950, 34);
    var y = text(data.display[row.name] || row.name, 76, 900, 60, 490, 950, 84);
    y = text(story[0], 38, 700, 64, y + 6, 940, 48);
    var runs = info.runs;
    var stats = [[row.rating ?? 2025,row.rating ? 'очков рейтинга' : 'год чемпионства'],[runs.length,'финалов в 2026'],[runs.filter(function(r){return r.place<=3;}).length,'призовых в 2026']];
    y = Math.max(y + 50, 735);
    stats.forEach(function (stat, i) { text(stat[0], 56, 900, 64 + i * 325, y, 305, 62); text(stat[1], 23, 600, 64 + i * 325, y + 39, 305, 30); });
    y = text(story[1], 34, 650, 64, y + 125, 950, 45);
    info.facts.forEach(function (fact) { y = text('• ' + fact, 30, 600, 64, y + 18, 950, 40); });
    text(story[2], 32, 500, 64, y + 28, 950, 43);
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
