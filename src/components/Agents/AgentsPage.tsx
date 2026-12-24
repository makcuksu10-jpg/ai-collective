import { useState, useEffect } from 'react';
import { useAppStore } from '../../store/useAppStore';
import type { Agent, AgentStatus } from '../../types';
import {
  Play, Pause, RotateCcw, Settings, ChevronDown, ChevronUp,
  Brain, FileText, BarChart3, DollarSign, Megaphone, MessageSquare,
  Truck, Search, TrendingUp, Wallet, Zap, Bot,
  Clock, Loader2, AlertCircle
} from 'lucide-react';

const iconMap: Record<string, any> = {
  Brain, FileText, BarChart3, DollarSign, Megaphone,
  MessageSquare, Truck, Search, TrendingUp, Wallet, Zap
};

const statusLabels: Record<AgentStatus, { text: string; color: string }> = {
  running: { text: 'Работает', color: 'text-green-400 bg-green-500/10 border-green-500/30' },
  idle: { text: 'Ожидает', color: 'text-yellow-400 bg-yellow-500/10 border-yellow-500/30' },
  paused: { text: 'Пауза', color: 'text-gray-400 bg-gray-500/10 border-gray-500/30' },
  error: { text: 'Ошибка', color: 'text-red-400 bg-red-500/10 border-red-500/30' },
  starting: { text: 'Запуск...', color: 'text-blue-400 bg-blue-500/10 border-blue-500/30' },
};

function AgentCard({ agent, availableTasks = [], onRunTask }: { 
  agent: Agent; 
  availableTasks?: any[];
  onRunTask?: (agentId: string, taskType: string, description: string) => Promise<void>;
}) {
  const { toggleAgent, logs } = useAppStore();
  const [expanded, setExpanded] = useState(false);
  const [showTasks, setShowTasks] = useState(false);
  const [toggling, setToggling] = useState(false);

  const Icon = iconMap[agent.icon] || Brain;
  const status = statusLabels[agent.status];
  const agentLogs = logs.filter(l => l.agentId === agent.id).slice(0, 8);

  const handleToggle = async () => {
    setToggling(true);
    await toggleAgent(agent.id);
    setToggling(false);
  };

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden hover:border-gray-700 transition-colors">
      {/* Header */}
      <div className="p-4">
        <div className="flex items-start gap-3">
          <div
            className="w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0"
            style={{ backgroundColor: `${agent.color}20` }}
          >
            <Icon className="w-5 h-5" style={{ color: agent.color }} />
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2">
              <h3 className="text-white font-semibold text-sm">{agent.name}</h3>
              <span className={`text-xs px-2 py-0.5 rounded-full border ${status.color}`}>
                {status.text}
              </span>
            </div>
            <p className="text-gray-500 text-xs mt-0.5">{agent.description}</p>
          </div>
          <div className="flex items-center gap-1">
            <button
              onClick={handleToggle}
              disabled={toggling}
              className={`p-1.5 rounded-lg transition-colors disabled:opacity-50 ${
                agent.status === 'running'
                  ? 'bg-yellow-500/10 text-yellow-400 hover:bg-yellow-500/20'
                  : 'bg-green-500/10 text-green-400 hover:bg-green-500/20'
              }`}
              title={agent.status === 'running' ? 'Приостановить' : 'Запустить'}
            >
              {toggling ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : agent.status === 'running' ? (
                <Pause className="w-4 h-4" />
              ) : (
                <Play className="w-4 h-4" />
              )}
            </button>
            {availableTasks.length > 0 && onRunTask && (
              <button
                onClick={() => setShowTasks(!showTasks)}
                className="p-1.5 rounded-lg bg-blue-500/10 text-blue-400 hover:bg-blue-500/20 transition-colors"
                title="Запустить задачу"
              >
                <Zap className="w-4 h-4" />
              </button>
            )}
            <button
              className="p-1.5 rounded-lg bg-gray-800 text-gray-400 hover:bg-gray-700 hover:text-gray-200 transition-colors"
              title="Перезапустить"
            >
              <RotateCcw className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Current Task */}
        {agent.currentTask && (
          <div className="mt-3 bg-gray-800/50 rounded-lg p-2.5">
            <div className="flex items-center gap-2 mb-1.5">
              <Clock className="w-3 h-3 text-blue-400" />
              <span className="text-xs text-blue-400 font-medium">Текущая задача</span>
            </div>
            <p className="text-xs text-gray-300">{agent.currentTask}</p>
            {agent.progress > 0 && (
              <div className="mt-2">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs text-gray-500">Прогресс</span>
                  <span className="text-xs text-gray-400">{agent.progress}%</span>
                </div>
                <div className="w-full bg-gray-700 rounded-full h-1.5">
                  <div
                    className="h-1.5 rounded-full transition-all duration-500"
                    style={{ width: `${agent.progress}%`, backgroundColor: agent.color }}
                  />
                </div>
              </div>
            )}
          </div>
        )}

        {(agent as any).lastResult && (
          <pre className="mt-3 max-h-60 overflow-auto bg-gray-800/50 rounded-lg p-2.5 text-xs text-gray-300 whitespace-pre-wrap">
            {JSON.stringify((agent as any).lastResult, null, 2)}
          </pre>
        )}

        {/* Stats Row */}
        <div className="mt-3 grid grid-cols-3 gap-2">
          <div className="bg-gray-800/50 rounded-lg p-2 text-center">
            <p className="text-sm font-bold text-white">{agent.tasksCompleted}</p>
            <p className="text-xs text-gray-500">Выполнено</p>
          </div>
          <div className="bg-gray-800/50 rounded-lg p-2 text-center">
            <p className="text-sm font-bold text-red-400">{agent.tasksFailed}</p>
            <p className="text-xs text-gray-500">Ошибки</p>
          </div>
          <div className="bg-gray-800/50 rounded-lg p-2 text-center">
            <p className="text-sm font-bold text-purple-400 truncate text-[10px]">{agent.llmModel}</p>
            <p className="text-xs text-gray-500">LLM</p>
          </div>
        </div>
      </div>

      {/* Expandable Logs */}
      <div className="border-t border-gray-800">
        <button
          onClick={() => setExpanded(!expanded)}
          className="w-full flex items-center justify-between px-4 py-2 text-xs text-gray-400 hover:bg-gray-800/50 transition-colors"
        >
          <span>Live-логи ({agentLogs.length})</span>
          {expanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
        </button>
        {expanded && (
          <div className="px-4 pb-3 max-h-40 overflow-y-auto space-y-0.5">
            {agentLogs.map((log) => (
              <div key={log.id} className="flex items-center gap-2 text-xs py-1">
                <span className="text-gray-600 font-mono flex-shrink-0">
                  {new Date(log.timestamp).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                </span>
                <span className={`w-1.5 h-1.5 rounded-full flex-shrink-0 ${
                  log.level === 'success' ? 'bg-green-500' :
                  log.level === 'error' ? 'bg-red-500' :
                  log.level === 'warning' ? 'bg-yellow-500' : 'bg-blue-500'
                }`} />
                <span className={`truncate ${
                  log.level === 'success' ? 'text-green-400/80' :
                  log.level === 'error' ? 'text-red-400/80' :
                  log.level === 'warning' ? 'text-yellow-400/80' : 'text-gray-400/80'
                }`}>
                  {log.message}
                </span>
              </div>
            ))}
            {agentLogs.length === 0 && (
              <p className="text-xs text-gray-600 py-2 text-center">Нет логов</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export function AgentsPage() {
  const { agents, loadingAgents, fetchAgents } = useAppStore();
  const [filter, setFilter] = useState<'all' | AgentStatus>('all');
  const [availableTasks, setAvailableTasks] = useState<Record<string, any[]>>({});

  useEffect(() => {
    fetchAgents();
    fetchAvailableTasks();
    
    // Обновление каждые 10 секунд
    const interval = setInterval(fetchAgents, 10000);
    return () => clearInterval(interval);
  }, [fetchAgents]);

  const fetchAvailableTasks = async () => {
    try {
      const response = await fetch('/api/tasks/available-tasks');
      if (response.ok) {
        const data = await response.json();
        setAvailableTasks(data);
      }
    } catch (error) {
      console.error('Failed to fetch available tasks:', error);
    }
  };

  const runTask = async (agentId: string, taskType: string, description: string) => {
    const params: Record<string, string | number> = {};
    const defaults = availableTasks[agentId]?.find(t => t.type === taskType)?.params || {};
    for (const [key, value] of Object.entries(defaults)) {
      const input = window.prompt(`Параметр ${key}`, String(value));
      if (input === null) return;
      params[key] = typeof value === 'number' ? Number(input) : input;
    }

    try {
      const response = await fetch('/api/tasks/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          agent_id: agentId,
          task_type: taskType,
          description: description,
          params
        })
      });

      if (response.ok) {
        alert(`✅ Задача запущена для агента`);
        fetchAgents(); // Обновляем список агентов
      } else {
        const error = await response.json();
        alert(`❌ Ошибка: ${error.detail || 'Неизвестная ошибка'}`);
      }
    } catch (error) {
      alert(`❌ Ошибка подключения: ${error}`);
    }
  };

  const filteredAgents = filter === 'all'
    ? agents
    : agents.filter(a => a.status === filter);

  const counts = {
    all: agents.length,
    running: agents.filter(a => a.status === 'running').length,
    idle: agents.filter(a => a.status === 'idle').length,
    paused: agents.filter(a => a.status === 'paused').length,
    error: agents.filter(a => a.status === 'error').length,
  };

  if (loadingAgents && agents.length === 0) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-blue-500/30 border-t-blue-500 rounded-full animate-spin mx-auto mb-4" />
          <p className="text-gray-400">Загрузка агентов...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Управление агентами</h1>
          <p className="text-gray-400 text-sm mt-0.5">Мониторинг и контроль ИИ-агентов в реальном времени</p>
        </div>
        <div className="flex items-center gap-2">
          <button className="px-3 py-1.5 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-500 transition-colors flex items-center gap-1.5">
            <Zap className="w-4 h-4" />
            Добавить задачу
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-2 flex-wrap">
        {[
          { key: 'all' as const, label: 'Все', count: counts.all },
          { key: 'running' as const, label: 'Работают', count: counts.running },
          { key: 'idle' as const, label: 'Ожидают', count: counts.idle },
          { key: 'paused' as const, label: 'Пауза', count: counts.paused },
          { key: 'error' as const, label: 'Ошибки', count: counts.error },
        ].map((f) => (
          <button
            key={f.key}
            onClick={() => setFilter(f.key)}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
              filter === f.key
                ? 'bg-blue-600/20 text-blue-400 border border-blue-500/30'
                : 'bg-gray-800 text-gray-400 border border-gray-700 hover:bg-gray-700'
            }`}
          >
            {f.label}
            <span className="ml-1.5 text-xs opacity-70">{f.count}</span>
          </button>
        ))}
      </div>

      {/* Agent Cards Grid */}
      {agents.length === 0 ? (
        <div className="bg-yellow-900/20 border border-yellow-500/30 rounded-xl p-6">
          <div className="flex items-start gap-3">
            <AlertCircle className="w-6 h-6 text-yellow-400 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-lg font-semibold text-yellow-400 mb-2">Агенты не загружены</h3>
              <p className="text-gray-300">
                Убедитесь что backend запущен и API ключи настроены в разделе "Настройки".
              </p>
            </div>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {filteredAgents.map((agent) => (
              <AgentCard 
                key={agent.id} 
                agent={agent} 
                availableTasks={availableTasks[agent.id] || []}
                onRunTask={runTask}
              />
            ))}
          </div>
        </div>
      )}

      {filteredAgents.length === 0 && agents.length > 0 && (
        <div className="text-center py-12">
          <Bot className="w-12 h-12 text-gray-600 mx-auto mb-3" />
          <p className="text-gray-400">Нет агентов с выбранным статусом</p>
        </div>
      )}
    </div>
  );
}
