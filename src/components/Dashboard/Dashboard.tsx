import { useEffect } from 'react';
import { useAppStore } from '../../store/useAppStore';
import {
  Package, DollarSign, ShoppingCart, Bot, Activity,
  TrendingUp, AlertTriangle, Wifi, WifiOff
} from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export function Dashboard() {
  const { stats, agents, logs, loadingStats, loadingAgents, fetchStats, fetchAgents, fetchLogs } = useAppStore();

  useEffect(() => {
    fetchStats();
    fetchAgents();
    fetchLogs();
    
    // Обновление каждые 30 секунд
    const interval = setInterval(() => {
      fetchStats();
      fetchAgents();
      fetchLogs();
    }, 30000);

    return () => clearInterval(interval);
  }, [fetchStats, fetchAgents, fetchLogs]);

  const formatMoney = (value: number) => {
    if (value >= 1000000) return `₽${(value / 1000000).toFixed(1)}M`;
    if (value >= 1000) return `₽${(value / 1000).toFixed(0)}K`;
    return `₽${value}`;
  };

  const activeAgents = agents.filter(a => a.status === 'running').length;
  const totalAgents = agents.length;

  // Если данные ещё не загружены
  if (loadingStats && !stats) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-blue-500/30 border-t-blue-500 rounded-full animate-spin mx-auto mb-4" />
          <p className="text-gray-400">Загрузка данных...</p>
        </div>
      </div>
    );
  }

  // Если нет данных
  if (!stats) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-white">Дашборд</h1>
            <p className="text-gray-400 text-sm mt-0.5">Обзор системы ИИ-коллектива</p>
          </div>
        </div>

        <div className="bg-yellow-900/20 border border-yellow-500/30 rounded-xl p-6">
          <div className="flex items-start gap-3">
            <AlertTriangle className="w-6 h-6 text-yellow-400 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-lg font-semibold text-yellow-400 mb-2">Нет подключения к API</h3>
              <p className="text-gray-300 mb-4">
                Для работы системы необходимо настроить API ключи в разделе "Настройки".
              </p>
              <div className="space-y-2 text-sm text-gray-400">
                <p>• OZON Seller API — для работы с товарами и заказами</p>
                <p>• OZON Performance API — для управления рекламой</p>
                <p>• Google Gemini API — для ИИ-генерации контента</p>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label: 'SKU в работе', value: '—', icon: Package, color: 'gray' },
            { label: 'Выручка (24ч)', value: '—', icon: DollarSign, color: 'gray' },
            { label: 'Заказы сегодня', value: '—', icon: ShoppingCart, color: 'gray' },
            { label: 'Агенты активны', value: `${activeAgents}/${totalAgents}`, icon: Bot, color: 'gray' },
          ].map((card) => {
            const Icon = card.icon;
            return (
              <div key={card.label} className="bg-gray-900 border border-gray-800 rounded-xl p-4 opacity-50">
                <div className="flex items-center justify-between mb-3">
                  <div className="w-10 h-10 rounded-lg bg-gray-800 flex items-center justify-center">
                    <Icon className="w-5 h-5 text-gray-500" />
                  </div>
                </div>
                <p className="text-2xl font-bold text-gray-500">{card.value}</p>
                <p className="text-sm text-gray-600 mt-0.5">{card.label}</p>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  const statCards = [
    { label: 'SKU в работе', value: stats.totalSku.toLocaleString(), icon: Package, color: 'blue', change: null },
    { label: 'Выручка (24ч)', value: formatMoney(stats.revenue24h), icon: DollarSign, color: 'green', change: stats.revenueChange ? `+${stats.revenueChange}%` : null },
    { label: 'Заказы сегодня', value: stats.ordersToday.toString(), icon: ShoppingCart, color: 'purple', change: null },
    { label: 'Агенты активны', value: `${activeAgents}/${totalAgents}`, icon: Bot, color: 'amber', change: null },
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

      {/* Bottom Row: Agents + Live Logs */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Agent Status */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <h3 className="text-white font-semibold mb-3">Статус агентов</h3>
          {agents.length === 0 ? (
            <div className="text-center py-8">
              <Bot className="w-12 h-12 text-gray-600 mx-auto mb-3" />
              <p className="text-gray-500 text-sm">Агенты не загружены</p>
              <p className="text-gray-600 text-xs mt-1">Проверьте подключение к backend</p>
            </div>
          ) : (
            <div className="space-y-2">
              {agents.map((agent) => (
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
          )}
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
          {logs.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-gray-500 text-sm">Логи отсутствуют</p>
              <p className="text-gray-600 text-xs mt-1">Запустите агентов для появления логов</p>
            </div>
          ) : (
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
          )}
        </div>
      </div>
    </div>
  );
}
