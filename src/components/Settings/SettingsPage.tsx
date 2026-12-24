import { useState, useEffect } from 'react';
import {
  Key, Database, Bell, Globe, Shield,
  Save, TestTube, Check, X, Server, Loader2,
  AlertCircle, CheckCircle2
} from 'lucide-react';

interface ConnectionStatus {
  success: boolean;
  message: string;
  testing?: boolean;
  details?: any;
}

interface SettingsStatus {
  ozon_seller: {
    configured: boolean;
    client_id: string;
  };
  ozon_performance: {
    configured: boolean;
    client_id: string;
    token_valid: boolean;
  };
  gemini: {
    configured: boolean;
    key_preview: string;
  };
}

export function SettingsPage() {
  const [activeSection, setActiveSection] = useState('api');
  const [settingsStatus, setSettingsStatus] = useState<SettingsStatus | null>(null);

  // Загружаем статус настроек при монтировании
  useEffect(() => {
    fetchSettingsStatus();
  }, []);

  const fetchSettingsStatus = async () => {
    try {
      const response = await fetch('/api/settings/status');
      if (response.ok) {
        const data = await response.json();
        setSettingsStatus(data);
      }
    } catch (error) {
      console.error('Failed to fetch settings status:', error);
    }
  };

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
          {activeSection === 'api' && <ApiSettings status={settingsStatus} onRefresh={fetchSettingsStatus} />}
          {activeSection === 'database' && <DatabaseSettings />}
          {activeSection === 'notifications' && <NotificationSettings />}
          {activeSection === 'browser' && <BrowserSettings />}
          {activeSection === 'system' && <SystemSettings />}
        </div>
      </div>
    </div>
  );
}

function ApiSettings({ status, onRefresh }: { status: SettingsStatus | null; onRefresh: () => void }) {
  return (
    <div className="space-y-6">
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-6">
        <div className="flex items-center gap-2">
          <Key className="w-5 h-5 text-blue-400" />
          <h2 className="text-lg font-semibold text-white">OZON Seller API</h2>
          {status?.ozon_seller.configured && (
            <span className="ml-auto flex items-center gap-1.5 text-xs text-green-400">
              <CheckCircle2 className="w-4 h-4" />
              Настроено
            </span>
          )}
        </div>

        <OzonSellerForm onRefresh={onRefresh} />
      </div>

      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-6">
        <div className="flex items-center gap-2">
          <Key className="w-5 h-5 text-purple-400" />
          <h2 className="text-lg font-semibold text-white">OZON Performance API (Реклама)</h2>
          {status?.ozon_performance.configured && (
            <span className="ml-auto flex items-center gap-1.5 text-xs text-green-400">
              <CheckCircle2 className="w-4 h-4" />
              Настроено
            </span>
          )}
        </div>

        <OzonPerformanceForm onRefresh={onRefresh} />
      </div>

      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-6">
        <div className="flex items-center gap-2">
          <Key className="w-5 h-5 text-green-400" />
          <h2 className="text-lg font-semibold text-white">Google Gemini API</h2>
          {status?.gemini.configured && (
            <span className="ml-auto flex items-center gap-1.5 text-xs text-green-400">
              <CheckCircle2 className="w-4 h-4" />
              Настроено
            </span>
          )}
        </div>

        <GeminiForm onRefresh={onRefresh} />
      </div>
    </div>
  );
}

function OzonSellerForm({ onRefresh }: { onRefresh: () => void }) {
  const [clientId, setClientId] = useState('');
  const [apiKey, setApiKey] = useState('');
  const [status, setStatus] = useState<ConnectionStatus | null>(null);
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    setStatus(null);
    
    try {
      const response = await fetch('/api/settings/ozon-seller', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ client_id: clientId, api_key: apiKey }),
      });
      
      if (!response.ok) {
        const errorText = await response.text();
        let errorMessage = `HTTP ${response.status}`;
        try {
          const errorData = JSON.parse(errorText);
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch {
          errorMessage = errorText || errorMessage;
        }
        setStatus({ success: false, message: `Ошибка сохранения: ${errorMessage}` });
        setSaving(false);
        return;
      }
      
      const data = await response.json();
      setStatus({ success: true, message: data.message });
      onRefresh();
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Неизвестная ошибка';
      setStatus({ 
        success: false, 
        message: `Не удалось подключиться к серверу. Убедитесь что backend запущен на порту 8000. Детали: ${errorMsg}` 
      });
    } finally {
      setSaving(false);
    }
  };

  const handleTest = async () => {
    setStatus({ success: false, message: 'Проверяю подключение...', testing: true });
    
    try {
      const response = await fetch('/api/settings/ozon-seller/test', {
        method: 'POST',
      });
      
      if (!response.ok) {
        const errorText = await response.text();
        let errorMessage = `HTTP ${response.status}`;
        try {
          const errorData = JSON.parse(errorText);
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch {
          errorMessage = errorText || errorMessage;
        }
        setStatus({ success: false, message: `Ошибка сервера: ${errorMessage}` });
        return;
      }
      
      const data = await response.json();
      setStatus({ success: data.success, message: data.message, details: data.details });
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Неизвестная ошибка';
      setStatus({ 
        success: false, 
        message: `Не удалось подключиться к серверу. Убедитесь что backend запущен. Детали: ${errorMsg}` 
      });
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-400 mb-1.5">Client ID</label>
        <input
          type="text"
          value={clientId}
          onChange={(e) => setClientId(e.target.value)}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
          placeholder="12345"
        />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-400 mb-1.5">API Key</label>
        <input
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
          placeholder="••••••••••••••••"
        />
      </div>

      {status && (
        <div className={`p-3 rounded-lg border ${
          status.testing ? 'bg-blue-900/20 border-blue-500/30 text-blue-400' :
          status.success ? 'bg-green-900/20 border-green-500/30 text-green-400' :
          'bg-red-900/20 border-red-500/30 text-red-400'
        }`}>
          <div className="flex items-center gap-2">
            {status.testing ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : status.success ? (
              <CheckCircle2 className="w-4 h-4" />
            ) : (
              <AlertCircle className="w-4 h-4" />
            )}
            <span className="text-sm">{status.message}</span>
          </div>
        </div>
      )}

      <div className="flex items-center gap-3 pt-2">
        <button
          onClick={handleSave}
          disabled={saving || !clientId || !apiKey}
          className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-500 transition-colors flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
          Сохранить
        </button>
        <button
          onClick={handleTest}
          disabled={!clientId || !apiKey}
          className="px-4 py-2 bg-gray-800 text-gray-300 text-sm rounded-lg hover:bg-gray-700 transition-colors flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <TestTube className="w-4 h-4" />
          Проверить подключение
        </button>
      </div>
    </div>
  );
}

function OzonPerformanceForm({ onRefresh }: { onRefresh: () => void }) {
  const [clientId, setClientId] = useState('');
  const [clientSecret, setClientSecret] = useState('');
  const [status, setStatus] = useState<ConnectionStatus | null>(null);
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    setStatus(null);
    
    try {
      const response = await fetch('/api/settings/ozon-performance', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ client_id: clientId, client_secret: clientSecret }),
      });
      
      if (!response.ok) {
        const errorText = await response.text();
        let errorMessage = `HTTP ${response.status}`;
        try {
          const errorData = JSON.parse(errorText);
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch {
          errorMessage = errorText || errorMessage;
        }
        setStatus({ success: false, message: `Ошибка сохранения: ${errorMessage}` });
        setSaving(false);
        return;
      }
      
      const data = await response.json();
      setStatus({ success: true, message: data.message });
      onRefresh();
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Неизвестная ошибка';
      setStatus({ 
        success: false, 
        message: `Не удалось подключиться к серверу. Убедитесь что backend запущен. Детали: ${errorMsg}` 
      });
    } finally {
      setSaving(false);
    }
  };

  const handleTest = async () => {
    setStatus({ success: false, message: 'Проверяю подключение...', testing: true });
    
    try {
      const response = await fetch('/api/settings/ozon-performance/test', {
        method: 'POST',
      });
      
      if (!response.ok) {
        const errorText = await response.text();
        let errorMessage = `HTTP ${response.status}`;
        try {
          const errorData = JSON.parse(errorText);
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch {
          errorMessage = errorText || errorMessage;
        }
        setStatus({ success: false, message: `Ошибка сервера: ${errorMessage}` });
        return;
      }
      
      const data = await response.json();
      setStatus({ success: data.success, message: data.message, details: data.details });
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Неизвестная ошибка';
      setStatus({ 
        success: false, 
        message: `Не удалось подключиться к серверу. Убедитесь что backend запущен. Детали: ${errorMsg}` 
      });
    }
  };

  return (
    <div className="space-y-4">
      <div className="bg-blue-900/10 border border-blue-500/20 rounded-lg p-3 mb-4">
        <p className="text-xs text-blue-400">
          <strong>OAuth2 авторизация:</strong> Performance API использует Client ID и Client Secret для получения токена доступа.
          Токен обновляется автоматически.
        </p>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-400 mb-1.5">Client ID</label>
        <input
          type="text"
          value={clientId}
          onChange={(e) => setClientId(e.target.value)}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
          placeholder="Ваш Client ID для Performance API"
        />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-400 mb-1.5">Client Secret</label>
        <input
          type="password"
          value={clientSecret}
          onChange={(e) => setClientSecret(e.target.value)}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
          placeholder="Ваш Client Secret для Performance API"
        />
      </div>

      {status && (
        <div className={`p-3 rounded-lg border ${
          status.testing ? 'bg-blue-900/20 border-blue-500/30 text-blue-400' :
          status.success ? 'bg-green-900/20 border-green-500/30 text-green-400' :
          'bg-red-900/20 border-red-500/30 text-red-400'
        }`}>
          <div className="flex items-center gap-2">
            {status.testing ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : status.success ? (
              <CheckCircle2 className="w-4 h-4" />
            ) : (
              <AlertCircle className="w-4 h-4" />
            )}
            <span className="text-sm">{status.message}</span>
          </div>
        </div>
      )}

      <div className="flex items-center gap-3 pt-2">
        <button
          onClick={handleSave}
          disabled={saving || !clientId || !clientSecret}
          className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-500 transition-colors flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
          Сохранить
        </button>
        <button
          onClick={handleTest}
          disabled={!clientId || !clientSecret}
          className="px-4 py-2 bg-gray-800 text-gray-300 text-sm rounded-lg hover:bg-gray-700 transition-colors flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <TestTube className="w-4 h-4" />
          Проверить подключение
        </button>
      </div>
    </div>
  );
}

function GeminiForm({ onRefresh }: { onRefresh: () => void }) {
  const [apiKey, setApiKey] = useState('');
  const [status, setStatus] = useState<ConnectionStatus | null>(null);
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    setStatus(null);
    
    try {
      const response = await fetch('/api/settings/gemini', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ api_key: apiKey }),
      });
      
      if (!response.ok) {
        const errorText = await response.text();
        let errorMessage = `HTTP ${response.status}`;
        try {
          const errorData = JSON.parse(errorText);
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch {
          errorMessage = errorText || errorMessage;
        }
        setStatus({ success: false, message: `Ошибка сохранения: ${errorMessage}` });
        setSaving(false);
        return;
      }
      
      const data = await response.json();
      setStatus({ success: true, message: data.message });
      onRefresh();
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Неизвестная ошибка';
      setStatus({ 
        success: false, 
        message: `Не удалось подключиться к серверу. Убедитесь что backend запущен. Детали: ${errorMsg}` 
      });
    } finally {
      setSaving(false);
    }
  };

  const handleTest = async () => {
    setStatus({ success: false, message: 'Проверяю подключение...', testing: true });
    
    try {
      const response = await fetch('/api/settings/gemini/test', {
        method: 'POST',
      });
      
      if (!response.ok) {
        const errorText = await response.text();
        let errorMessage = `HTTP ${response.status}`;
        try {
          const errorData = JSON.parse(errorText);
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch {
          errorMessage = errorText || errorMessage;
        }
        setStatus({ success: false, message: `Ошибка сервера: ${errorMessage}` });
        return;
      }
      
      const data = await response.json();
      setStatus({ success: data.success, message: data.message, details: data.details });
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Неизвестная ошибка';
      setStatus({ 
        success: false, 
        message: `Не удалось подключиться к серверу. Убедитесь что backend запущен. Детали: ${errorMsg}` 
      });
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-400 mb-1.5">API Key</label>
        <input
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
          className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
          placeholder="AIza••••••••••••••••"
        />
      </div>

      {status && (
        <div className={`p-3 rounded-lg border ${
          status.testing ? 'bg-blue-900/20 border-blue-500/30 text-blue-400' :
          status.success ? 'bg-green-900/20 border-green-500/30 text-green-400' :
          'bg-red-900/20 border-red-500/30 text-red-400'
        }`}>
          <div className="flex items-center gap-2">
            {status.testing ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : status.success ? (
              <CheckCircle2 className="w-4 h-4" />
            ) : (
              <AlertCircle className="w-4 h-4" />
            )}
            <span className="text-sm">{status.message}</span>
          </div>
        </div>
      )}

      <div className="flex items-center gap-3 pt-2">
        <button
          onClick={handleSave}
          disabled={saving || !apiKey}
          className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-500 transition-colors flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
          Сохранить
        </button>
        <button
          onClick={handleTest}
          disabled={!apiKey}
          className="px-4 py-2 bg-gray-800 text-gray-300 text-sm rounded-lg hover:bg-gray-700 transition-colors flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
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
