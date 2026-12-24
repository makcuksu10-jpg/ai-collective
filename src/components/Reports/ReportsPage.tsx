import { useState, useEffect } from 'react';
import { useAppStore } from '../../store/useAppStore';
import {
  FileText, BarChart3, DollarSign, Megaphone, MessageSquare,
  TrendingUp, Wallet, Download, Calendar,
  ArrowUpRight, ArrowDownRight, Brain, AlertCircle
} from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

type ReportTab = 'content' | 'analytics' | 'pricing' | 'advertising' | 'reviews' | 'seo' | 'finance' | 'all';

export function ReportsPage() {
  const { agents } = useAppStore();
  const [activeTab, setActiveTab] = useState<ReportTab>('all');

  const tabs = [
    { id: 'all' as ReportTab, label: 'Сводка', icon: BarChart3 },
    { id: 'content' as ReportTab, label: 'Контент', icon: FileText },
    { id: 'analytics' as ReportTab, label: 'Аналитика', icon: BarChart3 },
    { id: 'pricing' as ReportTab, label: 'Цены', icon: DollarSign },
    { id: 'advertising' as ReportTab, label: 'Реклама', icon: Megaphone },
    { id: 'reviews' as ReportTab, label: 'Отзывы', icon: MessageSquare },
    { id: 'seo' as ReportTab, label: 'SEO', icon: TrendingUp },
    { id: 'finance' as ReportTab, label: 'Финансы', icon: Wallet },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Отчёты</h1>
          <p className="text-gray-400 text-sm mt-0.5">Аналитика работы ИИ-агентов</p>
        </div>
        <div className="flex items-center gap-2">
          <button className="px-3 py-1.5 bg-gray-800 border border-gray-700 text-gray-300 text-sm rounded-lg hover:bg-gray-700 transition-colors flex items-center gap-1.5">
            <Calendar className="w-4 h-4" />
            Неделя
          </button>
          <button className="px-3 py-1.5 bg-gray-800 border border-gray-700 text-gray-300 text-sm rounded-lg hover:bg-gray-700 transition-colors flex items-center gap-1.5">
            <Download className="w-4 h-4" />
            Экспорт
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-1 overflow-x-auto pb-1">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
                activeTab === tab.id
                  ? 'bg-blue-600/20 text-blue-400 border border-blue-500/30'
                  : 'text-gray-400 hover:bg-gray-800 hover:text-gray-200'
              }`}
            >
              <Icon className="w-4 h-4" />
              {tab.label}
            </button>
          );
        })}
      </div>

      {/* Report Content */}
      {agents.length === 0 ? (
        <div className="bg-yellow-900/20 border border-yellow-500/30 rounded-xl p-6">
          <div className="flex items-start gap-3">
            <AlertCircle className="w-6 h-6 text-yellow-400 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-lg font-semibold text-yellow-400 mb-2">Нет данных для отчётов</h3>
              <p className="text-gray-300 mb-4">
                Для генерации отчётов необходимо:
              </p>
              <ul className="space-y-2 text-sm text-gray-400">
                <li>• Настроить API ключи в разделе "Настройки"</li>
                <li>• Запустить агентов в разделе "Агенты"</li>
                <li>• Дождаться выполнения задач</li>
              </ul>
            </div>
          </div>
        </div>
      ) : (
        <AllAgentsSummary agents={agents} />
      )}
    </div>
  );
}

function AllAgentsSummary({ agents }: { agents: any[] }) {
  const totalTasks = agents.reduce((s, a) => s + a.tasksCompleted, 0);
  const totalErrors = agents.reduce((s, a) => s + a.tasksFailed, 0);
  const activeAgents = agents.filter(a => a.status === 'running').length;

  return (
    <div className="space-y-4">
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
        <h2 className="text-lg font-semibold text-white">Сводный отчёт — Все агенты</h2>
        <p className="text-gray-500 text-sm mt-0.5">Данные в реальном времени</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Summary Stats */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <h3 className="text-white font-semibold mb-4">Общая статистика</h3>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-2 bg-gray-800/50 rounded-lg">
              <span className="text-gray-400 text-sm">Всего задач выполнено</span>
              <span className="text-white font-bold">{totalTasks}</span>
            </div>
            <div className="flex items-center justify-between p-2 bg-gray-800/50 rounded-lg">
              <span className="text-gray-400 text-sm">Всего ошибок</span>
              <span className="text-red-400 font-bold">{totalErrors}</span>
            </div>
            <div className="flex items-center justify-between p-2 bg-gray-800/50 rounded-lg">
              <span className="text-gray-400 text-sm">Агентов активно</span>
              <span className="text-green-400 font-bold">{activeAgents}/{agents.length}</span>
            </div>
            <div className="flex items-center justify-between p-2 bg-gray-800/50 rounded-lg">
              <span className="text-gray-400 text-sm">Uptime системы</span>
              <span className="text-blue-400 font-bold">—</span>
            </div>
          </div>
        </div>

        {/* Agent breakdown */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <h3 className="text-white font-semibold mb-4">Детализация по агентам</h3>
          <div className="space-y-2">
            {agents.map((agent) => {
              const maxTasks = Math.max(...agents.map(a => a.tasksCompleted), 1);
              const percentage = (agent.tasksCompleted / maxTasks) * 100;
              
              return (
                <div key={agent.id} className="flex items-center gap-3 p-2 rounded-lg hover:bg-gray-800/50 transition-colors">
                  <div className="w-3 h-3 rounded-full flex-shrink-0" style={{ backgroundColor: agent.color }} />
                  <span className="text-sm text-white flex-1">{agent.name}</span>
                  <span className="text-sm text-gray-400">{agent.tasksCompleted} задач</span>
                  <span className="text-xs text-red-400">{agent.tasksFailed} ошибок</span>
                  <div className="w-24 bg-gray-700 rounded-full h-1.5">
                    <div
                      className="h-1.5 rounded-full"
                      style={{
                        width: `${percentage}%`,
                        backgroundColor: agent.color
                      }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
