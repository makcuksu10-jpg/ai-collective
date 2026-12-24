import { useEffect, useState } from 'react';
import { SalesChart } from './SalesChart';
import { useAppStore } from '../../store/useAppStore';
import {
  Package, DollarSign, ShoppingCart, Bot, Activity,
  TrendingUp, AlertTriangle, RefreshCw, Loader2, CheckCircle2
} from 'lucide-react';

interface DashboardData {
  totalSku: number;
  totalCategories: number;
  revenue24h: number;
  revenueChange: number;
  ordersToday: number;
  agentsActive: number;
  agentsTotal: number;
  tasksCompletedToday: number;
  systemHealth: number;
  lastUpdated: string;
}

export function Dashboard() {
  const { agents, fetchAgents } = useAppStore();
  const [stats, setStats] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<string>('');

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/dashboard/stats');
      if (response.ok) {
        const data = await response.json();
        setStats(data);
        setLastUpdate(new Date().toLocaleString('ru-RU'));
      }
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
    fetchAgents();
  }, [fetchAgents]);

  const formatMoney = (value: number) => {
    if (value >= 1000000) return `₽${(value / 1000000).toFixed(1)}M`;
    if (value >= 1000) return `₽${(value / 1000).toFixed(0)}K`;
    return `₽${value}`;
  };

  const activeAgents = agents.filter(a => a.status === 'running').length;
  const totalAgents = agents.length;

  const statCards = stats ? [
    { label: 'SKU в работе', value: stats.totalSku.toLocaleString(), icon: Package, color: 'blue', change: null },
    { label: 'Агенты активны', value: `${activeAgents}/${totalAgents}`, icon: Bot, color: 'amber', change: null },
  ] : [];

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
      {(stats as any)?.error && (
        <div className="rounded-lg border border-red-500/40 bg-red-900/20 p-3 text-sm text-red-300">
          {(stats as any).error}
        </div>
      )}
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Дашборд</h1>
          <p className="text-gray-400 text-sm mt-0.5">Обзор системы ИИ-коллектива • Замок 31</p>
          {lastUpdate && (
            <p className="text-xs text-gray-500 mt-1">Последнее обновление: {lastUpdate}</p>
          )}
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={fetchDashboardData}
            disabled={loading}
            className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-500 transition-colors flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <RefreshCw className="w-4 h-4" />
            )}
            Обновить данные
          </button>
          <div className="flex items-center gap-2 bg-green-500/10 border border-green-500/30 rounded-lg px-3 py-1.5">
            <Activity className="w-4 h-4 text-green-400 animate-pulse" />
            <span className="text-green-400 text-sm font-medium">Система работает</span>
          </div>
        </div>
      </div>

      {/* Stat Cards */}
      {!stats ? (
        <div className="bg-yellow-900/20 border border-yellow-500/30 rounded-xl p-6">
          <div className="flex items-start gap-3">
            <AlertTriangle className="w-6 h-6 text-yellow-400 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-lg font-semibold text-yellow-400 mb-2">Данные не загружены</h3>
              <p className="text-gray-300 mb-4">
                Нажмите "Обновить данные" для загрузки информации из OZON API
              </p>
            </div>
          </div>
        </div>
      ) : (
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
      )}

      {/* Bottom Row: Agents + Live Logs */}
      <SalesChart />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Agent Status */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <h3 className="text-white font-semibold mb-3">Статус агентов</h3>
          {agents.length === 0 ? (
            <div className="text-center py-8">
              <Bot className="w-12 h-12 text-gray-600 mx-auto mb-3" />
              <p className="text-gray-500 text-sm">Агенты не загружены</p>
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

        {/* Quick Actions */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <h3 className="text-white font-semibold mb-3">Быстрые действия</h3>
          <div className="space-y-2">
            <button
              onClick={() => window.location.href = '/agents'}
              className="w-full flex items-center gap-3 p-3 rounded-lg bg-gray-800/50 hover:bg-gray-800 transition-colors text-left"
            >
              <Bot className="w-5 h-5 text-blue-400" />
              <div>
                <p className="text-sm text-white">Управление агентами</p>
                <p className="text-xs text-gray-500">Запуск, настройка, мониторинг</p>
              </div>
            </button>
            <button
              onClick={() => window.location.href = '/products'}
              className="w-full flex items-center gap-3 p-3 rounded-lg bg-gray-800/50 hover:bg-gray-800 transition-colors text-left"
            >
              <Package className="w-5 h-5 text-green-400" />
              <div>
                <p className="text-sm text-white">Товары и юнит-экономика</p>
                <p className="text-xs text-gray-500">Анализ маржинальности</p>
              </div>
            </button>
            <button
              onClick={() => window.location.href = '/reports'}
              className="w-full flex items-center gap-3 p-3 rounded-lg bg-gray-800/50 hover:bg-gray-800 transition-colors text-left"
            >
              <CheckCircle2 className="w-5 h-5 text-purple-400" />
              <div>
                <p className="text-sm text-white">Отчёты</p>
                <p className="text-xs text-gray-500">Аналитика работы агентов</p>
              </div>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
