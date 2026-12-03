const tg = window.Telegram?.WebApp; 
if (tg) { 
    tg.ready(); 
    tg.expand(); 
}

const Q = {
  light: [
    { t: "Ты допьёшь воду из бутылки партнёра, если своей не окажется под рукой?", b: "быт", type: "hygiene" },
    { t: "Ты доешь остатки с тарелки партнёра?", b: "быт", type: "hygiene" },
    { t: "Ты наденешь футболку, которую партнёр только что снял после прогулки?", b: "быт", type: "hygiene" },
    { t: "Ты воспользуешься расчёской партнёра, не спросив разрешения?", b: "быт", type: "hygiene" },
    { t: "Ты вытрешь руки полотенцем партнёра, если своего рядом нет?", b: "быт", type: "hygiene" },
    { t: "Ты съешь кусок торта, от которого партнёр уже откусил?", b: "быт", type: "hygiene" },
    { t: "Ты почистишь зубы пальцем, если в поездке у вас не окажется ни одной щётки?", b: "быт", type: "hygiene" },
    { t: "Ты наденешь носки партнёра, если свои промокнут?", b: "быт", type: "hygiene" },
    { t: "Ты выпьешь из одной кружки с партнёром, если другой посуды не будет?", b: "быт", type: "hygiene" },
    { t: "Ты доешь ужин, который партнёр приготовил, но оставил недоеденным?", b: "быт", type: "hygiene" }
  ],
  standardExtra: [
    { t: "Ты почистишь зубы щёткой партнёра, если свою забудешь дома?", b: "гигиена", type: "hygiene" },
    { t: "Ты побреешься бритвой партнёра, если сначала сполоснёшь её?", b: "гигиена", type: "hygiene" },
    { t: "Ты съешь суп, в который партнёр уже макнул свою ложку?", b: "гигиена", type: "hygiene" },
    { t: "Ты выпьешь напиток через соломинку партнёра?", b: "гигиена", type: "hygiene" },
    { t: "Ты воспользуешься зубной нитью партнёра?", b: "гигиена", type: "hygiene" },
    { t: "Ты позволишь партнёру ответить на сообщение с твоего телефона вместо тебя?", b: "границы", type: "habits" },
    { t: "Ты спокойно отпустишь партнёра на целый вечер к друзьям, не требуя ни одного сообщения?", b: "границы", type: "habits" },
    { t: "Ты не обидишься, если партнёр захочет провести выходной в одиночестве?", b: "границы", type: "habits" },
    { t: "Ты покажешь партнёру свою переписку с лучшим другом, если партнёр попросит?", b: "границы", type: "habits" },
    { t: "Ты назовёшь партнёру пароль от своего телефона, если партнёр об этом попросит?", b: "границы", type: "habits" }
  ],
  date: [
    { t: "Ты согласишься на свидание в месте, которое выберет партнёр, не зная заранее, куда вы идёте?", b: "свидание", type: "date" },
    { t: "Ты станцуешь на людях под любимую песню партнёра, если партнёр станцует вместе с тобой?", b: "свидание", type: "date" },
    { t: "Ты поедешь в путешествие без заранее забронированного жилья?", b: "свидание", type: "date" },
    { t: "Ты скажешь «Я тебя люблю» вслух в переполненном вагоне метро?", b: "свидание", type: "date" },
    { t: "Ты съешь любое блюдо, которое партнёр закажет для тебя, не показав меню?", b: "свидание", type: "date" },
    { t: "Ты согласишься на свидание, на котором нельзя доставать телефон ни разу?", b: "свидание", type: "date" },
    { t: "Ты позволишь партнёру выбрать тебе наряд на важное свидание?", b: "свидание", type: "date" },
    { t: "Ты споёшь партнёру песню по видеосвязи при его друзьях?", b: "свидание", type: "date" },
    { t: "Ты согласишься отметить годовщину дома за настольной игрой вместо ресторана?", b: "свидание", type: "date" },
    { t: "Ты поцелуешь партнёра на глазах у большой толпы?", b: "свидание", type: "date" },
    { t: "Ты согласишься на спонтанный отпуск: билеты купили сегодня, вылет завтра?", b: "свидание", type: "date" },
    { t: "Ты будешь хранить билеты и чеки с ваших свиданий, как «музей отношений»?", b: "свидание", type: "date" }
  ],
  life: [
    { t: "Ты согласишься делить с партнёром один шкаф пополам, без исключений?", b: "быт вдвоём", type: "habits" },
    { t: "Ты будешь мыть посуду каждый день, если партнёр возьмёт на себя готовку?", b: "быт вдвоём", type: "habits" },
    { t: "Ты навсегда уступишь партнёру любимую сторону кровати?", b: "быт вдвоём", type: "habits" },
    { t: "Ты будешь жить с храпом партнёра, не отправляя его спать на диван?", b: "быт вдвоём", type: "habits" },
    { t: "Ты промолчишь, если партнёр в сотый раз бросит носки посреди комнаты?", b: "быт вдвоём", type: "habits" },
    { t: "Ты согласишься, чтобы коллекция любимых вещей партнёра заняла в вашей квартире целую комнату?", b: "быт вдвоём", type: "habits" },
    { t: "Ты согласишься спать под отдельными одеялами, если партнёру так удобнее?", b: "быт вдвоём", type: "habits" },
    { t: "Ты без претензий будешь просыпаться от будильника партнёра в шесть утра?", b: "быт вдвоём", type: "habits" },
    { t: "Ты выдержишь неделю вдвоём с партнёром без телефонов и интернета?", b: "быт вдвоём", type: "habits" },
    { t: "Ты разрешишь партнёру выбирать фильм на вечер пять дней подряд?", b: "быт вдвоём", type: "habits" },
    { t: "Ты согласишься никогда не ложиться спать в ссоре?", b: "быт вдвоём", type: "habits" },
    { t: "Ты согласишься завести питомца, о котором мечтает партнёр, хотя сам он тебе не нужен?", b: "быт вдвоём", type: "habits" }
  ],
  crazy: [
    { t: "Ты согласишься целый месяц разговаривать с партнёром только в рифму?", b: "дилемма", type: "humor" },
    { t: "Ты выйдешь на улицу с партнёром в парных костюмах динозавров?", b: "дилемма", type: "humor" },
    { t: "Ты откажешься от любимой еды на месяц, если партнёр откажется от своей?", b: "дилемма", type: "humor" },
    { t: "Ты согласишься сутки выполнять любые безопасные просьбы партнёра?", b: "дилемма", type: "humor" },
    { t: "Ты сфотографируешься с партнёром в самых нелепых образах и выложишь снимок в сторис?", b: "дилемма", type: "humor" },
    { t: "Ты целую неделю будешь называть партнёра только смешным прозвищем, которое придумают друзья?", b: "дилемма", type: "humor" },
    { t: "Ты споёшь в караоке самую неловкую песню, если об этом попросит партнёр?", b: "дилемма", type: "humor" },
    { t: "Ты согласишься, чтобы друзья неделю читали вашу общую переписку, если партнёр согласится на то же?", b: "дилемма", type: "humor" },
    { t: "Ты попробуешь самый странный продукт в магазине, если партнёр попробует вместе с тобой?", b: "дилемма", type: "humor" },
    { t: "Ты спокойно проведёшь два часа с партнёром в застрявшем лифте без телефона?", b: "дилемма", type: "humor" },
    { t: "Ты согласишься на день поменяться ролями: ты живёшь как партнёр, а партнёр — как ты?", b: "дилемма", type: "humor" },
    { t: "Ты согласишься на парные временные татуировки с самой нелепой надписью?", b: "дилемма", type: "humor" }
  ]
};
Q.standard = [...Q.light, ...Q.standardExtra]; // «Стандарт» = «Лайт» + 10 вопросов про гигиену и границы
delete Q.standardExtra;
const B = {
  hygiene: ["А если бы за это давали 1000 рублей?", "А если бы от этого зависело свидание мечты?", "А если бы партнёр очень попросил?", "А если бы никто никогда не узнал?", "А если бы это нужно было сделать, чтобы спасти отпуск?"],
  trust: ["А если бы это случилось один раз и больше никогда?", "А если бы партнёр поклялся, что это была ошибка?", "А если бы вы были вместе уже десять лет?", "А если бы у вас были дети?", "А если бы партнёр сам предложил рассказать всё с самого начала?"],
  cheating: ["А если бы это случилось один раз и по пьяни?", "А если бы партнёр сам во всём признался?", "А если бы вы были вместе уже десять лет?", "А если бы у вас были дети?", "А если бы партнёр согласился на семейную терапию?"],
  money: ["А если бы сумма была в десять раз больше?", "А если бы от этого зависела ваша квартира?", "А если бы партнёр пообещал вернуть всё до копейки?", "А если бы об этом узнали ваши родители?"],
  humor: ["А если бы это сняли на видео?", "А если бы об этом узнали твои родители?", "А если бы партнёр поставил тебе ультиматум?", "А если бы это стало вашей фишкой в отношениях?"],
  date: ["А если бы вокруг были знакомые?", "А если бы партнёр заранее ничего не знал?", "А если бы это было на годовщину?", "А если бы за это обещали романтический ужин?", "А если бы это сняли на видео?"],
  habits: ["А если бы это было всего раз в месяц?", "А если бы партнёр делал то же самое для тебя?", "А если бы от этого зависел мир в доме?", "А если бы это длилось целый год?", "А если бы вы жили вместе уже десять лет?"],
  family: ["А если бы у вас уже были дети?", "А если бы это было всего на год?", "А если бы родители партнёра очень просили?", "А если бы вы оба получили от этого выгоду?", "А если бы решать пришлось прямо сегодня?"],
  secrets: ["А если бы партнёр сделал то же самое?", "А если бы так пришлось делать каждую неделю?", "А если бы это помогло избежать ссоры?", "А если бы партнёр пообещал ничего не использовать против тебя?", "А если бы об этом больше никто не узнал?"]
};
const TRASH_TALK = [
  "Ой, а мнения разошлись 😬",
  "Это фиаско 💀",
  "Кто-то сейчас точно соврал 🤥",
  "Ору, вы вообще не совпали 🤣",
  "Ну и ну… Жесть! 🤦",
  "Кажется, кто-то спит на диване 🛋️",
  "Рассинхрон detected 📉",
  "А вы точно вместе? 🕵️",
  "Тут явно назревает спор 📝",
  "Ой-ой, а ведь так хорошо начинали…",
  "У каждого свои тараканы 🪳",
  "Это недопонимание мы запомним! 👀",
  "Ты сейчас серьёзно? 😳",
  "Мозговой штурм провален 🧠💥",
  "Кринж-момент (в хорошем смысле!) 🙈",
  "Вот это поворот! 🎢",
  "Обсудим это за ужином 🍝"
];
const TITLES = [
  {
    "min": 90,
    "title": "Идеальные близнецы 👯",
    "desc": "Вы читаете мысли друг друга. Или просто одинаково врёте. Неважно, результат топ!"
  },
  {
    "min": 70,
    "title": "Крепкая команда 🤝",
    "desc": "Вы хорошо знаете друг друга, но иногда всё равно удивляете. Это нормально, так даже интереснее!"
  },
  {
    "min": 50,
    "title": "Работаем над отношениями 🛠",
    "desc": "Есть над чем подумать. Возможно, стоит обсудить пару вопросов на досуге."
  },
  {
    "min": 0,
    "title": "Вы вообще про одно? 🤯",
    "desc": "Похоже, вы из разных вселенных. Самое время узнать друг друга заново!"
  }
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


// ---------- паки ----------
// Бесплатные паки: вопросы лежат здесь, в Q. Платные: вопросы приходят с сервера только после покупки.
const FREE_PACKS = [
  { id: 'light',    emoji: '🌿', title: 'Лайт',               desc: 'быт и гигиена' },
  { id: 'standard', emoji: '🔥', title: 'Стандарт',           desc: 'гигиена + границы' },
  { id: 'date',     emoji: '🍿', title: 'Свидание',           desc: 'романтика и приключения' },
  { id: 'life',     emoji: '🏠', title: 'Совместная жизнь',   desc: 'привычки и быт вдвоём' },
  { id: 'crazy',    emoji: '🤪', title: 'Безумные дилеммы',   desc: 'смешные и нелепые задания' }
];
const PAID_PACKS = [
  { id: 'hard',    emoji: '💀', title: 'Хардкор',            desc: 'треш, юмор, измена, деньги + босс', count: 44, price: 149 },
  { id: 'family',  emoji: '💍', title: 'Семья и будущее',    desc: 'переезд, дети, свадьба, деньги',     count: 25, price: 99 },
  { id: 'secrets', emoji: '🕵️', title: 'Секреты и соцсети',  desc: 'телефоны, пароли, бывшие, правда',   count: 25, price: 99 }
];

const NEED_INLINE = 'Игра открыта не тем способом, поэтому покупка недоступна. Закройте её, напишите боту /start и нажмите кнопку «🚀 Открыть игру» в чате.';
const API = 'https://miniature-happiness-1-csyt.onrender.com';
let statusError = null;      // почему не удалось проверить покупки (показываем пользователю)
let owned = new Set();       // какие платные паки куплены (приходит с сервера)
let bundlePrice = null;      // цена набора «все оставшиеся паки» (null — набор не нужен)
const packCache = {};        // уже загруженные платные вопросы
let lastResult = null;

// Понятное объяснение ответа сервера с ошибкой авторизации
const explain = (data) => data?.error || 'Неизвестная ошибка. Попробуйте позже.';
const NETWORK_ERROR = 'Сервер не отвечает (возможно, он просыпается). Подождите минуту и нажмите «Повторить».';

const questionWord = n => (n % 10 === 1 && n % 100 !== 11) ? 'вопрос' : ([2, 3, 4].includes(n % 10) && ![12, 13, 14].includes(n % 100)) ? 'вопроса' : 'вопросов';

function renderModes() {
  const free = FREE_PACKS.map(p => {
    const n = Q[p.id].length;
    return `<button class="mode-btn" data-mode="${p.id}"><span class="mode-title">${p.emoji} ${p.title}</span><span class="mode-desc">${n} ${questionWord(n)}: ${p.desc}.</span></button>`;
  }).join('');
  const paid = PAID_PACKS.map(p => {
    const has = owned.has(p.id);
    const tag = has ? '<span class="mode-tag owned">✓ куплено</span>' : `<span class="mode-tag">🔒 ${p.price} ⭐</span>`;
    return `<button class="mode-btn paid" data-mode="${p.id}"><span class="mode-title">${p.emoji} ${p.title}${tag}</span><span class="mode-desc">${p.count} ${questionWord(p.count)}: ${p.desc}.</span></button>`;
  }).join('');
  const notice = statusError ? `<div class="notice">⚠️ ${statusError} <button id="btnRetry" class="retry-btn">Повторить</button></div>` : '';
  $('modes').innerHTML = `${notice}<div class="section-title">Бесплатно</div>${free}<div class="section-title">Платные паки</div>${paid}`;
  const btn = $('btnBuy');
  if (bundlePrice) { btn.style.display = 'block'; btn.textContent = `⭐ Все оставшиеся паки — ${bundlePrice} ⭐ (скидка 25%)`; }
  else { btn.style.display = 'none'; }
}

async function api(path, extra = {}) {
  const r = await fetch(API + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ initData: tg?.initData || '', ...extra })
  });
  return { status: r.status, data: await r.json() };
}

async function refreshStatus() {
  if (!tg?.initData) return;
  try {
    const { data } = await api('/status');
    if (data.ok) {
      statusError = null;
      owned = new Set(data.owned);
      bundlePrice = data.bundle_price;
      PAID_PACKS.forEach(p => { if (data.prices?.[p.id]) p.price = data.prices[p.id]; });
    } else {
      statusError = explain(data);
    }
  } catch (e) { statusError = NETWORK_ERROR; }
  renderModes();
}

function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
// Вопросы идут в случайном порядке, а «босс»-вопросы всегда в самом конце
const prepare = qs => [...shuffle(qs.filter(q => q.b !== 'босс')), ...qs.filter(q => q.b === 'босс')];

async function offerPurchase(pack) {
  if (!tg) { alert(`Пак «${pack.title}» платный. Откройте бота @TreshCheckBot и купите доступ.`); return; }
  let message = `Пак «${pack.title}» стоит ${pack.price} ⭐ Stars. Купить?`;
  try {
    const { data } = await api('/preview', { pack: pack.id });
    if (data.ok) {
      let q = data.question; if (q.length > 150) q = q.slice(0, 147) + '…';
      message = `«${q}»\n\nЭто пробный вопрос. Ещё ${data.total - 1} — в паке «${pack.title}».`;
    }
  } catch (e) {}
  const buttons = [{ id: 'buy', type: 'default', text: `Купить за ${pack.price} ⭐` }];
  if (bundlePrice) buttons.push({ id: 'bundle', type: 'default', text: `Все паки — ${bundlePrice} ⭐` });
  buttons.push({ type: 'close' });
  tg.showPopup({ title: `${pack.emoji} ${pack.title}`.slice(0, 64), message: message.slice(0, 256), buttons }, (id) => {
    if (id === 'buy') buy(pack.id);
    if (id === 'bundle') buy('bundle');
  });
}

async function startGame(mode) {
  let qs;
  const pack = PAID_PACKS.find(p => p.id === mode);
  if (pack) {
    if (!tg?.initData) { tg ? tg.showAlert(NEED_INLINE) : alert('Откройте игру через бота @TreshCheckBot.'); return; }
    if (!owned.has(mode)) await refreshStatus();
    if (statusError) { tg.showAlert(statusError); return; }
    if (!owned.has(mode)) { await offerPurchase(pack); return; }
    if (!packCache[mode]) {
      try {
        const { data } = await api('/pack-questions', { pack: mode });
        if (!data.ok) { tg?.showAlert(explain(data)); return; }
        packCache[mode] = data.questions;
      } catch (e) { tg?.showAlert(NETWORK_ERROR.replace(' и нажмите «Повторить»', ' и попробуйте снова')); return; }
    }
    qs = prepare(packCache[mode]);
  } else {
    qs = prepare(Q[mode]);
  }
  state = { mode, questions: qs, idx: 0, turn: 1, answers: { 1: null, 2: null }, matches: 0, played: 0, brave: { 1: 0, 2: 0 }, disputed: [], bonusActive: false, bonusDone: false, bonusAnswers: { 1: null, 2: null } };
  api('/game-start').catch(() => {});
  show('gameScreen'); renderQuestion();
}

async function buy(packId) {
  if (!tg) return;
  if (!tg.initData) { tg.showAlert(NEED_INLINE); return; }
  try {
    const { data } = await api('/create-invoice', { pack: packId });
    if (data.ok) {
      tg.openInvoice(data.link, async (status) => {
        if (status === 'paid') {
          // Telegram сообщает серверу об оплате с небольшой задержкой — проверяем несколько раз
          const done = () => packId === 'bundle' ? bundlePrice === null : owned.has(packId);
          for (let i = 0; i < 6 && !done(); i++) {
            await refreshStatus();
            if (!done()) await new Promise(r => setTimeout(r, 1500));
          }
          tg.showAlert(done() ? 'Оплата прошла! Доступ открыт.' : 'Оплата прошла, доступ откроется через несколько секунд — перезайдите в игру.');
        } else if (status === 'cancelled') { tg.showAlert('Оплата отменена.'); }
        else if (status === 'failed') { tg.showAlert('Ошибка оплаты. Попробуйте позже.'); }
      });
    } else if (data.error === 'already_paid') {
      await refreshStatus(); tg.showAlert('Этот доступ у вас уже есть.');
    } else { tg.showAlert(explain(data)); }
  } catch (err) { tg.showAlert(NETWORK_ERROR.replace(' и нажмите «Повторить»', ' и попробуйте снова')); }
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
  let percent = state.played ? Math.round((state.matches / state.played) * 100) : 0;
  let titleData = TITLES.find(t => percent >= t.min) || TITLES[TITLES.length - 1];
  lastResult = { percent, matches: state.matches, played: state.played, title: titleData.title, desc: titleData.desc };
  $('braveVerdict').innerHTML = `<b>${titleData.title}</b><br><span style="font-size: 0.9rem; color: var(--muted);">${titleData.desc}</span>`;
  
  const painful = state.disputed.filter(d => ['trust', 'cheating', 'money', 'family', 'secrets'].includes(d.type));
  const pool = painful.length ? painful : state.disputed;
  if (pool.length) {
    const d = pool[Math.floor(Math.random() * pool.length)];
    $('disputedBlock').style.display = 'block';
    $('disputedBlock').innerHTML = `<b>Самый спорный вопрос:</b><div class="q">«${d.q}»</div>Игрок 1: <b>${d.a1 ? 'ДА' : 'НЕТ'}</b> · Игрок 2: <b>${d.a2 ? 'ДА' : 'НЕТ'}</b>`;
  } else { $('disputedBlock').style.display = 'none'; }
  
  const shareText = encodeURIComponent(`Мы прошли Треш-тест! 🔥\nНаш результат: ${percent}% совпадений (${state.matches} из ${state.played}).\nНаш титул: ${titleData.title}\n\nСлабо побить наш рекорд? 👇`);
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


$('modes').addEventListener('click', async (e) => {
  if (e.target.id === 'btnRetry') { e.target.disabled = true; await refreshStatus(); return; }
  const btn = e.target.closest('.mode-btn'); if (!btn || btn.classList.contains('loading')) return;
  btn.classList.add('loading');
  try { await startGame(btn.dataset.mode); } finally { btn.classList.remove('loading'); }
});
$('btnYes').addEventListener('click', () => answer(true));
$('btnNo').addEventListener('click', () => answer(false));
$('btnStop').addEventListener('click', () => { state.turn = 1; state.idx++; if (state.idx >= state.questions.length) finish(); else renderQuestion(); });
$('btnNext').addEventListener('click', next);
$('bonusYes').addEventListener('click', () => bonusAnswer(true));
$('bonusNo').addEventListener('click', () => bonusAnswer(false));
$('btnRestart').addEventListener('click', () => show('startScreen'));
$('btnMenu1').addEventListener('click', () => show('startScreen'));
$('btnMenu2').addEventListener('click', () => show('startScreen'));
$('btnBuy').addEventListener('click', () => buy('bundle'));

if (tg) {
    tg.BackButton.onClick(() => {
        const activeScreen = document.querySelector('.screen.active').id;
        if (activeScreen === 'gameScreen') {
            tg.showConfirm('Вы уверены, что хотите выйти в меню? Прогресс текущей игры потеряется.', (ok) => { if (ok) show('startScreen'); });
        } else { show('startScreen'); }
    });
}

renderModes();
refreshStatus();

// ---------- картинка с результатом ----------
function wrapText(ctx, text, x, y, maxWidth, lineHeight) {
  const words = text.split(' '); let line = '';
  for (const w of words) {
    const test = line ? line + ' ' + w : w;
    if (ctx.measureText(test).width > maxWidth && line) { ctx.fillText(line, x, y); line = w; y += lineHeight; }
    else line = test;
  }
  ctx.fillText(line, x, y);
  return y;
}

function drawCard(r) {
  const W = 1080, H = 1350, c = document.createElement('canvas'); c.width = W; c.height = H;
  const ctx = c.getContext('2d');
  const g = ctx.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#1a1025'); g.addColorStop(1, '#4a1a6b');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = 'rgba(255,77,109,.15)'; ctx.beginPath(); ctx.arc(W - 120, 160, 320, 0, Math.PI * 2); ctx.fill();
  ctx.textAlign = 'center';
  const font = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
  ctx.fillStyle = '#f0e6ff'; ctx.font = `800 64px ${font}`; ctx.fillText('Треш-тест для пар 🔥', W / 2, 150);
  ctx.fillStyle = '#ff4d6d'; ctx.font = `900 360px ${font}`; ctx.fillText(r.percent + '%', W / 2, 600);
  ctx.fillStyle = '#b8a9d0'; ctx.font = `600 48px ${font}`; ctx.fillText(`совпало ${r.matches} из ${r.played}`, W / 2, 690);
  ctx.fillStyle = '#f0e6ff'; ctx.font = `800 72px ${font}`; const last = wrapText(ctx, r.title, W / 2, 840, W - 160, 84);
  ctx.fillStyle = '#b8a9d0'; ctx.font = `500 42px ${font}`; wrapText(ctx, r.desc, W / 2, last + 90, W - 200, 56);
  ctx.fillStyle = '#f0e6ff'; ctx.font = `700 52px ${font}`; ctx.fillText('Проверьте себя: @TreshCheckBot', W / 2, H - 90);
  return c;
}

$('btnCard').addEventListener('click', async () => {
  if (!lastResult) return;
  const image = drawCard(lastResult).toDataURL('image/png');
  const btn = $('btnCard'); btn.disabled = true;
  try {
    if (tg?.initData) {
      const r = await fetch(API + '/send-card', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ initData: tg.initData, image })
      });
      const data = await r.json();
      if (data.ok) { tg.showAlert('Готово! Картинка пришла вам в чат с ботом. Перешлите её другу или выложите в историю.'); return; }
      if (r.status === 429) { tg.showAlert('Подождите несколько секунд и попробуйте снова.'); return; }
    }
    $('cardImg').src = image; $('cardOverlay').style.display = 'flex';
  } catch (e) {
    $('cardImg').src = image; $('cardOverlay').style.display = 'flex';
  } finally { btn.disabled = false; }
});
$('cardClose').addEventListener('click', () => { $('cardOverlay').style.display = 'none'; });
