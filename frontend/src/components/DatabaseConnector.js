import React, { useState } from 'react';
import axios from 'axios';
import { Database, CheckCircle, AlertCircle, Loader } from 'lucide-react';

function DatabaseConnector({ apiBase, onSchemaDiscovered, schema }) {
  const [connectionString, setConnectionString] = useState('sqlite:///./demo_employees.db');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  const handleConnect = async () => {
    setLoading(true);
    setError(null);
    setSuccess(false);

    try {
      const response = await axios.post(`${apiBase}/api/ingest/database`, {
        connection_string: connectionString
      });
      
      setSuccess(true);
      onSchemaDiscovered(response.data.schema);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Connection failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center gap-3 mb-6">
        <Database className="text-indigo-600" size={28} />
        <h2 className="text-2xl font-bold text-gray-900">Database Connection</h2>
      </div>

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Connection String
          </label>
          <input
            type="text"
            value={connectionString}
            onChange={(e) => setConnectionString(e.target.value)}
            placeholder="sqlite:///./demo_employees.db"
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
          />
          <p className="mt-2 text-xs text-gray-500">
            Examples: sqlite:///./demo.db | postgresql://user:pass@localhost/db | mysql://user:pass@localhost/db
          </p>
        </div>

        <button
          onClick={handleConnect}
          disabled={loading || !connectionString}
          className="w-full bg-indigo-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loader className="animate-spin" size={20} />
              Connecting...
            </>
          ) : (
            <>
              <Database size={20} />
              Connect & Discover Schema
            </>
          )}
        </button>

        {error && (
          <div className="flex items-start gap-2 p-4 bg-red-50 border border-red-200 rounded-lg">
            <AlertCircle className="text-red-600 flex-shrink-0 mt-0.5" size={20} />
            <div className="text-sm text-red-800">{error}</div>
          </div>
        )}

        {success && (
          <div className="flex items-start gap-2 p-4 bg-green-50 border border-green-200 rounded-lg">
            <CheckCircle className="text-green-600 flex-shrink-0 mt-0.5" size={20} />
            <div className="text-sm text-green-800">
              Successfully connected and discovered schema!
            </div>
          </div>
        )}
      </div>

      {/* Schema Visualization */}
      {schema && (
        <div className="mt-6 pt-6 border-t border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Discovered Schema</h3>
          <div className="space-y-4">
            {Object.entries(schema.tables || {}).map(([tableName, tableInfo]) => (
              <div key={tableName} className="bg-gray-50 rounded-lg p-4">
                <h4 className="font-semibold text-indigo-600 mb-2">📊 {tableName}</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
                  {tableInfo.columns.map((col, idx) => (
                    <div key={idx} className="text-sm bg-white px-3 py-2 rounded border border-gray-200">
                      <span className="font-medium text-gray-900">{col.name}</span>
                      <span className="text-gray-500 ml-2">({col.type})</span>
                      {tableInfo.primary_key?.includes(col.name) && (
                        <span className="ml-2 text-xs bg-yellow-100 text-yellow-800 px-2 py-0.5 rounded">PK</span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default DatabaseConnector;
