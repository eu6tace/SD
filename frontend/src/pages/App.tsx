import { useEffect, useState } from 'react';

declare global {
  interface Window {
    Telegram?: { WebApp?: { initData?: string; ready?: () => void; expand?: () => void } };
  }
}

type Channel = {
  id: number;
  title: string;
  username: string | null;
  subscribers: number | null;
  subscribers_status: string;
};

type Dashboard = {
  channels: Channel[];
  summary: { subscribers: number | null; growth_7d: number | null; posts_7d: number };
  availability: { subscribers: string; growth_7d: string; posts_7d: string };
};

const apiBase = import.meta.env.VITE_API_BASE_URL ?? '';

function format(value: number | null) {
  return value === null ? '—' : new Intl.NumberFormat('ru-RU').format(value);
}

export default function App() {
  const [data, setData] = useState<Dashboard | null>(null);
  const [chat, setChat] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const initData = window.Telegram?.WebApp?.initData ?? '';

  async function request(path: string, init: RequestInit = {}) {
    if (!initData) throw new Error('Открой Mini App через Telegram - initData отсутствует.');
    const response = await fetch(`${apiBase}/api${path}`, {
      ...init,
      headers: { 'Content-Type': 'application/json', 'X-Telegram-Init-Data': initData, ...init.headers },
    });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail ?? `Ошибка API: ${response.status}`);
    }
    return response.status === 204 ? null : response.json();
  }

  async function refresh() {
    try {
      setError('');
      const result = await request('/dashboard');
      setData(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Не удалось загрузить данные');
    }
  }

  useEffect(() => {
    window.Telegram?.WebApp?.ready?.();
    window.Telegram?.WebApp?.expand?.();
    void refresh();
  }, []);

  async function addChannel(event: React.FormEvent) {
    event.preventDefault();
    if (!chat.trim()) return;
    setBusy(true);
    try {
      await request('/channels', { method: 'POST', body: JSON.stringify({ chat }) });
      setChat('');
      await refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Не удалось подключить канал');
    } finally {
      setBusy(false);
    }
  }

  async function disableChannel(id: number) {
    setBusy(true);
    try {
      await request(`/channels/${id}`, { method: 'DELETE' });
      await refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Не удалось отключить канал');
    } finally {
      setBusy(false);
    }
  }

  const cards = [
    { label: 'Подписчики', value: format(data?.summary.subscribers ?? null), hint: data?.availability.subscribers ?? 'Ожидание данных' },
    { label: 'Прирост за 7 дней', value: format(data?.summary.growth_7d ?? null), hint: data?.availability.growth_7d ?? 'Ожидание данных' },
    { label: 'Публикации за 7 дней', value: format(data?.summary.posts_7d ?? null), hint: data?.availability.posts_7d ?? 'Ожидание данных' },
  ];

  return <main className="shell">
    <header className="topbar"><div><span className="eyebrow">TELEGRAM CHANNEL INTELLIGENCE</span><h1>Обзор</h1></div><div className="avatar">TG</div></header>
    <section className="welcome"><div><p className="eyebrow">DASHBOARD / OVERVIEW</p><h2>Всё под контролем.</h2><p>Аналитика твоих Telegram-каналов в одном месте.</p></div><div className="orb" /></section>
    <section className="metrics">{cards.map(card => <article className="metric" key={card.label}><span>{card.label}</span><strong>{card.value}</strong><small>{card.hint}</small></article>)}</section>
    <section className="panel">
      <div className="panel-head"><div><p className="eyebrow">CHANNELS</p><h3>Мои каналы</h3></div><button onClick={() => void refresh()} disabled={busy}>Обновить</button></div>
      <form className="channel-form" onSubmit={addChannel}>
        <input aria-label="Идентификатор канала" value={chat} onChange={e => setChat(e.target.value)} placeholder="@channel или -1001234567890" />
        <button type="submit" disabled={busy || !chat.trim()}>{busy ? 'Подождите…' : '＋ Добавить'}</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      {!data?.channels.length ? <div className="empty"><div className="empty-icon">◈</div><strong>Пока нет подключённых каналов</strong><p>Добавь бота администратором канала, затем укажи @username или числовой ID.</p></div> :
        <div className="channel-list">{data.channels.map(channel => <article className="channel-row" key={channel.id}>
          <div><strong>{channel.title}</strong><small>{channel.username ? `@${channel.username}` : channel.id} · Подписчики: {format(channel.subscribers)}</small></div>
          <button className="secondary" disabled={busy} onClick={() => void disableChannel(channel.id)}>Отключить</button>
        </article>)}</div>}
    </section>
    <footer>Данные Bot API · История собирается с момента подключения · — означает отсутствие данных</footer>
  </main>;
}
