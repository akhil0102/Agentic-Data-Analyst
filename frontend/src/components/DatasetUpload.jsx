import React, { useState } from 'react';
import { Upload, FileSpreadsheet, Sparkles, AlertCircle, CheckCircle2, FileCheck, Database, Terminal } from 'lucide-react';

export default function DatasetUpload({ datasetMeta, onDatasetLoaded, isAnalyzing }) {
  const [loading, setLoading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState(null);
  const [showSqlModal, setShowSqlModal] = useState(false);
  const [sqlQuery, setSqlQuery] = useState('SELECT * FROM sessions LIMIT 100');

  const handleFileUpload = async (file) => {
    setLoading(true);
    setError(null);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch('/api/datasets/upload', {
        method: 'POST',
        body: formData,
      });
      if (!res.ok) throw new Error('Failed to upload file');
      const data = await res.json();
      onDatasetLoaded(data);
    } catch (err) {
      setError(err.message || 'Error uploading file');
    } finally {
      setLoading(false);
    }
  };

  const loadSampleDataset = async (type) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`/api/datasets/sample?type=${type}`, {
        method: 'POST',
      });
      if (!res.ok) throw new Error('Failed to load sample dataset');
      const data = await res.json();
      onDatasetLoaded(data);
    } catch (err) {
      setError(err.message || 'Error loading sample');
    } finally {
      setLoading(false);
    }
  };

  const handleSqlConnect = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('/api/datasets/sql-connect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: sqlQuery })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'SQL connection failed');
      onDatasetLoaded(data);
      setShowSqlModal(false);
    } catch (err) {
      setError(err.message || 'Error running SQL query');
    } finally {
      setLoading(false);
    }
  };

  const activeProfile = datasetMeta?.profile;

  return (
    <div className="glass-panel rounded-2xl p-6 border border-slate-800 shadow-xl space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <FileSpreadsheet className="w-5 h-5 text-indigo-400" />
            Dataset Upload & SQL Database Workspace
          </h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Upload custom CSV/Parquet files, connect SQL databases, or launch pre-built industry datasets
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => setShowSqlModal(true)}
            className="px-3.5 py-2 bg-slate-900 hover:bg-slate-800 border border-slate-800 text-indigo-300 rounded-xl text-xs font-semibold flex items-center gap-2 transition-all shadow-md"
          >
            <Database className="w-3.5 h-3.5 text-indigo-400" />
            Connect SQL DB
          </button>

          {activeProfile && (
            <div className="px-3.5 py-2 bg-emerald-500/10 border border-emerald-500/30 rounded-xl flex items-center gap-2.5 text-emerald-300 shadow-lg shadow-emerald-500/10">
              <FileCheck className="w-4 h-4 text-emerald-400 shrink-0" />
              <div>
                <div className="text-xs font-bold text-emerald-200">
                  Active Dataset: {datasetMeta?.filename || activeProfile?.filename}
                </div>
                <div className="text-[10px] text-emerald-400 font-mono">
                  {activeProfile?.rows?.toLocaleString()} rows × {activeProfile?.cols} cols ({activeProfile?.numeric_columns?.length || 0} numeric, {activeProfile?.categorical_columns?.length || 0} cat)
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Drag & Drop File Zone */}
        <div
          onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
          onDragLeave={() => setDragActive(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragActive(false);
            if (e.dataTransfer.files?.[0]) handleFileUpload(e.dataTransfer.files[0]);
          }}
          className={`md:col-span-2 border-2 border-dashed rounded-xl p-6 text-center transition-all flex flex-col items-center justify-center cursor-pointer ${
            dragActive
              ? 'border-indigo-500 bg-indigo-500/10'
              : 'border-slate-800 hover:border-slate-700 bg-slate-900/40'
          }`}
        >
          <input
            type="file"
            accept=".csv,.xlsx,.xls,.parquet"
            onChange={(e) => e.target.files?.[0] && handleFileUpload(e.target.files[0])}
            className="hidden"
            id="dataset-input"
          />
          <label htmlFor="dataset-input" className="cursor-pointer flex flex-col items-center">
            <div className="h-12 w-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center mb-3">
              <Upload className="w-6 h-6 text-indigo-400" />
            </div>
            <p className="text-sm font-semibold text-slate-200">
              Drag & Drop your CSV file here or <span className="text-indigo-400 hover:underline">browse</span>
            </p>
            <p className="text-xs text-slate-500 mt-1">Supports CSV, Excel (.xlsx), Parquet up to 50MB</p>
          </label>
        </div>

        {/* Quick Sample Presets */}
        <div className="bg-slate-900/60 rounded-xl p-4 border border-slate-800/80 flex flex-col justify-between">
          <div>
            <span className="text-xs font-bold text-slate-400 uppercase tracking-wider block mb-2">
              Instant Sample Datasets
            </span>
            <div className="space-y-2">
              <button
                onClick={() => loadSampleDataset('sales')}
                disabled={loading || isAnalyzing}
                className="w-full text-left p-2.5 rounded-lg bg-slate-800/60 hover:bg-slate-800 border border-slate-700/60 transition-all flex items-center justify-between group"
              >
                <div>
                  <div className="text-xs font-semibold text-slate-200 group-hover:text-indigo-300">E-Commerce Sales Performance</div>
                  <div className="text-[11px] text-slate-400">500 rows • Revenue, Discount, Region</div>
                </div>
                <Sparkles className="w-4 h-4 text-indigo-400 opacity-0 group-hover:opacity-100 transition-opacity" />
              </button>

              <button
                onClick={() => loadSampleDataset('churn')}
                disabled={loading || isAnalyzing}
                className="w-full text-left p-2.5 rounded-lg bg-slate-800/60 hover:bg-slate-800 border border-slate-700/60 transition-all flex items-center justify-between group"
              >
                <div>
                  <div className="text-xs font-semibold text-slate-200 group-hover:text-indigo-300">Customer Churn Analytics</div>
                  <div className="text-[11px] text-slate-400">500 rows • Tenure, Charges, Contract</div>
                </div>
                <Sparkles className="w-4 h-4 text-indigo-400 opacity-0 group-hover:opacity-100 transition-opacity" />
              </button>
            </div>
          </div>

          {loading && (
            <div className="mt-3 text-xs text-indigo-400 flex items-center gap-2 animate-pulse">
              <Sparkles className="w-3.5 h-3.5 animate-spin" /> Processing & Profiling Dataset...
            </div>
          )}

          {error && (
            <div className="mt-2 text-xs text-rose-400 flex items-center gap-1.5">
              <AlertCircle className="w-3.5 h-3.5" /> {error}
            </div>
          )}
        </div>
      </div>

      {/* SQL CONNECTION MODAL */}
      {showSqlModal && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-md flex items-center justify-center p-6">
          <div className="max-w-lg w-full glass-panel border border-slate-800 rounded-2xl p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Database className="w-4 h-4 text-indigo-400" />
                Connect SQL Database & Execute Query
              </h3>
              <button onClick={() => setShowSqlModal(false)} className="text-slate-400 hover:text-white text-xs">✕</button>
            </div>

            <div className="space-y-3">
              <label className="text-xs font-semibold text-slate-300">SQL Query (DuckDB / SQLite / PostgreSQL)</label>
              <textarea
                value={sqlQuery}
                onChange={(e) => setSqlQuery(e.target.value)}
                rows={4}
                className="w-full bg-slate-950 border border-slate-800 text-xs font-mono rounded-xl p-3 text-slate-200 focus:outline-none focus:border-indigo-500"
              />
              <p className="text-[11px] text-slate-500">Query tables from database.sqlite or in-memory analytics engine.</p>
            </div>

            {error && (
              <div className="p-3 bg-rose-500/10 border border-rose-500/30 rounded-xl text-rose-400 text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" /> {error}
              </div>
            )}

            <div className="flex justify-end gap-2 pt-2">
              <button
                onClick={() => setShowSqlModal(false)}
                className="px-4 py-2 bg-slate-900 border border-slate-800 text-slate-300 text-xs font-semibold rounded-xl"
              >
                Cancel
              </button>
              <button
                onClick={handleSqlConnect}
                disabled={loading}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold rounded-xl flex items-center gap-2"
              >
                <Terminal className="w-3.5 h-3.5" />
                {loading ? 'Executing Query...' : 'Run SQL Query'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
