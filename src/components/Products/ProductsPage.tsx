import { useEffect, useState } from 'react';

const money = (v: number | null | undefined) => v == null ? '—' : v.toLocaleString('ru-RU', { maximumFractionDigits: 0 });
const HEAD = ['Артикул', 'Название', 'Цена', 'В акции', 'Комиссия', 'Объём, л', 'Логистика', 'Прочее', 'Итого МП', 'Себест.', 'Налог', 'Прибыль', 'Маржа %', 'Остаток FBS / FBO'];
const button = 'px-4 py-2 rounded-lg text-sm text-white cursor-pointer';

export function ProductsPage() {
  const [products, setProducts] = useState<any[]>([]);
  const [messages, setMessages] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState('');
  const [scheme, setScheme] = useState<'fbs' | 'fbo'>('fbs');
  const [limit, setLimit] = useState(200);

  const load = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/products/');
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail);
      if (!data.warnings) throw new Error('Запущена старая версия серверной части. Полностью перезапустите программу.');
      setProducts(data.products);
      setMessages(data.warnings);
    } catch (e: any) {
      setMessages([e.message]);
    }
    setLoading(false);
  };
  useEffect(() => { load(); }, []);

  const upload = async (file?: File) => {
    if (!file) return;
    const body = new FormData();
    body.append('file', file);
    const response = await fetch('/api/products/upload', { method: 'POST', body });
    const data = await response.json();
    if (!response.ok) return setMessages([data.detail]);
    alert(`Загружено: себестоимость ${data.costs}, тарифы ${data.tariffs}, логистика ${data.logistics}`);
    load();
  };

  const query = search.toLowerCase();
  const found = products.filter(p => `${p.offer_id} ${p.name}`.toLowerCase().includes(query));

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <h1 className="text-2xl font-bold text-white mr-auto">Товары и юнит-экономика</h1>
        <select value={scheme} onChange={e => setScheme(e.target.value as 'fbs' | 'fbo')} className="bg-gray-800 text-white rounded-lg px-3 py-2 text-sm">
          <option value="fbs">FBS</option>
          <option value="fbo">FBO</option>
        </select>
        <a href="/api/products/template" download className={`${button} bg-gray-700`}>Скачать шаблон</a>
        <label className={`${button} bg-green-600`}>
          Загрузить Excel
          <input type="file" accept=".xlsx" className="hidden" onChange={e => { upload(e.target.files?.[0]); e.target.value = ''; }} />
        </label>
        <button onClick={load} disabled={loading} className={`${button} bg-blue-600 disabled:opacity-50`}>
          {loading ? 'Загрузка…' : 'Обновить'}
        </button>
      </div>
      {messages.map(m => <p key={m} className="rounded-lg border border-yellow-500/40 p-3 text-sm text-yellow-300">{m}</p>)}
      <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Поиск по названию или артикулу…"
        className="w-full bg-gray-900 border border-gray-800 rounded-lg px-4 py-2 text-white" />
      <div className="overflow-auto max-h-[70vh] bg-gray-900 border border-gray-800 rounded-xl">
        <table className="w-full text-sm text-gray-300 whitespace-nowrap">
          <thead className="sticky top-0 bg-gray-800">
            <tr>{HEAD.map(h => <th key={h} className="px-3 py-2 text-left">{h}</th>)}</tr>
          </thead>
          <tbody className="divide-y divide-gray-800">
            {found.slice(0, limit).map(p => {
              const c = p[scheme];
              const color = c.profit == null ? '' : c.profit >= 0 ? 'text-green-400' : 'text-red-400';
              return (
                <tr key={p.offer_id}>
                  <td className="px-3 py-2 text-white">{p.offer_id}</td>
                  <td className="px-3 py-2 max-w-xs truncate" title={p.name}>{p.name}</td>
                  <td className="px-3 py-2">{money(p.price)}</td>
                  <td className="px-3 py-2" title={p.action}>{money(p.action_price)}</td>
                  <td className="px-3 py-2">{money(c.commission)} ({c.percent}%){c.estimated && ' *'}</td>
                  <td className="px-3 py-2">{p.volume || '—'}</td>
                  <td className="px-3 py-2">{money(c.logistics)}</td>
                  <td className="px-3 py-2">{money(c.other)}</td>
                  <td className="px-3 py-2">{money(c.expenses)}</td>
                  <td className="px-3 py-2">{money(p.cost)}</td>
                  <td className="px-3 py-2">{money(c.tax)}</td>
                  <td className={`px-3 py-2 ${color}`}>{money(c.profit)}</td>
                  <td className={`px-3 py-2 ${color}`}>{c.margin == null ? '—' : `${c.margin}%`}</td>
                  <td className="px-3 py-2">{p.stock.fbs || 0} / {p.stock.fbo || 0}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-gray-500">
        Показано {Math.min(limit, found.length)} из {found.length}. * — Ozon не вернул комиссию, взято значение по умолчанию или из листа «Тарифы».
        {found.length > limit && <button onClick={() => setLimit(limit + 200)} className="ml-3 text-blue-400">Показать ещё</button>}
      </p>
    </div>
  );
}
