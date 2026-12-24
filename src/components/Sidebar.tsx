import { useState } from 'react';
import { useAppStore } from '../store/useAppStore';
import {
  LayoutDashboard, Bot, BarChart3, Settings, LogOut,
  ChevronLeft, ChevronRight, Zap, Lock, Package
} from 'lucide-react';

interface SidebarProps {
  currentPage: string;
  onPageChange: (page: string) => void;
}

export function Sidebar({ currentPage, onPageChange }: SidebarProps) {
  const { agents, sidebarCollapsed, toggleSidebar, logout, isAuthenticated } = useAppStore();
  const activeCount = agents.filter(a => a.status === 'running').length;

  const navItems = [
    { id: 'dashboard', icon: LayoutDashboard, label: 'Дашборд' },
    { id: 'agents', icon: Bot, label: 'Агенты' },
    { id: 'products', icon: Package, label: 'Товары' },
    { id: 'reports', icon: BarChart3, label: 'Отчёты' },
    { id: 'settings', icon: Settings, label: 'Настройки' },
  ];

  return (
    <aside className={`
      ${sidebarCollapsed ? 'w-16' : 'w-64'}
      bg-gray-900 border-r border-gray-800 flex flex-col
      transition-all duration-300 ease-in-out h-screen sticky top-0
    `}>
      {/* Logo */}
      <div className="p-4 border-b border-gray-800 flex items-center gap-3">
        <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center flex-shrink-0">
          <Zap className="w-5 h-5 text-white" />
        </div>
        {!sidebarCollapsed && (
          <div className="overflow-hidden">
            <h1 className="text-white font-bold text-sm whitespace-nowrap">OZON AI Team</h1>
            <p className="text-gray-500 text-xs whitespace-nowrap">Замок 31</p>
          </div>
        )}
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-2 space-y-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentPage === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onPageChange(item.id)}
              className={`
                w-full flex items-center gap-3 px-3 py-2.5 rounded-lg
                transition-all duration-200 text-sm font-medium
                ${isActive
                  ? 'bg-blue-600/20 text-blue-400 border border-blue-500/30'
                  : 'text-gray-400 hover:bg-gray-800 hover:text-gray-200'
                }
              `}
            >
              <Icon className="w-5 h-5 flex-shrink-0" />
              {!sidebarCollapsed && <span>{item.label}</span>}
              {!sidebarCollapsed && item.id === 'agents' && (
                <span className="ml-auto bg-green-500/20 text-green-400 text-xs px-2 py-0.5 rounded-full">
                  {activeCount}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      {/* System status */}
      {!sidebarCollapsed && (
        <div className="p-3 mx-2 mb-2 bg-gray-800/50 rounded-lg">
          <div className="flex items-center gap-2 text-xs text-gray-400">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
            <span>Система активна</span>
          </div>
          <div className="mt-1 text-xs text-gray-500">
            {activeCount}/{agents.length} агентов работают
          </div>
        </div>
      )}

      {/* Collapse toggle + Logout */}
      <div className="p-2 border-t border-gray-800 space-y-1">
        <button
          onClick={toggleSidebar}
          className="w-full flex items-center gap-3 px-3 py-2 rounded-lg text-gray-400 hover:bg-gray-800 hover:text-gray-200 transition-colors text-sm"
        >
          {sidebarCollapsed ? <ChevronRight className="w-5 h-5" /> : <ChevronLeft className="w-5 h-5" />}
          {!sidebarCollapsed && <span>Свернуть</span>}
        </button>
        {isAuthenticated && (
          <button
            onClick={logout}
            className="w-full flex items-center gap-3 px-3 py-2 rounded-lg text-gray-400 hover:bg-red-900/30 hover:text-red-400 transition-colors text-sm"
          >
            <LogOut className="w-5 h-5" />
            {!sidebarCollapsed && <span>Выйти</span>}
          </button>
        )}
      </div>
    </aside>
  );
}
