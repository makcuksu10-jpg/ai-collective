// ============================================
// OZON AI Team — Типы системы
// ============================================

export type AgentStatus = 'running' | 'idle' | 'paused' | 'error' | 'starting';

export type AgentType =
  | 'orchestrator'
  | 'content'
  | 'analytics'
  | 'pricing'
  | 'advertising'
  | 'reviews'
  | 'logistics'
  | 'competitor'
  | 'seo'
  | 'finance';

export interface Agent {
  id: string;
  type: AgentType;
  name: string;
  description: string;
  status: AgentStatus;
  icon: string;
  color: string;
  currentTask: string | null;
  progress: number;
  tasksCompleted: number;
  tasksFailed: number;
  lastActive: string;
  llmModel: string;
  config: AgentConfig;
}

export interface AgentConfig {
  enabled: boolean;
  schedule: string; // cron-like
  maxConcurrent: number;
  priority: number;
  autoRestart: boolean;
  parameters: Record<string, any>;
}

export interface AgentLog {
  id: string;
  agentId: string;
  agentType: AgentType;
  timestamp: string;
  level: 'info' | 'warning' | 'error' | 'success' | 'debug';
  message: string;
  details?: string;
  taskId?: string;
}

export interface AgentTask {
  id: string;
  agentId: string;
  agentType: AgentType;
  type: string;
  description: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  progress: number;
  createdAt: string;
  startedAt?: string;
  completedAt?: string;
  result?: any;
  error?: string;
}

export interface DashboardStats {
  totalSku: number;
  totalCategories: number;
  revenue24h: number;
  revenueChange: number;
  ordersToday: number;
  agentsActive: number;
  agentsTotal: number;
  tasksCompletedToday: number;
  systemHealth: number;
}

export interface Report {
  id: string;
  agentType: AgentType;
  title: string;
  period: string;
  generatedAt: string;
  metrics: ReportMetric[];
  summary: string;
}

export interface ReportMetric {
  label: string;
  value: number | string;
  change?: number;
  unit?: string;
}

export interface SystemEvent {
  id: string;
  timestamp: string;
  type: 'agent_started' | 'agent_stopped' | 'task_completed' | 'task_failed' | 'system' | 'alert';
  source: string;
  message: string;
  severity: 'info' | 'warning' | 'error' | 'success';
}

export interface WebSocketMessage {
  type: 'agent_status' | 'agent_log' | 'task_update' | 'stats_update' | 'event';
  payload: any;
}
