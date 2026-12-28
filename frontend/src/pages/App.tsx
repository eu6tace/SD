import { useEffect, useState } from 'react';
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';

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

type SubscriberPoint = { captured_at: string; subscribers: number; status: string };

type PostItem = { id: number; message_id: number; published_at: string; text: string | null; media_type: string; reactions: Record<string, number>; reactions_status: string; status: string };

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
  const [postsByChannel, setPostsByChannel] = useState<Record<number, PostItem[]>>({});
  const [historyByChannel, setHistoryByChannel] = useState<Record<number, SubscriberPoint[]>>({});
  const [reactionHistoryByChannel, setReactionHistoryByChannel] = useState<Record<number, { captured_at: string; message_id: number; total_reactions: number; status: string }[]>>({});
  const [expandedReactions, setExpandedReactions] = useState<number | null>(null);
  const [expandedHistory, setExpandedHistory] = useState<number | null>(null);
  const [expandedChannel, setExpandedChannel] = useState<number | null>(null);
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

  async function togglePosts(id: number) {
    if (expandedChannel === id) { setExpandedChannel(null); return; }
    setExpandedChannel(id);
    if (postsByChannel[id]) return;
    try {
      const result = await request(`/channels/${id}/posts?limit=20&offset=0`);
      setPostsByChannel(current => ({ ...current, [id]: result.items ?? [] }));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Не удалось загрузить публикации');
    }
  }

  async function toggleHistory(id: number) {
    if (expandedHistory === id) { setExpandedHistory(null); return; }
    setExpandedHistory(id);
    if (historyByChannel[id]) return;
    try {
      const result = await request(`/channels/${id}/subscribers/history?days=30`);
      setHistoryByChannel(current => ({ ...current, [id]: result.items ?? [] }));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Не удалось загрузить историю подписчиков');
    }
  }

  async function toggleReactions(id: number) {
    if (expandedReactions === id) { setExpandedReactions(null); return; }
    setExpandedReactions(id);
    if (reactionHistoryByChannel[id]) return;
    try {
      const result = await request(`/channels/${id}/reactions/history?days=30`);
      setReactionHistoryByChannel(current => ({ ...current, [id]: result.items ?? [] }));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Не удалось загрузить историю реакций');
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
          <div className="channel-actions"><button className="secondary" disabled={busy} onClick={() => void toggleHistory(channel.id)}>{expandedHistory === channel.id ? 'Скрыть график' : 'Подписчики'}</button><button className="secondary" disabled={busy} onClick={() => void togglePosts(channel.id)}>{expandedChannel === channel.id ? 'Скрыть посты' : 'Публикации'}</button><button className="secondary" disabled={busy} onClick={() => void toggleReactions(channel.id)}>{expandedReactions === channel.id ? 'Скрыть реакции' : 'Реакции'}</button><button className="secondary" disabled={busy} onClick={() => void disableChannel(channel.id)}>Отключить</button></div>
          {expandedHistory === channel.id && <div className="history-panel"><div className="history-heading"><strong>История подписчиков · 30 дней</strong><small>{historyByChannel[channel.id]?.length ? 'Official · снимки Bot API' : 'Unavailable · история начнёт накапливаться после подключения'}</small></div>{(historyByChannel[channel.id] ?? []).length > 1 ? <div className="history-chart"><ResponsiveContainer width="100%" height="100%"><LineChart data={historyByChannel[channel.id]} margin={{ top: 8, right: 12, bottom: 4, left: 0 }}><CartesianGrid strokeDasharray="3 3" stroke="#29263a" /><XAxis dataKey="captured_at" tickFormatter={value => new Date(value).toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' })} stroke="#8c879f" fontSize={11} /><YAxis width={48} stroke="#8c879f" fontSize={11} domain={['auto', 'auto']} /><Tooltip labelFormatter={value => new Date(String(value)).toLocaleString('ru-RU')} contentStyle={{ background: '#171522', border: '1px solid #39334f', borderRadius: 10 }} /><Line type="monotone" dataKey="subscribers" name="Подписчики" stroke="#a78bfa" strokeWidth={2.5} dot={false} activeDot={{ r: 4 }} /></LineChart></ResponsiveContainer></div> : <p className="history-empty">{(historyByChannel[channel.id] ?? []).length === 1 ? 'Есть один снимок. Для графика нужно минимум два.' : 'Нет собранных снимков за выбранный период.'}</p>}</div>}
          {expandedReactions === channel.id && <div className="history-panel"><div className="history-heading"><strong>Динамика реакций · 30 дней</strong><small>{reactionHistoryByChannel[channel.id]?.length ? "Collected · снимки Bot API" : "Unavailable · ожидаются обновления реакций"}</small></div>
            <p className="history-note">Каждая точка показывает сумму реакций одной публикации в момент полученного обновления. Это не общий счётчик канала.</p>
            {(reactionHistoryByChannel[channel.id] ?? []).length > 1 ? <div className="history-chart"><ResponsiveContainer width="100%" height="100%"><LineChart data={reactionHistoryByChannel[channel.id]} margin={{ top: 8, right: 12, bottom: 4, left: 0 }}><CartesianGrid strokeDasharray="3 3" stroke="#29263a" /><XAxis dataKey="captured_at" tickFormatter={value => new Date(value).toLocaleDateString("ru-RU", { day: "2-digit", month: "2-digit" })} stroke="#8c879f" fontSize={11} /><YAxis width={42} stroke="#8c879f" fontSize={11} domain={["auto", "auto"]} /><Tooltip labelFormatter={value => new Date(String(value)).toLocaleString("ru-RU")} formatter={(value, _name, item) => [value, `Публикация #${item.payload.message_id}`]} contentStyle={{ background: "#171522", border: "1px solid #39334f", borderRadius: 10 }} /><Line type="linear" dataKey="total_reactions" name="Реакции" stroke="#c084fc" strokeWidth={2} dot={{ r: 3 }} activeDot={{ r: 5 }} /></LineChart></ResponsiveContainer></div> : <p className="history-empty">{(reactionHistoryByChannel[channel.id] ?? []).length === 1 ? "Есть один снимок. Для динамики нужно минимум два." : "Нет собранных снимков реакций за выбранный период."}</p>}</div>}
          {expandedChannel === channel.id && <div className="post-list">{(postsByChannel[channel.id] ?? []).length === 0 ? <small>Пока нет собранных публикаций. Коллектор начинает историю после подключения бота.</small> : (postsByChannel[channel.id] ?? []).map(post => <article className="post-row" key={post.id}><strong>{post.text?.trim() || `[${post.media_type}]`}</strong><small>{new Date(post.published_at).toLocaleString('ru-RU')} · Реакции: {post.reactions_status === 'Unavailable' ? 'нет данных' : Object.entries(post.reactions).map(([emoji, count]) => `${emoji} ${count}`).join(' · ') || '0'}</small></article>)}</div>}
        </article>)}</div>}
    </section>
    <footer>Данные Bot API · История собирается с момента подключения · — означает отсутствие данных</footer>
  </main>;
}
