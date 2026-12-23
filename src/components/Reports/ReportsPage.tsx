import { useState } from 'react';
import { useAppStore } from '../../store/useAppStore';
import type { AgentType } from '../../types';
import {
  FileText, BarChart3, DollarSign, Megaphone, MessageSquare,
  Truck, Search, TrendingUp, Wallet, Download, Calendar,
  ArrowUpRight, ArrowDownRight, Brain
} from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const agentIcons: Record<string, any> = {
  content: FileText, analytics: BarChart3, pricing: DollarSign,
  advertising: Megaphone, reviews: MessageSquare, logistics: Truck,
  competitor: Search, seo: TrendingUp, finance: Wallet, orchestrator: Brain,
};

const agentColors: Record<string, string> = {
  content: '#3B82F6', analytics: '#10B981', pricing: '#F59E0B',
  advertising: '#EF4444', reviews: '#06B6D4', logistics: '#84CC16',
  competitor: '#F97316', seo: '#A855F7', finance: '#EC4899', orchestrator: '#8B5CF6',
};

// Mock report data
const reportData = {
  content: {
    title: 'Content Agent — Отчёт за неделю',
    metrics: [
      { label: 'Создано карточек', value: 156, change: 23, unit: 'шт' },
      { label: 'Обновлено описаний', value: 89, change: 12, unit: 'шт' },
      { label: 'Сгенерировано картинок', value: 34, change: -5, unit: 'шт' },
      { label: 'SEO-оптимизаций', value: 201, change: 45, unit: 'шт' },
      { label: 'A/B тестов запущено', value: 8, change: 3, unit: 'шт' },
      { label: 'Среднее время задачи', value: '4.2', change: -15, unit: 'сек' },
    ],
    activityData: [
      { day: 'Пн', tasks: 22 }, { day: 'Вт', tasks: 28 }, { day: 'Ср', tasks: 19 },
      { day: 'Чт', tasks: 35 }, { day: 'Пт', tasks: 31 }, { day: 'Сб', tasks: 12 }, { day: 'Вс', tasks: 9 },
    ],
  },
  analytics: {
    title: 'Analytics Agent — Отчёт за неделю',
    metrics: [
      { label: 'Анализов проведено', value: 67, change: 8, unit: 'шт' },
      { label: 'ABC-анализов', value: 12, change: 4, unit: 'шт' },
      { label: 'Прогнозов спроса', value: 45, change: 15, unit: 'шт' },
      { label: 'Трендов выявлено', value: 8, change: 3, unit: 'шт' },
      { label: 'Точность прогнозов', value: '87', change: 2, unit: '%' },
      { label: 'Отчётов сгенерировано', value: 23, change: 7, unit: 'шт' },
    ],
    activityData: [
      { day: 'Пн', tasks: 12 }, { day: 'Вт', tasks: 8 }, { day: 'Ср', tasks: 15 },
      { day: 'Чт', tasks: 10 }, { day: 'Пт', tasks: 9 }, { day: 'Сб', tasks: 6 }, { day: 'Вс', tasks: 7 },
    ],
  },
};

type ReportTab = 'content' | 'analytics' | 'pricing' | 'advertising' | 'reviews' | 'seo' | 'finance' | 'all';

export function ReportsPage() {
  const { agents } = useAppStore();
  const [activeTab, setActiveTab] = useState<ReportTab>('content');

  const tabs = [
    { id: 'content' as ReportTab, label: 'Контент', icon: FileText },
    { id: 'analytics' as ReportTab, label: 'Аналитика', icon: BarChart3 },
    { id: 'pricing' as ReportTab, label: 'Цены', icon: DollarSign },
    { id: 'advertising' as ReportTab, label: 'Реклама', icon: Megaphone },
    { id: 'reviews' as ReportTab, label: 'Отзывы', icon: MessageSquare },
    { id: 'seo' as ReportTab, label: 'SEO', icon: TrendingUp },
    { id: 'finance' as ReportTab, label: 'Финансы', icon: Wallet },
    { id: 'all' as ReportTab, label: 'Сводка', icon: BarChart3 },
  ];

  const currentReport = reportData[activeTab as keyof typeof reportData] || reportData.content;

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
      {activeTab === 'all' ? (
        <AllAgentsSummary agents={agents} />
      ) : (
        <div className="space-y-4">
          {/* Report Title */}
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
            <h2 className="text-lg font-semibold text-white">{currentReport.title}</h2>
            <p className="text-gray-500 text-sm mt-0.5">Период: 17–23 июня 2025</p>
          </div>

          {/* Metrics Grid */}
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
            {currentReport.metrics.map((metric) => (
              <div key={metric.label} className="bg-gray-900 border border-gray-800 rounded-xl p-3">
                <p className="text-xs text-gray-500 mb-1">{metric.label}</p>
                <p className="text-xl font-bold text-white">
                  {metric.value}
                  {metric.unit && <span className="text-xs text-gray-500 ml-0.5">{metric.unit}</span>}
                </p>
                {metric.change !== undefined && (
                  <div className={`flex items-center gap-0.5 mt-1 text-xs ${
                    metric.change >= 0 ? 'text-green-400' : 'text-red-400'
                  }`}>
                    {metric.change >= 0 ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                    {Math.abs(metric.change)}%
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Activity Chart */}
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
            <h3 className="text-white font-semibold mb-4">Активность по дням</h3>
            <ResponsiveContainer width="100%" height={200}>
              <AreaChart data={currentReport.activityData}>
                <defs>
                  <linearGradient id="reportGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={agentColors[activeTab] || '#3B82F6'} stopOpacity={0.3} />
                    <stop offset="95%" stopColor={agentColors[activeTab] || '#3B82F6'} stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1F2937" />
                <XAxis dataKey="day" stroke="#6B7280" fontSize={11} />
                <YAxis stroke="#6B7280" fontSize={11} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#111827', border: '1px solid #374151', borderRadius: '8px' }}
                />
                <Area
                  type="monotone"
                  dataKey="tasks"
                  stroke={agentColors[activeTab] || '#3B82F6'}
                  fill="url(#reportGradient)"
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          {/* Export buttons */}
          <div className="flex items-center gap-3">
            <button className="px-4 py-2 bg-red-600/20 border border-red-500/30 text-red-400 rounded-lg text-sm hover:bg-red-600/30 transition-colors flex items-center gap-2">
              <Download className="w-4 h-4" />
              Экспорт PDF
            </button>
            <button className="px-4 py-2 bg-green-600/20 border border-green-500/30 text-green-400 rounded-lg text-sm hover:bg-green-600/30 transition-colors flex items-center gap-2">
              <Download className="w-4 h-4" />
              Экспорт Excel
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function AllAgentsSummary({ agents }: { agents: any[] }) {
  const pieData = agents.map(a => ({
    name: a.name,
    value: a.tasksCompleted,
    color: a.color,
  }));

  return (
    <div className="space-y-4">
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
        <h2 className="text-lg font-semibold text-white">Сводный отчёт — Все агенты</h2>
        <p className="text-gray-500 text-sm mt-0.5">Период: 17–23 июня 2025</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Summary Stats */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <h3 className="text-white font-semibold mb-4">Общая статистика</h3>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-2 bg-gray-800/50 rounded-lg">
              <span className="text-gray-400 text-sm">Всего задач выполнено</span>
              <span className="text-white font-bold">{agents.reduce((s, a) => s + a.tasksCompleted, 0)}</span>
            </div>
            <div className="flex items-center justify-between p-2 bg-gray-800/50 rounded-lg">
              <span className="text-gray-400 text-sm">Всего ошибок</span>
              <span className="text-red-400 font-bold">{agents.reduce((s, a) => s + a.tasksFailed, 0)}</span>
            </div>
            <div className="flex items-center justify-between p-2 bg-gray-800/50 rounded-lg">
              <span className="text-gray-400 text-sm">Агентов активно</span>
              <span className="text-green-400 font-bold">{agents.filter(a => a.status === 'running').length}/{agents.length}</span>
            </div>
            <div className="flex items-center justify-between p-2 bg-gray-800/50 rounded-lg">
              <span className="text-gray-400 text-sm">Uptime системы</span>
              <span className="text-blue-400 font-bold">98.2%</span>
            </div>
          </div>
        </div>

        {/* Pie Chart */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
          <h3 className="text-white font-semibold mb-4">Распределение задач</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={80}
                dataKey="value"
              >
                {pieData.map((entry, index) => (
                  <Cell key={index} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{ backgroundColor: '#111827', border: '1px solid #374151', borderRadius: '8px' }}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Agent breakdown */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
        <h3 className="text-white font-semibold mb-4">Детализация по агентам</h3>
        <div className="space-y-2">
          {agents.map((agent) => (
            <div key={agent.id} className="flex items-center gap-3 p-2 rounded-lg hover:bg-gray-800/50 transition-colors">
              <div className="w-3 h-3 rounded-full flex-shrink-0" style={{ backgroundColor: agent.color }} />
              <span className="text-sm text-white flex-1">{agent.name}</span>
              <span className="text-sm text-gray-400">{agent.tasksCompleted} задач</span>
              <span className="text-xs text-red-400">{agent.tasksFailed} ошибок</span>
              <div className="w-24 bg-gray-700 rounded-full h-1.5">
                <div
                  className="h-1.5 rounded-full"
                  style={{
                    width: `${(agent.tasksCompleted / Math.max(...agents.map(a => a.tasksCompleted))) * 100}%`,
                    backgroundColor: agent.color
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
