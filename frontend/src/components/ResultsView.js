import React from 'react';
import { FileText, AlertCircle, Database, Clock, Zap } from 'lucide-react';

function ResultsView({ result }) {
  if (!result) return null;

  if (result.error) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-start gap-3 p-4 bg-red-50 border border-red-200 rounded-lg">
          <AlertCircle className="text-red-600 flex-shrink-0 mt-0.5" size={24} />
          <div>
            <h3 className="font-semibold text-red-900 mb-1">Query Failed</h3>
            <p className="text-sm text-red-800">{result.error}</p>
            {result.query && (
              <p className="text-xs text-red-600 mt-2">Query: "{result.query}"</p>
            )}
          </div>
        </div>
      </div>
    );
  }

  const hasSQL = result.sql_result && result.sql_result.rows && result.sql_result.rows.length > 0;
  const hasDocs = result.doc_hits && result.doc_hits.length > 0;

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      {/* Header with Metrics */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-2xl font-bold text-gray-900">Query Results</h2>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 text-sm">
              <Zap className="text-yellow-500" size={16} />
              <span className="text-gray-600">Source:</span>
              <span className="font-semibold text-indigo-600 capitalize">{result.source}</span>
            </div>
            {result.duration && (
              <div className="flex items-center gap-2 text-sm">
                <Clock className="text-blue-500" size={16} />
                <span className="text-gray-600">{result.duration.toFixed(0)}ms</span>
              </div>
            )}
          </div>
        </div>

        {result.query && (
          <div className="bg-gray-50 px-4 py-3 rounded-lg">
            <p className="text-sm text-gray-600">
              <span className="font-medium">Query:</span> "{result.query}"
            </p>
          </div>
        )}
      </div>

      {/* SQL Results */}
      {hasSQL && (
        <div className="mb-6">
          <div className="flex items-center gap-2 mb-4">
            <Database className="text-indigo-600" size={24} />
            <h3 className="text-lg font-semibold text-gray-900">Database Results</h3>
            <span className="text-sm text-gray-500">({result.sql_result.rows.length} rows)</span>
          </div>

          {result.sql_result.sql && (
            <div className="mb-4 bg-gray-900 text-gray-100 px-4 py-3 rounded-lg overflow-x-auto">
              <code className="text-sm font-mono">{result.sql_result.sql}</code>
            </div>
          )}

          <div className="overflow-x-auto border border-gray-200 rounded-lg">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  {Object.keys(result.sql_result.rows[0]).map((key) => (
                    <th
                      key={key}
                      className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                    >
                      {key}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {result.sql_result.rows.map((row, idx) => (
                  <tr key={idx} className="hover:bg-gray-50">
                    {Object.values(row).map((value, cellIdx) => (
                      <td key={cellIdx} className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {value !== null && value !== undefined ? String(value) : '-'}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Document Results */}
      {hasDocs && (
        <div>
          <div className="flex items-center gap-2 mb-4">
            <FileText className="text-green-600" size={24} />
            <h3 className="text-lg font-semibold text-gray-900">Document Matches</h3>
            <span className="text-sm text-gray-500">({result.doc_hits.length} matches)</span>
          </div>

          <div className="space-y-4">
            {result.doc_hits.map((hit, idx) => (
              <div key={idx} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <FileText className="text-green-600" size={18} />
                    <span className="font-medium text-gray-900">
                      {hit.metadata?.filename || 'Document'}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">
                      Score: {(hit.score * 100).toFixed(1)}%
                    </span>
                  </div>
                </div>
                <p className="text-sm text-gray-700 bg-gray-50 p-3 rounded">
                  {hit.text_preview}
                </p>
                {hit.metadata?.chunk_index !== undefined && (
                  <p className="text-xs text-gray-500 mt-2">
                    Chunk {hit.metadata.chunk_index + 1}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* No Results */}
      {!hasSQL && !hasDocs && (
        <div className="text-center py-12">
          <AlertCircle className="mx-auto text-gray-400 mb-4" size={48} />
          <p className="text-gray-600">No results found for this query.</p>
        </div>
      )}

      {/* Performance Metrics */}
      {result.metrics && (
        <div className="mt-6 pt-6 border-t border-gray-200">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Performance Metrics</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(result.metrics).map(([key, value]) => (
              <div key={key} className="bg-gray-50 px-4 py-3 rounded-lg">
                <p className="text-xs text-gray-500 capitalize">
                  {key.replace(/_/g, ' ')}
                </p>
                <p className="text-lg font-semibold text-gray-900">
                  {typeof value === 'number' ? value.toFixed(2) : value}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default ResultsView;
