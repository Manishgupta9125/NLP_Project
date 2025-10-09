import React, { useState } from 'react';
import DatabaseConnector from './components/DatabaseConnector';
import DocumentUploader from './components/DocumentUploader';
import QueryPanel from './components/QueryPanel';
import ResultsView from './components/ResultsView';
import MetricsDashboard from './components/MetricsDashboard';
import { Database, FileText, Search, BarChart3 } from 'lucide-react';

const API_BASE = 'http://localhost:8000';

function App() {
  const [schema, setSchema] = useState(null);
  const [queryResult, setQueryResult] = useState(null);
  const [metrics, setMetrics] = useState({
    total_requests: 0,
    avg_latency_ms: 0,
    cache_hits: 0,
    query_count: 0
  });
  const [activeTab, setActiveTab] = useState('connect');

  const handleSchemaDiscovered = (discoveredSchema) => {
    setSchema(discoveredSchema);
    setActiveTab('upload');
  };

  const handleQueryResult = (result) => {
    setQueryResult(result);
    if (result.metrics) {
      setMetrics(prev => ({ ...prev, ...result.metrics }));
    }
  };

  const tabs = [
    { id: 'connect', label: 'Database', icon: Database },
    { id: 'upload', label: 'Documents', icon: FileText },
    { id: 'query', label: 'Query', icon: Search },
    { id: 'metrics', label: 'Metrics', icon: BarChart3 }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <h1 className="text-3xl font-bold text-gray-900">
            🔍 NLP Query Engine
          </h1>
          <p className="mt-1 text-sm text-gray-600">
            Natural language search across databases and documents
          </p>
        </div>
      </header>

      {/* Tab Navigation */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-6">
        <div className="bg-white rounded-lg shadow-sm p-1 flex space-x-1">
          {tabs.map(tab => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-md font-medium transition-all ${
                  activeTab === tab.id
                    ? 'bg-indigo-600 text-white shadow-md'
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                <Icon size={18} />
                {tab.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-6">
          {activeTab === 'connect' && (
            <DatabaseConnector
              apiBase={API_BASE}
              onSchemaDiscovered={handleSchemaDiscovered}
              schema={schema}
            />
          )}

          {activeTab === 'upload' && (
            <DocumentUploader apiBase={API_BASE} />
          )}

          {activeTab === 'query' && (
            <div className="space-y-6">
              <QueryPanel
                apiBase={API_BASE}
                onQueryResult={handleQueryResult}
              />
              {queryResult && (
                <ResultsView result={queryResult} />
              )}
            </div>
          )}

          {activeTab === 'metrics' && (
            <MetricsDashboard metrics={metrics} apiBase={API_BASE} />
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-12 py-6 text-center text-gray-500 text-sm">
        <p>Built with FastAPI, React, and TailwindCSS</p>
      </footer>
    </div>
  );
}

export default App;
