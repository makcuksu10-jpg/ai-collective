import { useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';

type Day = { date: string; revenue: number; orders: number };
const moscowDate = (daysAgo: number) =>
  new Date(Date.now() + 3 * 3600e3 - daysAgo * 86400e3).toISOString().slice(0, 10);
const input = 'bg-gray-800 border border-gray-700 rounded-lg px-2 py-1 text-sm text-white [color-scheme:dark]';

export function SalesChart() {
  const [from, setFrom] = useState(moscowDate(6));
  const [to, setTo] = useState(moscowDate(0));
  const [days, setDays] = useState<Day[]>([]);
  const [status, setStatus] = useState('');

  useEffect(() => {
    let cancelled = false;
    setDays([]);
    if (!from || !to || from > to) { setStatus('Проверьте даты'); return; }
    setStatus('Загрузка… Ozon отвечает не чаще раза в минуту');
    fetch(`/api/dashboard/sales?date_from=${from}&date_to=${to}`)
      .then(async (r) => {
        const data = await r.json();
        if (!r.ok) throw new Error(data.detail);
        if (!cancelled) { setDays(data.days); setStatus(data.days.length ? '' : 'Нет данных'); }
      })
      .catch((e) => { if (!cancelled) setStatus(`Ошибка: ${e.message}`); });
    return () => { cancelled = true; };
  }, [from, to]);

  const orders = days.reduce((s, d) => s + d.orders, 0);
  const revenue = days.reduce((s, d) => s + d.revenue, 0);

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
        <h3 className="text-white font-semibold">Заказы по дням</h3>
        <div className="flex items-center gap-2">
          <input type="date" className={input} value={from} onChange={(e) => setFrom(e.target.value)} />
          <input type="date" className={input} value={to} onChange={(e) => setTo(e.target.value)} />
        </div>
      </div>
      {status ? <p className="text-sm text-gray-400 py-10 text-center">{status}</p> : (
        <>
          <p className="text-sm text-gray-300 mb-2">
            За период: {orders.toLocaleString('ru-RU')} шт. на {Math.round(revenue).toLocaleString('ru-RU')} ₽
          </p>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={days}>
              <CartesianGrid stroke="#1f2937" vertical={false} />
              <XAxis dataKey="date" stroke="#6b7280" fontSize={12} />
              <YAxis yAxisId="qty" stroke="#8b5cf6" fontSize={12} allowDecimals={false} />
              <YAxis yAxisId="rub" orientation="right" stroke="#22c55e" fontSize={12} width={80}
                tickFormatter={(v) => `${Math.round(v / 1000)} тыс ₽`} />
              <Tooltip contentStyle={{ background: '#111827', border: '1px solid #374151' }} cursor={{ fill: '#1f2937' }}
                formatter={(v: number) => v.toLocaleString('ru-RU', { maximumFractionDigits: 0 })} />
              <Legend />
              <Bar yAxisId="qty" dataKey="orders" name="Заказано, шт." fill="#8b5cf6" />
              <Bar yAxisId="rub" dataKey="revenue" name="Заказано, ₽" fill="#22c55e" />
            </BarChart>
          </ResponsiveContainer>
        </>
      )}
    </div>
  );
}
