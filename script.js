const tg = window.Telegram?.WebApp; 
if (tg) { 
    tg.ready(); 
    tg.expand(); 
}

const Q = {
  light: [
    { t: "Ты бы допил воду из бутылки партнёра, если бы своей не было под рукой?", b: "быт", type: "hygiene" },
    { t: "Ты бы доел за партнёром с его тарелки, даже если он уже ел и оставил недоеденное?", b: "быт", type: "hygiene" },
    { t: "Ты бы надел футболку партнёра, которую он только что снял после прогулки?", b: "быт", type: "hygiene" },
    { t: "Ты бы воспользовался расчёской партнёра, не спрашивая?", b: "быт", type: "hygiene" },
    { t: "Ты бы вытер руки о полотенце партнёра, если бы своего не было?", b: "быт", type: "hygiene" },
    { t: "Ты бы съел кусок торта, от которого партнёр уже откусил, если бы он предложил?", b: "быт", type: "hygiene" },
    { t: "Ты бы почистил зубы пальцем, если бы партнёр забыл щётку в поездке, а своей у тебя не было?", b: "быт", type: "hygiene" },
    { t: "Ты бы надел носки партнёра, если бы свои промокли?", b: "быт", type: "hygiene" },
    { t: "Ты бы выпил из одной кружки с партнёром, если бы другой посуды не было?", b: "быт", type: "hygiene" },
    { t: "Ты бы съел еду, которую партнёр приготовил, но она ему не понравилась и он оставил её на тарелке?", b: "быт", type: "hygiene" }
  ],
  standard: [
    { t: "Ты бы почистил зубы щёткой партнёра, если бы своей не было, а очень нужно было?", b: "гигиена", type: "hygiene" },
    { t: "Ты бы воспользовался бритвой партнёра, предварительно сполоснув её?", b: "гигиена", type: "hygiene" },
    { t: "Ты бы съел суп, в который партнёр уже макнул свою ложку?", b: "гигиена", type: "hygiene" },
    { t: "Ты бы выпил напиток через соломинку партнёра?", b: "гигиена", type: "hygiene" },
    { t: "Ты бы поел из одной тарелки с партнёром, как в кино?", b: "гигиена", type: "hygiene" },
    { t: "Ты бы воспользовался зубной нитью партнёра?", b: "гигиена", type: "hygiene" },
    { t: "Ты бы надел нижнее бельё партнёра, если бы оно было чистым, но его?", b: "гигиена", type: "hygiene" },
    { t: "Ты бы поцеловал партнёра, который только что поел чеснок и не почистил зубы?", b: "гигиена", type: "hygiene" },
    { t: "Ты бы взял в рот ложку, которую партнёр только что облизал?", b: "гигиена", type: "hygiene" },
    { t: "Ты бы воспользовался мочалкой партнёра?", b: "гигиена", type: "hygiene" }
  ]
};
Q.standard.unshift(...Q.light); // стандарт = лайт + 10 доп. вопросов
const B = {
  hygiene: ["А если бы за это давали 1000 рублей?", "А если бы от этого зависело свидание мечты?", "А если бы партнёр очень попросил?", "А если бы никто никогда не узнал?", "А если бы это нужно было сделать, чтобы спасти отпуск?"],
  trust: ["А если бы это было один раз и больше никогда?", "А если бы партнёр поклялся, что это была ошибка?", "А если бы вы были вместе уже десять лет?", "А если бы у вас были дети?", "А если бы он сам предложил рассказать всё с самого начала?"],
  cheating: ["А если бы это было один раз и по пьяни?", "А если бы партнёр сам во всём признался?", "А если бы вы были вместе уже десять лет?", "А если бы у вас были дети?", "А если бы он согласился на семейную терапию?"],
  money: ["А если бы сумма была в десять раз больше?", "А если бы от этого зависела ваша квартира?", "А если бы партнёр пообещал вернуть всё до копейки?", "А если бы об этом узнали ваши родители?"],
  humor: ["А если бы это было на видео?", "А если бы об этом узнали твои родители?", "А если бы партнёр поставил тебе ультиматум?", "А если бы это стало вашей фишкой в отношениях?"]
};

const TRASH_TALK = [
    "Ой, а мнения разошлись 😬", "Это фиаско, братан 💀", "Кто-то сейчас точно соврал 🤥", "Ору, вы вообще не совпали 🤣",
    "Ну и ну... Жесть! 🤦‍♂️", "Кажется, кто-то спит на диване 🛋️", "Рассинхрон detected 📉", "А вы точно вместе? 🕵️‍♂️",
    "Тут явно назревает спор 📝", "Ой-ой, а ведь так хорошо начинали...", "Ну, у каждого свои тараканы 🪳", "Это недопонимание мы запомним! 👀",
    "Ты сейчас серьезно? 😳", "Мозговой штурм провален 🧠💥", "Ловите кринж-момент (в хорошем смысле!)"
];

const TITLES = [
    { min: 90, title: "Идеальные близнецы 👯‍♂️", desc: "Вы читаете мысли друг друга. Или просто одинаково врёте. Не важно, результат — топ!" },
    { min: 70, title: "Крепкая команда 🤝", desc: "Вы знаете друг друга, но иногда всё равно удивляете. Это нормально, так даже интереснее!" },
    { min: 50, title: "Работаем над отношениями 🛠", desc: "Есть над чем подумать. Возможно, вам стоит обсудить пару вопросов на досуге." },
    { min: 0, title: "Вы вообще про одно? 🤯", desc: "Похоже, вы из разных вселенных. Самое время узнать друг друга заново!" }
];

let state = {};
const $ = id => document.getElementById(id);

const show = id => { 
    document.querySelectorAll('.screen').forEach(s => s.classList.remove('active')); 
    $(id).classList.add('active'); 
    if (tg) {
        if (id === 'startScreen') { tg.BackButton.hide(); } else { tg.BackButton.show(); }
    }
};

const API = 'https://miniature-happiness-79za.onrender.com';
let isPaid = false;
let hardQuestions = null;

async function api(path) {
  const r = await fetch(API + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ initData: tg?.initData || '' })
  });
  return { status: r.status, data: await r.json() };
}

async function refreshStatus() {
  // initData передаётся Telegram при запуске Mini App.
  // Без него сервер не сможет безопасно определить пользователя.
  if (!tg?.initData) {
    updateBuyBtn();
    return false;
  }

  try {
    const result = await api('/status');
    if (result.status === 401) {
      console.warn('Telegram initData не прошёл проверку авторизации.');
      updateBuyBtn();
      return false;
    }
    isPaid = result.data.paid === true;
  } catch (e) {
    console.error('Не удалось проверить статус покупки:', e);
  }

  updateBuyBtn();
  return isPaid;
}

async function startGame(mode) {
  let qs;
  if (mode === 'hard') {
    if (!isPaid) await refreshStatus();
    if (!isPaid) {
      if (tg) {
        tg.showConfirm('Режим «Хардкор» стоит 149 ⭐ Stars. Купить?', (ok) => { if (ok) buyHardcore(); });
      } else {
        alert('Режим «Хардкор» платный. Откройте бота @TreshCheckBot и купите доступ.');
      }
      return;
    }
    if (!hardQuestions) {
      try {
        const { data } = await api('/hard-questions');
        if (!data.ok) { tg?.showAlert('Не удалось загрузить вопросы. Попробуйте позже.'); return; }
        hardQuestions = data.questions;
      } catch (e) { tg?.showAlert('Ошибка сети. Попробуйте позже.'); return; }
    }
    qs = [...hardQuestions];
  } else {
    qs = [...Q[mode]];
  }
  state = { mode, questions: qs, idx: 0, turn: 1, answers: { 1: null, 2: null }, matches: 0, played: 0, brave: { 1: 0, 2: 0 }, disputed: [], bonusActive: false, bonusDone: false, bonusAnswers: { 1: null, 2: null } };
  api('/game-start').catch(() => {});
  show('gameScreen'); renderQuestion();
}

function renderQuestion() {
  const q = state.questions[state.idx];
  $('qCounter').textContent = `${state.idx + 1} / ${state.questions.length}`;
  $('progressBar').style.width = `${(state.idx / state.questions.length) * 100}%`;
  $('scoreCounter').textContent = `${state.matches} совп.`;
  $('qBadge').textContent = q.b; $('questionText').textContent = q.t;
  $('turnIndicator').innerHTML = `Отвечает <b>Игрок ${state.turn}</b>`;
  $('btnYes').disabled = false; $('btnNo').disabled = false; $('btnStop').style.display = 'block';
  state.answers = { 1: null, 2: null }; state.bonusActive = false; state.bonusDone = false; show('gameScreen');
}

function answer(val) {
  if (state.turn === 1) {
    state.answers[1] = val; state.turn = 2; $('turnIndicator').innerHTML = `Отвечает <b>Игрок 2</b>`;
    $('btnYes').disabled = true; $('btnNo').disabled = true;
    setTimeout(() => { $('btnYes').disabled = false; $('btnNo').disabled = false; }, 300); return;
  }
  state.answers[2] = val; state.played++;
  if (state.answers[1] === true) state.brave[1]++; if (state.answers[2] === true) state.brave[2]++;
  const match = state.answers[1] === state.answers[2];
  
  if (match) { state.matches++; } else { state.disputed.push({ q: state.questions[state.idx].t, a1: state.answers[1], a2: state.answers[2], type: state.questions[state.idx].type }); }
  
  $('answersReveal').innerHTML = `Игрок 1: <b style="color:${state.answers[1] ? 'var(--yes)' : 'var(--no)'}">${state.answers[1] ? 'ДА' : 'НЕТ'}</b> &nbsp;·&nbsp; Игрок 2: <b style="color:${state.answers[2] ? 'var(--yes)' : 'var(--no)'}">${state.answers[2] ? 'ДА' : 'НЕТ'}</b>`;
  
  if (match) {
      $('matchResult').textContent = 'СОВПАЛО +1';
      $('matchResult').className = 'match yes';
      $('matchResult').style.fontSize = '1.8rem';
  } else {
      const randomTrash = TRASH_TALK[Math.floor(Math.random() * TRASH_TALK.length)];
      $('matchResult').textContent = randomTrash;
      $('matchResult').className = 'match no';
      $('matchResult').style.fontSize = '1.2rem'; 
  }
  $('scoreCounter').textContent = `${state.matches} совп.`;
  
  if (!match) {
    state.bonusActive = true; $('bonusBlock').style.display = 'block';
    const type = state.questions[state.idx].type || 'hygiene'; const pool = B[type] || B.hygiene;
    $('bonusQuestion').innerHTML = `${pool[Math.floor(Math.random() * pool.length)]}<small>Отвечает Игрок 1</small>`;
    $('bonusQuestion').dataset.turn = '1'; $('bonusResult').textContent = ''; $('bonusYes').disabled = false; $('bonusNo').disabled = false;
    state.bonusAnswers = { 1: null, 2: null }; state.bonusDone = false;
  } else { $('bonusBlock').style.display = 'none'; }
  $('btnStop').style.display = 'none'; show('resultScreen');
}

function bonusAnswer(val) {
  if (!state.bonusActive) return;
  const turn = $('bonusQuestion').dataset.turn;
  if (turn === '1') {
    state.bonusAnswers[1] = val; $('bonusQuestion').dataset.turn = '2';
    $('bonusQuestion').innerHTML = $('bonusQuestion').innerHTML.replace('Отвечает Игрок 1', 'Отвечает Игрок 2');
    $('bonusYes').disabled = true; $('bonusNo').disabled = true;
    setTimeout(() => { $('bonusYes').disabled = false; $('bonusNo').disabled = false; }, 300); return;
  }
  state.bonusAnswers[2] = val;
  const same = state.bonusAnswers[1] === state.bonusAnswers[2];
  $('bonusResult').innerHTML = same ? '<span style="color:var(--yes)">Бонус: совпало! +1 к взаимопониманию</span>' : '<span style="color:var(--accent)">Бонус: тоже разошлись — зато честно</span>';
  $('bonusYes').disabled = true; $('bonusNo').disabled = true; state.bonusDone = true;
}

function next() {
  if (state.bonusActive && !state.bonusDone) { 
      if (tg) { tg.showConfirm('Бонус-вопрос не доигран. Пропустить?', (ok) => { if (ok) { state.idx++; state.turn = 1; if (state.idx >= state.questions.length) finish(); else renderQuestion(); } }); } 
      else { if (confirm('Бонус-вопрос не доигран. Пропустить?')) { state.idx++; state.turn = 1; if (state.idx >= state.questions.length) finish(); else renderQuestion(); } }
      return; 
  }
  state.idx++; state.turn = 1;
  if (state.idx >= state.questions.length) finish(); else renderQuestion();
}

function finish() {
  if (!state.finishedTracked) {
    state.finishedTracked = true;
    api('/game-finish').catch(() => {});
  }
  $('finalMatch').textContent = state.matches; $('finalTotal').textContent = state.played;
  $('finalBrave1').textContent = state.brave[1]; $('finalBrave2').textContent = state.brave[2];
  let percent = Math.round((state.matches / state.played) * 100);
  let titleData = TITLES.find(t => percent >= t.min) || TITLES[TITLES.length - 1];
  $('braveVerdict').innerHTML = `<b>${titleData.title}</b><br><span style="font-size: 0.9rem; color: var(--muted);">${titleData.desc}</span>`;
  
  const painful = state.disputed.filter(d => d.type === 'trust' || d.type === 'cheating' || d.type === 'money');
  const pool = painful.length ? painful : state.disputed;
  if (pool.length) {
    const d = pool[Math.floor(Math.random() * pool.length)];
    $('disputedBlock').style.display = 'block';
    $('disputedBlock').innerHTML = `<b>Самый спорный вопрос:</b><div class="q">«${d.q}»</div>Игрок 1: <b>${d.a1 ? 'ДА' : 'НЕТ'}</b> · Игрок 2: <b>${d.a2 ? 'ДА' : 'НЕТ'}</b>`;
  } else { $('disputedBlock').style.display = 'none'; }
  
  const shareText = encodeURIComponent(`Мы прошли Треш-тест! 🔥\nНаш результат: ${percent}% совпадений (${state.matches} из ${state.played}).\nНаш титул: ${titleData.title}\n\nСлабо вас побить этот рекорд? 👇`);
  const shareUrl = `https://t.me/share/url?url=https://t.me/TreshCheckBot&text=${shareText}`;
  
  let shareBtn = document.getElementById('btnShare');
  if (!shareBtn) {
      shareBtn = document.createElement('a');
      shareBtn.id = 'btnShare'; shareBtn.className = 'next-btn'; shareBtn.style.display = 'block'; shareBtn.style.textAlign = 'center'; shareBtn.style.textDecoration = 'none'; shareBtn.style.marginTop = '10px'; shareBtn.textContent = '🔥 Бросить вызов другу';
      const restartBtn = document.getElementById('btnRestart');
      restartBtn.parentNode.insertBefore(shareBtn, restartBtn);
  }
  shareBtn.href = shareUrl;
  show('finalScreen');
}

async function buyHardcore() {
  if (!tg) return;
  try {
    const { data } = await api('/create-invoice');
    if (data.ok) {
      tg.openInvoice(data.link, async (status) => {
        if (status === 'paid') {
          // сервер получает подтверждение от Telegram с небольшой задержкой — проверяем несколько раз
          for (let i = 0; i < 6 && !isPaid; i++) {
            await refreshStatus();
            if (!isPaid) await new Promise(r => setTimeout(r, 1500));
          }
          tg.showAlert(isPaid ? 'Оплата прошла! Режим Хардкор разблокирован.' : 'Оплата прошла, доступ откроется через несколько секунд — перезайдите в игру.');
        } else if (status === 'cancelled') { tg.showAlert('Оплата отменена.'); }
        else if (status === 'failed') { tg.showAlert('Ошибка оплаты. Попробуйте позже.'); }
      });
    } else if (data.error === 'already_paid') {
      isPaid = true; updateBuyBtn(); tg.showAlert('Режим «Хардкор» уже куплен.');
    } else { tg.showAlert('Ошибка: ' + (data.error || 'Не удалось создать счет')); }
  } catch (err) { tg.showAlert('Ошибка сети. Сервер мог заснуть — подождите минуту и попробуйте снова.'); }
}

document.querySelectorAll('.mode-btn').forEach(btn => btn.addEventListener('click', () => startGame(btn.dataset.mode)));
$('btnYes').addEventListener('click', () => answer(true));
$('btnNo').addEventListener('click', () => answer(false));
$('btnStop').addEventListener('click', () => { state.turn = 1; state.idx++; if (state.idx >= state.questions.length) finish(); else renderQuestion(); });
$('btnNext').addEventListener('click', next);
$('bonusYes').addEventListener('click', () => bonusAnswer(true));
$('bonusNo').addEventListener('click', () => bonusAnswer(false));
$('btnRestart').addEventListener('click', () => show('startScreen'));
$('btnMenu1').addEventListener('click', () => show('startScreen'));
$('btnMenu2').addEventListener('click', () => show('startScreen'));

if (tg) {
    tg.BackButton.onClick(() => {
        const activeScreen = document.querySelector('.screen.active').id;
        if (activeScreen === 'gameScreen') {
            tg.showConfirm('Вы уверены, что хотите выйти в меню? Прогресс текущей игры потеряется.', (ok) => { if (ok) show('startScreen'); });
        } else { show('startScreen'); }
    });
}

function updateBuyBtn() {
  $('btnBuy').style.display = isPaid ? 'none' : 'block';
}
$('btnBuy').addEventListener('click', () => buyHardcore());
updateBuyBtn();
refreshStatus();
