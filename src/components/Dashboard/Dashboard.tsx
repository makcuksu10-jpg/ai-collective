import { useAppStore } from '../../store/useAppStore';
import {
  Package, DollarSign, ShoppingCart, Bot, Activity,
  TrendingUp, TrendingDown, CheckCircle2, AlertTriangle,
  Clock, ArrowUpRight
} from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';

const salesData = [
  { time: '00:00', sales: 45000, orders: 12 },
  { time: '03:00', sales: 23000, orders: 6 },
  { time: '06:00', sales: 34000, orders: 9 },
  { time: '09:00', sales: 89000, orders: 24 },
  { time: '10:00', sales: 120000, orders: 35 },
  { time: '11:00', sales: 145000, orders: 42 },
  { time: '12:00', sales: 156000, orders: 45 },
  { time: '13:00', sales: 134000, orders: 38 },
  { time: '14:00', sales: 167000, orders: 48 },
  { time: '15:00', sales: 178000, orders: 52 },
  { time: '16:00', sales: 145000, orders: 41 },
  { time: '17:00', sales: 123000, orders: 35 },
];

const agentTasksData = [
  { name: 'Контент', tasks: 45 },
  { name: 'Аналитик', tasks: 32 },
  { name: 'Реклама', tasks: 28 },
  { name: 'Отзывы', tasks: 67 },
  { name: 'SEO', tasks: 23 },
  { name: 'Цены', tasks: 18 },
];

export function Dashboard() {
  const { stats, agents, logs } = useAppStore();

  const formatMoney = (value: number) => {
    if (value >= 1000000) return `₽${(value / 1000000).toFixed(1)}M`;
    if (value >= 1000) return `₽${(value / 1000).toFixed(0)}K`;
    return `₽${value}`;
  };

  const statCards = [
    { label: 'SKU в работе', value: stats.totalSku.toLocaleString(), icon: Package, color: 'blue', change: null },
    { label: 'Выручка (24ч)', value: formatMoney(stats.revenue24h), icon: DollarSign, color: 'green', change: `+${stats.revenueChange}%` },
    { label: 'Заказы сегодня', value: stats.ordersToday.toString(), icon: ShoppingCart, color: 'purple', change: '+8%' },
    { label: 'Агенты активны', value: `${stats.agentsActive}/${stats.agentsTotal}`, icon: Bot, color: 'amber', change: null },
  ];

  const colorMap: Record<string, string> = {
    blue: 'from-blue-500/20 to-blue-600/5 border-blue-500/30 text-blue-400',
    green: 'from-green-500/20 to-green-600/5 border-green-500/30 text-green-400',
    purple: 'from-purple-500/20 to-purple-600/5 border-purple-500/30 text-purple-400',
    amber: 'from-amber-500/20 to-amber-600/5 border-amber-500/30 text-amber-400',
  };

  const iconColorMap: Record<string, string> = {
    blue: 'bg-blue-500/20 text-blue-400',
    green: 'bg-green-500/20 text-green-400',
    purple: 'bg-purple-500/20 text-purple-400',
    amber: 'bg-amber-500/20 text-amber-400',
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Дашборд</h1>
          <p className="text-gray-400 text-sm mt-0.5">Обзор системы ИИ-коллектива • Замок 31</p>
        </div>
        <div className="flex items-center gap-2 bg-green-500/10 border border-green-500/30 rounded-lg px-3 py-1.5">
          <Activity className="w-4 h-4 text-green-400 animate-pulse" />
          <span className="text-green-400 text-sm font-medium">Система работает</span>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className={`bg-gradient-to-br ${colorMap[card.color]} border rounded-xl p-4`}
            >
              <div className="flex items-center justify-between mb-3">
                <div className={`w-10 h-10 rounded-lg ${iconColorMap[card.color]} flex items-center justify-center`}>
                  <Icon className="w-5 h-5" />
                </div>
                {card.change && (
                  <span className="flex items-center gap-0.5 text-xs font-medium text-green-400">
                    <TrendingUp className="w-3 h-3" />
                    {card.change}
                  </span>
                )}
              </div>
              <p className="text-2xl font-bold text-white">{card.value}</p>
              <p className="text-sm text-gray-400 mt-0.5">{card.label}</p>
            </div>
          );
        })}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Sales Chart */}
        <div className="lg:col-span-2 bg-gray-900 border border-gray-800 rounded-xl p-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-white font-semibold">Продажи сегодня</h3>
            <span className="text-xs text-gray-500">Обновлено 2 мин назад</span>
          </div>
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={salesData}>
              <defs>
                <linearGradient id="salesGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1F2937" />
              <XAxis dataKey="time" stroke="#6B7280" fontSize={11} />
              <YAxis stroke="#6B7280" fontSize={11} tickFormatter={(v) => `${v / 1000}K`} />
              <Tooltip
                contentStyle={{ backgroundColor: '#111827', border: '1px solid #374151', borderRadius: '8px' }}
                labelStyle={{ color: '#9CA3AF' }}
                itemStyle={{ color: '#3B82F6' }}
              />
              <Area type="monotone" dataKey="sales" stroke="#3B82F6" fill="url(#salesGradient)" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Agent Tasks Chart */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <h3 className="text-white font-semibold mb-4">Задачи агентов (сегодня)</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={agentTasksData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#1F2937" />
              <XAxis type="number" stroke="#6B7280" fontSize={11} />
              <YAxis dataKey="name" type="category" stroke="#6B7280" fontSize={11} width={70} />
              <Tooltip
                contentStyle={{ backgroundColor: '#111827', border: '1px solid #374151', borderRadius: '8px' }}
              />
              <Bar dataKey="tasks" fill="#8B5CF6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Bottom Row: Agents + Live Logs */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Agent Status */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <h3 className="text-white font-semibold mb-3">Статус агентов</h3>
          <div className="space-y-2">
            {agents.slice(0, 7).map((agent) => (
              <div key={agent.id} className="flex items-center gap-3 p-2 rounded-lg hover:bg-gray-800/50 transition-colors">
                <div className={`w-2.5 h-2.5 rounded-full flex-shrink-0 ${
                  agent.status === 'running' ? 'bg-green-500 animate-pulse' :
                  agent.status === 'idle' ? 'bg-yellow-500' :
                  agent.status === 'paused' ? 'bg-gray-500' :
                  agent.status === 'error' ? 'bg-red-500' : 'bg-blue-500'
                }`} />
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-white truncate">{agent.name}</p>
                  <p className="text-xs text-gray-500 truncate">{agent.currentTask || 'Ожидание задачи...'}</p>
                </div>
                {agent.status === 'running' && agent.progress > 0 && (
                  <div className="w-16 flex-shrink-0">
                    <div className="w-full bg-gray-700 rounded-full h-1.5">
                      <div
                        className="bg-blue-500 h-1.5 rounded-full transition-all duration-500"
                        style={{ width: `${agent.progress}%` }}
                      />
                    </div>
                    <p className="text-xs text-gray-500 text-right mt-0.5">{agent.progress}%</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Live Logs */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-white font-semibold">Live-логи</h3>
            <div className="flex items-center gap-1.5">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              <span className="text-xs text-gray-500">Real-time</span>
            </div>
          </div>
          <div className="space-y-1 max-h-[280px] overflow-y-auto scrollbar-thin">
            {logs.slice(0, 15).map((log) => (
              <div key={log.id} className="flex items-start gap-2 py-1.5 px-2 rounded hover:bg-gray-800/50 text-xs">
                <span className="text-gray-600 flex-shrink-0 font-mono">
                  {new Date(log.timestamp).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                </span>
                <span className={`flex-shrink-0 w-1.5 h-1.5 rounded-full mt-1.5 ${
                  log.level === 'success' ? 'bg-green-500' :
                  log.level === 'error' ? 'bg-red-500' :
                  log.level === 'warning' ? 'bg-yellow-500' : 'bg-blue-500'
                }`} />
                <span className={`truncate ${
                  log.level === 'success' ? 'text-green-400' :
                  log.level === 'error' ? 'text-red-400' :
                  log.level === 'warning' ? 'text-yellow-400' : 'text-gray-400'
                }`}>
                  {log.message}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
