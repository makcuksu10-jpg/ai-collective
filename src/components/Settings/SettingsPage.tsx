import { useState } from 'react';
import {
  Settings, Key, Database, Bell, Globe, Shield,
  Save, TestTube, Check, X, Server, Cpu
} from 'lucide-react';

export function SettingsPage() {
  const [activeSection, setActiveSection] = useState('api');

  const sections = [
    { id: 'api', label: 'API ключи', icon: Key },
    { id: 'database', label: 'База данных', icon: Database },
    { id: 'notifications', label: 'Уведомления', icon: Bell },
    { id: 'browser', label: 'Браузер', icon: Globe },
    { id: 'system', label: 'Система', icon: Server },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Настройки</h1>
        <p className="text-gray-400 text-sm mt-0.5">Конфигурация системы ИИ-коллектива</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Sidebar */}
        <div className="space-y-1">
          {sections.map((section) => {
            const Icon = section.icon;
            return (
              <button
                key={section.id}
                onClick={() => setActiveSection(section.id)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  activeSection === section.id
                    ? 'bg-blue-600/20 text-blue-400 border border-blue-500/30'
                    : 'text-gray-400 hover:bg-gray-800 hover:text-gray-200'
                }`}
              >
                <Icon className="w-4 h-4" />
                {section.label}
              </button>
            );
          })}
        </div>

        {/* Content */}
        <div className="lg:col-span-3">
          {activeSection === 'api' && <ApiSettings />}
          {activeSection === 'database' && <DatabaseSettings />}
          {activeSection === 'notifications' && <NotificationSettings />}
          {activeSection === 'browser' && <BrowserSettings />}
          {activeSection === 'system' && <SystemSettings />}
        </div>
      </div>
    </div>
  );
}

function ApiSettings() {
  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-6">
      <div className="flex items-center gap-2">
        <Key className="w-5 h-5 text-blue-400" />
        <h2 className="text-lg font-semibold text-white">API ключи</h2>
      </div>

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1.5">OZON Client ID</label>
          <input
            type="text"
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
            placeholder="12345"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1.5">OZON API Key</label>
          <input
            type="password"
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
            placeholder="••••••••••••••••"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1.5">Google Gemini API Key</label>
          <input
            type="password"
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
            placeholder="AIza••••••••••••••••"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1.5">Image Generation API Key (опционально)</label>
          <input
            type="password"
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
            placeholder="••••••••••••••••"
          />
        </div>
      </div>

      <div className="flex items-center gap-3 pt-2">
        <button className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-500 transition-colors flex items-center gap-2">
          <Save className="w-4 h-4" />
          Сохранить
        </button>
        <button className="px-4 py-2 bg-gray-800 text-gray-300 text-sm rounded-lg hover:bg-gray-700 transition-colors flex items-center gap-2">
          <TestTube className="w-4 h-4" />
          Проверить подключение
        </button>
      </div>
    </div>
  );
}

function DatabaseSettings() {
  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-6">
      <div className="flex items-center gap-2">
        <Database className="w-5 h-5 text-green-400" />
        <h2 className="text-lg font-semibold text-white">База данных</h2>
      </div>

      <div className="space-y-4">
        <div className="bg-gray-800/50 rounded-lg p-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-400">Тип БД</span>
            <span className="text-sm text-white font-medium">SQLite</span>
          </div>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-400">Расположение</span>
            <span className="text-sm text-white font-mono">./data/db/ozon_ai.db</span>
          </div>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-400">Размер</span>
            <span className="text-sm text-white">24.7 MB</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">Статус</span>
            <span className="flex items-center gap-1.5 text-sm text-green-400">
              <div className="w-2 h-2 bg-green-500 rounded-full" />
              Подключена
            </span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button className="px-4 py-2 bg-gray-800 text-gray-300 text-sm rounded-lg hover:bg-gray-700 transition-colors">
            Резервная копия
          </button>
          <button className="px-4 py-2 bg-gray-800 text-gray-300 text-sm rounded-lg hover:bg-gray-700 transition-colors">
            Очистить кэш
          </button>
        </div>
      </div>
    </div>
  );
}

function NotificationSettings() {
  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-6">
      <div className="flex items-center gap-2">
        <Bell className="w-5 h-5 text-amber-400" />
        <h2 className="text-lg font-semibold text-white">Уведомления</h2>
      </div>

      <div className="space-y-4">
        {[
          { label: 'Telegram уведомления', desc: 'Отправка важных событий в Telegram', enabled: false },
          { label: 'Email уведомления', desc: 'Ежедневные сводки на почту', enabled: false },
          { label: 'Ошибки агентов', desc: 'Мгновенное уведомление при сбоях', enabled: true },
          { label: 'Критические остатки', desc: 'Когда товар заканчивается', enabled: true },
          { label: 'Новые отзывы', desc: 'Уведомления о негативных отзывах', enabled: false },
        ].map((item) => (
          <div key={item.label} className="flex items-center justify-between p-3 bg-gray-800/50 rounded-lg">
            <div>
              <p className="text-sm text-white">{item.label}</p>
              <p className="text-xs text-gray-500">{item.desc}</p>
            </div>
            <div className={`w-10 h-6 rounded-full cursor-pointer transition-colors ${
              item.enabled ? 'bg-blue-600' : 'bg-gray-700'
            }`}>
              <div className={`w-4 h-4 bg-white rounded-full mt-1 transition-transform ${
                item.enabled ? 'translate-x-5' : 'translate-x-1'
              }`} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function BrowserSettings() {
  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-6">
      <div className="flex items-center gap-2">
        <Globe className="w-5 h-5 text-purple-400" />
        <h2 className="text-lg font-semibold text-white">Браузер (Playwright)</h2>
      </div>

      <div className="space-y-4">
        <div className="bg-gray-800/50 rounded-lg p-4">
          <p className="text-sm text-gray-400 mb-2">
            Используется для задач без API: парсинг конкурентов, отслеживание позиций, работа с Premium-функциями OZON
          </p>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-400">Движок</span>
            <span className="text-sm text-white font-medium">Chromium (headless)</span>
          </div>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-400">Таймаут</span>
            <span className="text-sm text-white">30 сек</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">Статус</span>
            <span className="flex items-center gap-1.5 text-sm text-green-400">
              <div className="w-2 h-2 bg-green-500 rounded-full" />
              Установлен
            </span>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1.5">Cookies OZON (для Premium доступа)</label>
          <textarea
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500 h-20 font-mono text-xs"
            placeholder="Вставьте cookies из браузера для доступа к Premium-функциям..."
          />
        </div>

        <div className="flex items-center gap-3">
          <button className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-500 transition-colors flex items-center gap-2">
            <Save className="w-4 h-4" />
            Сохранить
          </button>
          <button className="px-4 py-2 bg-gray-800 text-gray-300 text-sm rounded-lg hover:bg-gray-700 transition-colors flex items-center gap-2">
            <TestTube className="w-4 h-4" />
            Тест браузера
          </button>
        </div>
      </div>
    </div>
  );
}

function SystemSettings() {
  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-6">
      <div className="flex items-center gap-2">
        <Server className="w-5 h-5 text-cyan-400" />
        <h2 className="text-lg font-semibold text-white">Система</h2>
      </div>

      <div className="space-y-4">
        <div className="bg-gray-800/50 rounded-lg p-4 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">Платформа</span>
            <span className="text-sm text-white">Windows 11</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">CPU</span>
            <span className="text-sm text-white">2 ядра @ 3.7 ГГц</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">RAM</span>
            <span className="text-sm text-white">16 GB</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">Python</span>
            <span className="text-sm text-white">3.11.x</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">Backend порт</span>
            <span className="text-sm text-white font-mono">8000</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">Frontend порт</span>
            <span className="text-sm text-white font-mono">5173</span>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1.5">Макс. одновременных агентов</label>
          <input
            type="number"
            defaultValue={3}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-blue-500"
          />
          <p className="text-xs text-gray-500 mt-1">Рекомендуется 2-3 для вашей конфигурации</p>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1.5">Уровень логирования</label>
          <select className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-blue-500">
            <option value="debug">Debug (полный)</option>
            <option value="info">Info (стандартный)</option>
            <option value="warning">Warning (только важные)</option>
          </select>
        </div>
      </div>
    </div>
  );
}
