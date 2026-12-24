import { create } from 'zustand';
import type { Agent, AgentLog, AgentTask, DashboardStats, SystemEvent, AgentStatus } from '../types';

// ============================================
// Store - Реальные данные из API
// ============================================

interface AppStore {
  // Auth
  isAuthenticated: boolean;
  user: { name: string; role: string } | null;
  login: (username: string, password: string) => Promise<boolean>;
  logout: () => void;

  // Agents
  agents: Agent[];
  loadingAgents: boolean;
  fetchAgents: () => Promise<void>;
  updateAgentStatus: (agentId: string, status: AgentStatus) => void;
  toggleAgent: (agentId: string) => Promise<void>;
  updateAgentProgress: (agentId: string, progress: number) => void;

  // Logs
  logs: AgentLog[];
  fetchLogs: () => Promise<void>;
  addLog: (log: AgentLog) => void;

  // Stats
  stats: DashboardStats | null;
  loadingStats: boolean;
  fetchStats: () => Promise<void>;

  // Settings Status
  settingsStatus: {
    ozon_seller: { configured: boolean; client_id: string };
    ozon_performance: { configured: boolean; client_id: string; token_valid: boolean };
    gemini: { configured: boolean; key_preview: string };
  } | null;
  fetchSettingsStatus: () => Promise<void>;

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
  login: async (username: string, password: string) => {
    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
      });

      if (response.ok) {
        const data = await response.json();
        set({ isAuthenticated: true, user: data.user });
        return true;
      }
      return false;
    } catch (error) {
      console.error('Login error:', error);
      return false;
    }
  },
  logout: () => set({ isAuthenticated: false, user: null }),

  // Agents
  agents: [],
  loadingAgents: false,
  fetchAgents: async () => {
    set({ loadingAgents: true });
    try {
      const response = await fetch('/api/agents/');
      if (response.ok) {
        const data = await response.json();
        set({ agents: data.agents || [] });
      }
    } catch (error) {
      console.error('Failed to fetch agents:', error);
    } finally {
      set({ loadingAgents: false });
    }
  },
  updateAgentStatus: (agentId, status) =>
    set((state) => ({
      agents: state.agents.map((a) =>
        a.id === agentId ? { ...a, status, lastActive: new Date().toISOString() } : a
      ),
    })),
  toggleAgent: async (agentId) => {
    const agent = get().agents.find(a => a.id === agentId);
    if (!agent) return;

    const action = agent.status === 'running' ? 'pause' : 'start';
    
    try {
      const response = await fetch(`/api/agents/${agentId}/action`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action }),
      });

      if (response.ok) {
        const data = await response.json();
        set((state) => ({
          agents: state.agents.map((a) =>
            a.id === agentId ? { ...a, ...data.agent } : a
          ),
        }));
      }
    } catch (error) {
      console.error('Failed to toggle agent:', error);
    }
  },
  updateAgentProgress: (agentId, progress) =>
    set((state) => ({
      agents: state.agents.map((a) =>
        a.id === agentId ? { ...a, progress } : a
      ),
    })),

  // Logs
  logs: [],
  fetchLogs: async () => {
    try {
      const response = await fetch('/api/dashboard/events?limit=50');
      if (response.ok) {
        const data = await response.json();
        const logs = (data.events || []).map((e: any) => ({
          id: e.id,
          agentId: e.source,
          agentType: e.source.split('-')[0] as any,
          timestamp: e.timestamp,
          level: e.data?.level || 'info',
          message: e.data?.message || e.type,
        }));
        set({ logs });
      }
    } catch (error) {
      console.error('Failed to fetch logs:', error);
    }
  },
  addLog: (log) =>
    set((state) => ({ logs: [log, ...state.logs].slice(0, 500) })),

  // Stats
  stats: null,
  loadingStats: false,
  fetchStats: async () => {
    set({ loadingStats: true });
    try {
      const response = await fetch('/api/dashboard/stats');
      if (response.ok) {
        const data = await response.json();
        set({ stats: data });
      }
    } catch (error) {
      console.error('Failed to fetch stats:', error);
    } finally {
      set({ loadingStats: false });
    }
  },

  // Settings Status
  settingsStatus: null,
  fetchSettingsStatus: async () => {
    try {
      const response = await fetch('/api/settings/status');
      if (response.ok) {
        const data = await response.json();
        set({ settingsStatus: data });
      }
    } catch (error) {
      console.error('Failed to fetch settings status:', error);
    }
  },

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
