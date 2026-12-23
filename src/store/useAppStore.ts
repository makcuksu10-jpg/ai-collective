import { create } from 'zustand';
import type { Agent, AgentLog, AgentTask, DashboardStats, SystemEvent, AgentStatus } from '../types';

// ============================================
// Mock данные для демо (заменятся на API)
// ============================================

const MOCK_AGENTS: Agent[] = [
  {
    id: 'orch-1',
    type: 'orchestrator',
    name: 'Оркестратор',
    description: 'Координирует работу всех агентов, распределяет задачи',
    status: 'running',
    icon: 'Brain',
    color: '#8B5CF6',
    currentTask: 'Мониторинг системы',
    progress: 100,
    tasksCompleted: 1247,
    tasksFailed: 3,
    lastActive: new Date().toISOString(),
    llmModel: 'Gemini Pro',
    config: { enabled: true, schedule: 'always', maxConcurrent: 1, priority: 10, autoRestart: true, parameters: {} }
  },
  {
    id: 'content-1',
    type: 'content',
    name: 'Контент-агент',
    description: 'Генерация карточек, SEO, описания, картинки',
    status: 'running',
    icon: 'FileText',
    color: '#3B82F6',
    currentTask: 'SEO-оптимизация 15 карточек (Категория: Электроника)',
    progress: 67,
    tasksCompleted: 342,
    tasksFailed: 8,
    lastActive: new Date().toISOString(),
    llmModel: 'Gemini Pro',
    config: { enabled: true, schedule: '09:00-22:00', maxConcurrent: 2, priority: 8, autoRestart: true, parameters: { batchSize: 10 } }
  },
  {
    id: 'analytics-1',
    type: 'analytics',
    name: 'Аналитик',
    description: 'Мониторинг продаж, ABC/XYZ анализ, тренды',
    status: 'running',
    icon: 'BarChart3',
    color: '#10B981',
    currentTask: 'ABC-анализ категории "Дом и сад"',
    progress: 45,
    tasksCompleted: 567,
    tasksFailed: 2,
    lastActive: new Date().toISOString(),
    llmModel: 'Gemini Flash',
    config: { enabled: true, schedule: 'always', maxConcurrent: 1, priority: 7, autoRestart: true, parameters: {} }
  },
  {
    id: 'pricing-1',
    type: 'pricing',
    name: 'Ценообразование',
    description: 'Динамические цены, мониторинг конкурентов',
    status: 'idle',
    icon: 'DollarSign',
    color: '#F59E0B',
    currentTask: null,
    progress: 0,
    tasksCompleted: 891,
    tasksFailed: 12,
    lastActive: new Date(Date.now() - 300000).toISOString(),
    llmModel: 'Gemini Pro',
    config: { enabled: true, schedule: '08:00-23:00', maxConcurrent: 1, priority: 9, autoRestart: true, parameters: { minMargin: 15 } }
  },
  {
    id: 'advertising-1',
    type: 'advertising',
    name: 'Реклама',
    description: 'Управление рекламными кампаниями через OZON Performance API',
    status: 'running',
    icon: 'Megaphone',
    color: '#EF4444',
    currentTask: 'Оптимизация ставок — кампания "Весенняя распродажа"',
    progress: 82,
    tasksCompleted: 234,
    tasksFailed: 5,
    lastActive: new Date().toISOString(),
    llmModel: 'Gemini Flash',
    config: { enabled: true, schedule: 'always', maxConcurrent: 1, priority: 8, autoRestart: true, parameters: { dailyBudget: 50000 } }
  },
  {
    id: 'reviews-1',
    type: 'reviews',
    name: 'Отзывы и вопросы',
    description: 'Автоответы, мониторинг рейтинга',
    status: 'running',
    icon: 'MessageSquare',
    color: '#06B6D4',
    currentTask: 'Обработка 8 новых вопросов',
    progress: 38,
    tasksCompleted: 1523,
    tasksFailed: 1,
    lastActive: new Date().toISOString(),
    llmModel: 'Gemini Flash',
    config: { enabled: true, schedule: 'always', maxConcurrent: 2, priority: 9, autoRestart: true, parameters: { responseTime: 300 } }
  },
  {
    id: 'logistics-1',
    type: 'logistics',
    name: 'Логистика',
    description: 'Остатки, поставки, прогнозирование',
    status: 'idle',
    icon: 'Truck',
    color: '#84CC16',
    currentTask: null,
    progress: 0,
    tasksCompleted: 445,
    tasksFailed: 4,
    lastActive: new Date(Date.now() - 600000).toISOString(),
    llmModel: 'Gemini Pro',
    config: { enabled: true, schedule: '06:00-22:00', maxConcurrent: 1, priority: 7, autoRestart: true, parameters: { reorderPoint: 50 } }
  },
  {
    id: 'competitor-1',
    type: 'competitor',
    name: 'Конкуренты',
    description: 'Мониторинг конкурентов, бенчмаркинг',
    status: 'paused',
    icon: 'Search',
    color: '#F97316',
    currentTask: null,
    progress: 0,
    tasksCompleted: 178,
    tasksFailed: 15,
    lastActive: new Date(Date.now() - 3600000).toISOString(),
    llmModel: 'Gemini Pro',
    config: { enabled: false, schedule: '02:00-06:00', maxConcurrent: 1, priority: 5, autoRestart: false, parameters: {} }
  },
  {
    id: 'seo-1',
    type: 'seo',
    name: 'SEO и позиции',
    description: 'Отслеживание позиций, ключевые слова',
    status: 'running',
    icon: 'TrendingUp',
    color: '#A855F7',
    currentTask: 'Мониторинг позиций — ТОП-50 запросов',
    progress: 55,
    tasksCompleted: 289,
    tasksFailed: 7,
    lastActive: new Date().toISOString(),
    llmModel: 'Gemini Flash',
    config: { enabled: true, schedule: 'every 4h', maxConcurrent: 1, priority: 6, autoRestart: true, parameters: {} }
  },
  {
    id: 'finance-1',
    type: 'finance',
    name: 'Финансы',
    description: 'P&L, юнит-экономика, отчёты',
    status: 'idle',
    icon: 'Wallet',
    color: '#EC4899',
    currentTask: null,
    progress: 0,
    tasksCompleted: 156,
    tasksFailed: 0,
    lastActive: new Date(Date.now() - 1800000).toISOString(),
    llmModel: 'Gemini Pro',
    config: { enabled: true, schedule: '06:00, 12:00, 18:00', maxConcurrent: 1, priority: 6, autoRestart: true, parameters: {} }
  }
];

const generateMockLogs = (): AgentLog[] => {
  const messages = [
    { level: 'info' as const, msg: 'Начинаю анализ поисковых запросов...' },
    { level: 'success' as const, msg: '✓ Найдено 47 релевантных ключевых фраз' },
    { level: 'info' as const, msg: 'Генерирую SEO-описание для SKU-1234...' },
    { level: 'success' as const, msg: '✓ Описание создано (847 символов, 12 ключей)' },
    { level: 'info' as const, msg: 'Обновляю карточку SKU-1234 через API...' },
    { level: 'success' as const, msg: '✓ Карточка обновлена успешно' },
    { level: 'warning' as const, msg: 'Rate limit OZON API — пауза 2 сек...' },
    { level: 'info' as const, msg: 'Обрабатываю вопрос #89012 от покупателя...' },
    { level: 'success' as const, msg: '✓ Ответ отправлен (время: 4.2 сек)' },
    { level: 'info' as const, msg: 'Анализирую цены конкурентов в категории...' },
    { level: 'info' as const, msg: 'Загружаю страницу выдачи OZON...' },
    { level: 'success' as const, msg: '✓ Спарсено 24 позиции конкурентов' },
    { level: 'warning' as const, msg: 'Капча обнаружена — переключаю стратегию...' },
    { level: 'success' as const, msg: '✓ Капча пройдена, продолжаю' },
    { level: 'error' as const, msg: '✗ Ошибка API: timeout. Повтор через 5 сек...' },
    { level: 'success' as const, msg: '✓ Повтор успешен, данные получены' },
    { level: 'info' as const, msg: 'Рассчитываю юнит-экономику для SKU-5678...' },
    { level: 'success' as const, msg: '✓ Маржинальность: 23.4% (в пределах нормы)' },
    { level: 'info' as const, msg: 'Запускаю A/B тест для заголовков...' },
    { level: 'success' as const, msg: '✓ A/B тест запущен: вариант A vs B (50/50)' },
  ];

  const agentTypes = ['content', 'analytics', 'pricing', 'reviews', 'seo', 'finance', 'advertising', 'competitor'] as const;
  const logs: AgentLog[] = [];
  const now = Date.now();

  for (let i = 0; i < 50; i++) {
    const msg = messages[Math.floor(Math.random() * messages.length)];
    const agentType = agentTypes[Math.floor(Math.random() * agentTypes.length)];
    logs.push({
      id: `log-${i}`,
      agentId: `${agentType}-1`,
      agentType,
      timestamp: new Date(now - i * 3000 - Math.random() * 5000).toISOString(),
      level: msg.level,
      message: msg.msg,
    });
  }

  return logs.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
};

const MOCK_STATS: DashboardStats = {
  totalSku: 2147,
  totalCategories: 72,
  revenue24h: 1247830,
  revenueChange: 12.4,
  ordersToday: 342,
  agentsActive: 7,
  agentsTotal: 10,
  tasksCompletedToday: 156,
  systemHealth: 98.2,
};

// ============================================
// Store
// ============================================

interface AppStore {
  // Auth
  isAuthenticated: boolean;
  user: { name: string; role: string } | null;
  login: (username: string, password: string) => boolean;
  logout: () => void;

  // Agents
  agents: Agent[];
  updateAgentStatus: (agentId: string, status: AgentStatus) => void;
  toggleAgent: (agentId: string) => void;
  updateAgentProgress: (agentId: string, progress: number) => void;

  // Logs
  logs: AgentLog[];
  addLog: (log: AgentLog) => void;

  // Stats
  stats: DashboardStats;

  // Events
  events: SystemEvent[];
  addEvent: (event: SystemEvent) => void;

  // UI
  selectedAgentId: string | null;
  setSelectedAgent: (id: string | null) => void;
  sidebarCollapsed: boolean;
  toggleSidebar: () => void;
}

export const useAppStore = create<AppStore>((set, get) => ({
  // Auth
  isAuthenticated: false,
  user: null,
  login: (username: string, password: string) => {
    if (username === 'admin' && password === 'ozon2024') {
      set({ isAuthenticated: true, user: { name: 'Администратор', role: 'admin' } });
      return true;
    }
    return false;
  },
  logout: () => set({ isAuthenticated: false, user: null }),

  // Agents
  agents: MOCK_AGENTS,
  updateAgentStatus: (agentId, status) =>
    set((state) => ({
      agents: state.agents.map((a) =>
        a.id === agentId ? { ...a, status, lastActive: new Date().toISOString() } : a
      ),
    })),
  toggleAgent: (agentId) =>
    set((state) => ({
      agents: state.agents.map((a) => {
        if (a.id !== agentId) return a;
        const newStatus: AgentStatus = a.status === 'running' ? 'paused' : 'running';
        return { ...a, status: newStatus, lastActive: new Date().toISOString() };
      }),
    })),
  updateAgentProgress: (agentId, progress) =>
    set((state) => ({
      agents: state.agents.map((a) =>
        a.id === agentId ? { ...a, progress } : a
      ),
    })),

  // Logs
  logs: generateMockLogs(),
  addLog: (log) =>
    set((state) => ({ logs: [log, ...state.logs].slice(0, 500) })),

  // Stats
  stats: MOCK_STATS,

  // Events
  events: [],
  addEvent: (event) =>
    set((state) => ({ events: [event, ...state.events].slice(0, 100) })),

  // UI
  selectedAgentId: null,
  setSelectedAgent: (id) => set({ selectedAgentId: id }),
  sidebarCollapsed: false,
  toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
}));
