import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { BarChart3, Activity, Zap, Database, RefreshCw } from 'lucide-react';

function MetricsDashboard({ metrics, apiBase }) {
  const [liveMetrics, setLiveMetrics] = useState(metrics);
  const [loading, setLoading] = useState(false);

  const fetchMetrics = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${apiBase}/api/health`);
      if (response.data.metrics) {
        setLiveMetrics(response.data.metrics);
      }
    } catch (err) {
      console.error('Failed to fetch metrics:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setLiveMetrics(metrics);
  }, [metrics]);

  const metricCards = [
    {
      label: 'Total Requests',
      value: liveMetrics.total_requests || 0,
      icon: Activity,
      color: 'blue',
      format: (v) => v.toLocaleString()
    },
    {
      label: 'Avg Response Time',
      value: liveMetrics.avg_latency_ms || 0,
      icon: Zap,
      color: 'yellow',
      format: (v) => `${v.toFixed(2)}ms`
    },
    {
      label: 'Cache Hits',
      value: liveMetrics.cache_hits || 0,
      icon: Database,
      color: 'green',
      format: (v) => v.toLocaleString()
    },
    {
      label: 'Query Count',
      value: liveMetrics.query_count || 0,
      icon: BarChart3,
      color: 'purple',
      format: (v) => v.toLocaleString()
    }
  ];

  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600 border-blue-200',
    yellow: 'bg-yellow-50 text-yellow-600 border-yellow-200',
    green: 'bg-green-50 text-green-600 border-green-200',
    purple: 'bg-purple-50 text-purple-600 border-purple-200'
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <BarChart3 className="text-indigo-600" size={28} />
          <h2 className="text-2xl font-bold text-gray-900">Performance Metrics</h2>
        </div>
        <button
          onClick={fetchMetrics}
          disabled={loading}
          className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:bg-gray-400 transition-colors"
        >
          <RefreshCw className={loading ? 'animate-spin' : ''} size={16} />
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {metricCards.map((metric, idx) => {
          const Icon = metric.icon;
          return (
            <div
              key={idx}
              className={`border-2 rounded-lg p-6 ${colorClasses[metric.color]}`}
            >
              <div className="flex items-center justify-between mb-4">
                <Icon size={32} />
              </div>
              <p className="text-3xl font-bold mb-2">
                {metric.format(metric.value)}
              </p>
              <p className="text-sm font-medium opacity-80">
                {metric.label}
              </p>
            </div>
          );
        })}
      </div>

      <div className="mt-8 pt-6 border-t border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">System Information</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-sm text-gray-600 mb-1">Cache Hit Rate</p>
            <p className="text-2xl font-bold text-gray-900">
              {liveMetrics.total_requests > 0
                ? ((liveMetrics.cache_hits / liveMetrics.total_requests) * 100).toFixed(1)
                : 0}%
            </p>
          </div>
          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-sm text-gray-600 mb-1">Cache Misses</p>
            <p className="text-2xl font-bold text-gray-900">
              {liveMetrics.cache_misses || 0}
            </p>
          </div>
        </div>
      </div>

      <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
        <p className="text-sm text-blue-800">
          <strong>Note:</strong> Metrics are tracked in-memory and will reset when the backend restarts.
          For production, consider using Redis or a persistent metrics store.
        </p>
      </div>
    </div>
  );
}

export default MetricsDashboard;
