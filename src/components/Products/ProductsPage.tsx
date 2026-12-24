import { useState, useEffect } from 'react';
import {
  Package, DollarSign, TrendingUp, TrendingDown, Upload,
  Download, Filter, Search, Loader2, AlertCircle, FileSpreadsheet
} from 'lucide-react';

interface Product {
  offer_id: string;
  name: string;
  price: number;
  cost?: number;
  margin?: number;
  margin_percent?: number;
  category?: string;
  stock_fbs?: number;
  stock_fbo?: number;
}

export function ProductsPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/products/');
      if (response.ok) {
        const data = await response.json();
        setProducts(data.products || []);
      }
    } catch (error) {
      console.error('Failed to fetch products:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('/api/products/upload-costs', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        alert(`✅ Загружено себестоимостей: ${data.uploaded_count}`);
        fetchProducts(); // Обновляем список
      } else {
        const error = await response.json();
        alert(`❌ Ошибка загрузки: ${error.detail || 'Неизвестная ошибка'}`);
      }
    } catch (error) {
      alert(`❌ Ошибка: ${error}`);
    } finally {
      setUploading(false);
      event.target.value = ''; // Сбрасываем input
    }
  };

  const filteredProducts = products.filter(p =>
    p.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    p.offer_id.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const formatMoney = (value: number) => {
    return new Intl.NumberFormat('ru-RU', {
      style: 'currency',
      currency: 'RUB',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Товары и юнит-экономика</h1>
          <p className="text-gray-400 text-sm mt-0.5">Анализ маржинальности и себестоимости</p>
        </div>
        <div className="flex items-center gap-3">
          <label className="px-4 py-2 bg-green-600 text-white text-sm rounded-lg hover:bg-green-500 transition-colors flex items-center gap-2 cursor-pointer">
            {uploading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Upload className="w-4 h-4" />
            )}
            Загрузить себестоимость
            <input
              type="file"
              accept=".xlsx,.xls,.csv"
              onChange={handleFileUpload}
              className="hidden"
              disabled={uploading}
            />
          </label>
          <button
            onClick={fetchProducts}
            disabled={loading}
            className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-500 transition-colors flex items-center gap-2 disabled:opacity-50"
          >
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Download className="w-4 h-4" />}
            Обновить
          </button>
        </div>
      </div>

      {/* Info about Excel format */}
      <div className="bg-blue-900/20 border border-blue-500/30 rounded-xl p-4">
        <div className="flex items-start gap-3">
          <FileSpreadsheet className="w-5 h-5 text-blue-400 flex-shrink-0 mt-0.5" />
          <div className="text-sm">
            <p className="text-blue-400 font-semibold mb-1">Формат файла себестоимости</p>
            <p className="text-gray-300">
              Excel или CSV файл с колонками: <code className="bg-gray-800 px-2 py-0.5 rounded">offer_id</code>, <code className="bg-gray-800 px-2 py-0.5 rounded">cost</code>
            </p>
            <p className="text-gray-400 text-xs mt-1">
              Пример: offer_id | cost<br />
              PRODUCT-001 | 500<br />
              PRODUCT-002 | 1200
            </p>
          </div>
        </div>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
        <input
          type="text"
          placeholder="Поиск по названию или артикулу..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full bg-gray-900 border border-gray-800 rounded-lg pl-10 pr-4 py-2.5 text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
        />
      </div>

      {/* Products Table */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
          </div>
        ) : filteredProducts.length === 0 ? (
          <div className="text-center py-12">
            <Package className="w-12 h-12 text-gray-600 mx-auto mb-3" />
            <p className="text-gray-400">Товары не найдены</p>
            <p className="text-gray-500 text-sm mt-1">Нажмите "Обновить" для загрузки данных из OZON</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-800/50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Артикул</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Название</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase tracking-wider">Цена</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase tracking-wider">Себестоимость</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase tracking-wider">Маржа</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase tracking-wider">Маржа %</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase tracking-wider">Остатки</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-800">
                {filteredProducts.map((product) => (
                  <tr key={product.offer_id} className="hover:bg-gray-800/30 transition-colors">
                    <td className="px-4 py-3 text-sm text-white font-mono">{product.offer_id}</td>
                    <td className="px-4 py-3 text-sm text-gray-300 max-w-xs truncate">{product.name}</td>
                    <td className="px-4 py-3 text-sm text-white text-right">{formatMoney(product.price)}</td>
                    <td className="px-4 py-3 text-sm text-right">
                      {product.cost ? (
                        <span className="text-white">{formatMoney(product.cost)}</span>
                      ) : (
                        <span className="text-gray-500">—</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-sm text-right">
                      {product.margin !== undefined ? (
                        <span className={product.margin >= 0 ? 'text-green-400' : 'text-red-400'}>
                          {formatMoney(product.margin)}
                        </span>
                      ) : (
                        <span className="text-gray-500">—</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-sm text-right">
                      {product.margin_percent !== undefined ? (
                        <span className={`flex items-center justify-end gap-1 ${product.margin_percent >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                          {product.margin_percent >= 0 ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                          {product.margin_percent.toFixed(1)}%
                        </span>
                      ) : (
                        <span className="text-gray-500">—</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-300 text-right">
                      {product.stock_fbs !== undefined || product.stock_fbo !== undefined ? (
                        <span>
                          {product.stock_fbs || 0} FBS / {product.stock_fbo || 0} FBO
                        </span>
                      ) : (
                        <span className="text-gray-500">—</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Summary */}
      {filteredProducts.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
            <p className="text-xs text-gray-500 mb-1">Всего товаров</p>
            <p className="text-2xl font-bold text-white">{filteredProducts.length}</p>
          </div>
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
            <p className="text-xs text-gray-500 mb-1">С себестоимостью</p>
            <p className="text-2xl font-bold text-green-400">
              {filteredProducts.filter(p => p.cost).length}
            </p>
          </div>
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
            <p className="text-xs text-gray-500 mb-1">Средняя маржа</p>
            <p className="text-2xl font-bold text-blue-400">
              {(() => {
                const withMargin = filteredProducts.filter(p => p.margin_percent !== undefined);
                if (withMargin.length === 0) return '—';
                const avg = withMargin.reduce((sum, p) => sum + (p.margin_percent || 0), 0) / withMargin.length;
                return `${avg.toFixed(1)}%`;
              })()}
            </p>
          </div>
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-4">
            <p className="text-xs text-gray-500 mb-1">Общие остатки</p>
            <p className="text-2xl font-bold text-purple-400">
              {filteredProducts.reduce((sum, p) => sum + (p.stock_fbs || 0) + (p.stock_fbo || 0), 0)}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
