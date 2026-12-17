const board = document.querySelector('#directions');
const cards = Array.from(board.querySelectorAll('[data-style]'));
const goals = Array.from(board.querySelectorAll('[data-goal]'));
const picks = {lesson:'annotated_product_story', poster:'kinetic_clay'};
let goal = 'lesson';
let chosen = picks[goal];

function update() {
  for (const item of goals) item.setAttribute('aria-pressed', String(item.dataset.goal === goal));
  const quick = board.querySelector('.shortlist');
  quick.replaceChildren();
  for (const card of cards) {
    const row = document.createElement('a');
    card.id = 'card-'+card.dataset.style;
    row.href = '#'+card.id;
    row.textContent = card.querySelector('h3').textContent+' · '+card.querySelector('mark').textContent
      + (card.dataset.style === picks[goal] ? '（推荐）' : '');
    quick.append(row);
    const selected = chosen === card.dataset.style;
    card.querySelector('.decision').textContent = picks[goal] === card.dataset.style ? '编辑首选' : '暂不采用';
    card.querySelector('.why').textContent = card.dataset[goal];
    const button = card.querySelector('.choose');
    button.setAttribute('aria-pressed', String(selected));
    button.textContent = selected ? '已选入取舍单' : '选这个方向';
    button.setAttribute('aria-label', button.textContent + ' · ' + card.querySelector('h3').textContent);
    card.classList.toggle('picked', selected);
  }
  board.querySelector('[role=status]').textContent = '我的选择　' + board.querySelector('.picked h3').textContent;
  board.querySelector('.plan p').textContent = chosen === picks[goal]
    ? '与编辑建议一致。下载后可查看三个方向的取舍和提示词。'
    : '与编辑建议不同。请先核对　' + board.querySelector('.picked .why').textContent;
}
for (const item of goals) item.onclick = () => {
  if (goal === item.dataset.goal) return;
  goal = item.dataset.goal;
  chosen = picks[goal];
  update();
};
for (const card of cards) card.querySelector('.choose').onclick = () => {
  chosen = card.dataset.style;
  update();
};
board.querySelector('#default-plan').onclick = () => { chosen = picks[goal]; update(); };
board.querySelector('#save-plan').onclick = () => {
  const report = {
    synthetic: true, model_called: false,
    brief: board.querySelector('h2 + p').innerText,
    focus: goals.find(item => item.dataset.goal === goal).textContent,
    selected: chosen, editorial_pick: picks[goal],
    directions: cards.map(card => ({
      id: card.dataset.style, name: card.querySelector('h3').textContent,
      match: card.querySelector('.tag b').textContent,
      verdict: card.querySelector('.decision').textContent,
      rationale: card.dataset[goal],
      prompts: Object.fromEntries([...card.querySelectorAll('dt')].map(el => [el.textContent, el.nextElementSibling.textContent])),
    })),
  };
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], {type:'application/json'}));
  a.download = 'creative-review-' + goal + '.json';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
};
update();
