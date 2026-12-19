const cards = [
  { label: 'Подписчики', value: '—', hint: 'Снимки начнут собираться после подключения' },
  { label: 'Прирост за 7 дней', value: '—', hint: 'Недостаточно данных' },
  { label: 'Публикации за 7 дней', value: '0', hint: 'Новые посты появятся здесь' },
];

export default function App() {
  return <main className="shell">
    <header className="topbar"><div><span className="eyebrow">TELEGRAM CHANNEL INTELLIGENCE</span><h1>Обзор</h1></div><div className="avatar">DA</div></header>
    <section className="welcome"><div><p className="eyebrow">DASHBOARD / OVERVIEW</p><h2>Всё под контролем.</h2><p>Аналитика твоих Telegram-каналов в одном месте.</p></div><div className="orb" /></section>
    <section className="metrics">{cards.map(card => <article className="metric" key={card.label}><span>{card.label}</span><strong>{card.value}</strong><small>{card.hint}</small></article>)}</section>
    <section className="panel"><div className="panel-head"><div><p className="eyebrow">CHANNELS</p><h3>Мои каналы</h3></div><button disabled>＋ Добавить канал</button></div><div className="empty"><div className="empty-icon">◈</div><strong>Пока нет подключённых каналов</strong><p>Добавь бота администратором канала, затем подключи его через Telegram.</p></div></section>
    <footer>Данные Bot API · История собирается с момента подключения</footer>
  </main>;
}
