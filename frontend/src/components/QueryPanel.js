import React, { useState } from 'react';
import axios from 'axios';
import { Search, Loader, Clock } from 'lucide-react';

function QueryPanel({ apiBase, onQueryResult }) {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [queryHistory, setQueryHistory] = useState([]);

  const exampleQueries = [
    "Show all employees hired this year",
    "Average salary by department",
    "Find Python developers in Engineering",
    "Top 3 highest paid employees",
    "Show resumes mentioning JavaScript"
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    const startTime = performance.now();

    try {
      const response = await axios.post(`${apiBase}/api/query`, {
        query: query,
        top_k: 5
      });
      
      const duration = performance.now() - startTime;
      const result = {
        ...response.data,
        query: query,
        duration: duration
      };

      onQueryResult(result);
      setQueryHistory(prev => [{ query, timestamp: new Date(), duration }, ...prev.slice(0, 9)]);
      setQuery('');
    } catch (err) {
      onQueryResult({
        error: err.response?.data?.detail || err.message || 'Query failed',
        query: query
      });
    } finally {
      setLoading(false);
    }
  };

  const handleExampleClick = (exampleQuery) => {
    setQuery(exampleQuery);
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center gap-3 mb-6">
        <Search className="text-indigo-600" size={28} />
        <h2 className="text-2xl font-bold text-gray-900">Natural Language Query</h2>
      </div>

      {/* Query Input */}
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Ask a question in plain English
          </label>
          <div className="flex gap-2">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g., Show all employees hired this year"
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !query.trim()}
              className="bg-indigo-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
            >
              {loading ? (
                <>
                  <Loader className="animate-spin" size={20} />
                  Searching...
                </>
              ) : (
                <>
                  <Search size={20} />
                  Search
                </>
              )}
            </button>
          </div>
        </div>

        {/* Example Queries */}
        <div>
          <p className="text-sm font-medium text-gray-700 mb-2">Example queries:</p>
          <div className="flex flex-wrap gap-2">
            {exampleQueries.map((example, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => handleExampleClick(example)}
                className="text-sm bg-indigo-50 text-indigo-700 px-3 py-1.5 rounded-full hover:bg-indigo-100 transition-colors"
              >
                {example}
              </button>
            ))}
          </div>
        </div>
      </form>

      {/* Query History */}
      {queryHistory.length > 0 && (
        <div className="mt-6 pt-6 border-t border-gray-200">
          <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            <Clock size={16} />
            Recent Queries
          </h3>
          <div className="space-y-2">
            {queryHistory.map((item, idx) => (
              <div
                key={idx}
                onClick={() => setQuery(item.query)}
                className="flex items-center justify-between bg-gray-50 px-4 py-2 rounded-lg cursor-pointer hover:bg-gray-100 transition-colors"
              >
                <span className="text-sm text-gray-700">{item.query}</span>
                <span className="text-xs text-gray-500">
                  {item.duration.toFixed(0)}ms
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default QueryPanel;
