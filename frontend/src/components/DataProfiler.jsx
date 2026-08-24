import React, { useState, useEffect } from 'react';
import { Database, Hash, Type, Calendar, AlertTriangle, CheckCircle, Search, ChevronLeft, ChevronRight, Table } from 'lucide-react';

export default function DataProfiler({ profile }) {
  const [fullRows, setFullRows] = useState([]);
  const [totalRows, setTotalRows] = useState(0);
  const [totalCols, setTotalCols] = useState(0);
  const [columnsList, setColumnsList] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);
  const [loadingRows, setLoadingRows] = useState(false);

  const sessionId = profile?.session_id || 'default_session';

  useEffect(() => {
    if (profile) {
      fetchFullRows();
    }
  }, [profile]);

  const fetchFullRows = async () => {
    setLoadingRows(true);
    try {
      const res = await fetch(`/api/datasets/${sessionId}/rows?limit=10000`);
      if (res.ok) {
        const data = await res.json();
        setFullRows(data.rows || []);
        setTotalRows(data.total_rows || 0);
        setTotalCols(data.total_cols || 0);
        setColumnsList(data.columns || []);
      }
    } catch (err) {
      console.error("Error fetching full dataset rows:", err);
    } finally {
      setLoadingRows(false);
    }
  };

  if (!profile) {
    return (
      <div className="glass-panel rounded-2xl p-12 text-center border border-slate-800">
        <Database className="w-12 h-12 text-slate-600 mx-auto mb-3" />
        <h3 className="text-sm font-bold text-slate-300">No Active Dataset Loaded</h3>
        <p className="text-xs text-slate-500 mt-1">Upload a dataset or select a sample dataset above to view schema profiling.</p>
      </div>
    );
  }

  const { filename, rows, cols, columns, head, numeric_columns, categorical_columns, date_columns, total_missing_values, duplicate_rows } = profile;

  // Filter rows by search term
  const filteredRows = fullRows.filter(row => {
    if (!searchTerm.trim()) return true;
    const term = searchTerm.toLowerCase();
    return Object.values(row).some(val => 
      val !== null && val !== undefined && String(val).toLowerCase().includes(term)
    );
  });

  // Calculate pagination
  const totalFilteredPages = Math.ceil(filteredRows.length / pageSize) || 1;
  const startIndex = (currentPage - 1) * pageSize;
  const paginatedRows = filteredRows.slice(startIndex, startIndex + pageSize);

  const handlePageChange = (newPage) => {
    if (newPage >= 1 && newPage <= totalFilteredPages) {
      setCurrentPage(newPage);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Stat Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        <div className="glass-card rounded-xl p-4 border border-slate-800">
          <span className="text-xs text-slate-400 font-medium">Filename</span>
          <div className="text-sm font-bold text-white truncate mt-1">{filename}</div>
        </div>

        <div className="glass-card rounded-xl p-4 border border-slate-800">
          <span className="text-xs text-slate-400 font-medium">Total Dataset Size</span>
          <div className="text-sm font-bold text-indigo-400 mt-1">{(totalRows || rows).toLocaleString()} rows × {totalCols || cols} cols</div>
        </div>

        <div className="glass-card rounded-xl p-4 border border-slate-800">
          <span className="text-xs text-slate-400 font-medium">Numeric Columns</span>
          <div className="text-sm font-bold text-emerald-400 mt-1">{numeric_columns?.length || 0} Columns</div>
        </div>

        <div className="glass-card rounded-xl p-4 border border-slate-800">
          <span className="text-xs text-slate-400 font-medium">Categorical & Dates</span>
          <div className="text-sm font-bold text-violet-400 mt-1">{(categorical_columns?.length || 0) + (date_columns?.length || 0)} Columns</div>
        </div>

        <div className="glass-card rounded-xl p-4 border border-slate-800">
          <span className="text-xs text-slate-400 font-medium">Hygiene Status</span>
          <div className="text-sm font-bold text-slate-200 mt-1 flex items-center gap-1.5">
            {total_missing_values === 0 && duplicate_rows === 0 ? (
              <span className="text-emerald-400 flex items-center gap-1"><CheckCircle className="w-4 h-4" /> Pristine</span>
            ) : (
              <span className="text-amber-400 flex items-center gap-1"><AlertTriangle className="w-4 h-4" /> {total_missing_values} Missing</span>
            )}
          </div>
        </div>
      </div>

      {/* Columns Schema Grid */}
      <div className="glass-panel rounded-2xl p-6 border border-slate-800">
        <h3 className="text-sm font-bold text-white mb-4 flex items-center gap-2">
          <Database className="w-4 h-4 text-indigo-400" />
          Column Schema & Statistical Properties ({columns?.length} Columns)
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {columns?.map((col) => (
            <div key={col.name} className="glass-card rounded-xl p-4 border border-slate-800/80 hover:border-indigo-500/40">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  {col.type === 'numeric' && <Hash className="w-4 h-4 text-emerald-400" />}
                  {col.type === 'categorical' && <Type className="w-4 h-4 text-violet-400" />}
                  {col.type === 'date' && <Calendar className="w-4 h-4 text-amber-400" />}
                  <span className="text-xs font-bold text-white truncate max-w-[140px]">{col.name}</span>
                </div>
                <span className={`px-2 py-0.5 text-[10px] font-semibold rounded-md border ${
                  col.type === 'numeric' ? 'bg-emerald-500/10 text-emerald-300 border-emerald-500/20' :
                  col.type === 'categorical' ? 'bg-violet-500/10 text-violet-300 border-violet-500/20' :
                  'bg-amber-500/10 text-amber-300 border-amber-500/20'
                }`}>
                  {col.type}
                </span>
              </div>

              <div className="text-[11px] space-y-1 text-slate-400">
                <div className="flex justify-between">
                  <span>Unique Values:</span>
                  <span className="text-slate-200 font-mono">{col.unique_count}</span>
                </div>
                <div className="flex justify-between">
                  <span>Missing Rate:</span>
                  <span className={col.missing_pct > 0 ? "text-amber-400 font-mono font-semibold" : "text-slate-200 font-mono"}>
                    {col.missing_pct}% ({col.missing_count})
                  </span>
                </div>

                {col.type === 'numeric' && col.mean !== undefined && (
                  <div className="pt-2 border-t border-slate-800/80 grid grid-cols-3 text-[10px] text-center gap-1 font-mono">
                    <div className="bg-slate-900/60 p-1 rounded">
                      <span className="text-slate-500 block">Min</span>
                      <span className="text-slate-200">{col.min}</span>
                    </div>
                    <div className="bg-slate-900/60 p-1 rounded">
                      <span className="text-slate-500 block">Mean</span>
                      <span className="text-slate-200">{col.mean}</span>
                    </div>
                    <div className="bg-slate-900/60 p-1 rounded">
                      <span className="text-slate-500 block">Max</span>
                      <span className="text-slate-200">{col.max}</span>
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* FULL DATASET EXPLORER TABLE GRID */}
      <div className="glass-panel rounded-2xl p-6 border border-slate-800 overflow-hidden space-y-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Table className="w-4 h-4 text-indigo-400" />
              Full Dataset Explorer ({filteredRows.length.toLocaleString()} Records)
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Browse, search, and inspect all rows and columns in <span className="font-semibold text-slate-200">{filename}</span>
            </p>
          </div>

          <div className="flex items-center gap-3">
            {/* Search Bar */}
            <div className="relative">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                placeholder="Search across all data..."
                value={searchTerm}
                onChange={(e) => {
                  setSearchTerm(e.target.value);
                  setCurrentPage(1);
                }}
                className="bg-slate-900/80 border border-slate-800 text-slate-200 text-xs rounded-xl pl-9 pr-4 py-2 focus:outline-none focus:border-indigo-500 w-60"
              />
            </div>

            {/* Page Size Select */}
            <select
              value={pageSize}
              onChange={(e) => {
                setPageSize(Number(e.target.value));
                setCurrentPage(1);
              }}
              className="bg-slate-900/80 border border-slate-800 text-slate-300 text-xs rounded-xl px-3 py-2 focus:outline-none focus:border-indigo-500 cursor-pointer"
            >
              <option value={15}>15 per page</option>
              <option value={25}>25 per page</option>
              <option value={50}>50 per page</option>
              <option value={100}>100 per page</option>
              <option value={500}>500 per page</option>
            </select>
          </div>
        </div>

        {/* Interactive Data Table Grid */}
        <div className="overflow-x-auto border border-slate-800 rounded-xl bg-slate-950/60 max-h-[550px] overflow-y-auto">
          <table className="w-full text-left text-xs font-mono border-collapse">
            <thead className="sticky top-0 z-10 bg-slate-900 text-slate-300 border-b border-slate-800">
              <tr>
                <th className="px-3 py-3 font-semibold text-slate-500 border-r border-slate-800/80 text-center w-12">#</th>
                {(columnsList.length > 0 ? columnsList : (head?.[0] ? Object.keys(head[0]) : [])).map((colName) => (
                  <th key={colName} className="px-4 py-3 font-bold text-slate-200 border-r border-slate-800/80 whitespace-nowrap">
                    {colName}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {paginatedRows.length > 0 ? (
                paginatedRows.map((row, idx) => (
                  <tr key={idx} className="hover:bg-slate-900/60 transition-colors">
                    <td className="px-3 py-2 text-slate-500 font-mono text-center border-r border-slate-800/40 text-[11px]">
                      {startIndex + idx + 1}
                    </td>
                    {(columnsList.length > 0 ? columnsList : Object.keys(row)).map((colKey) => (
                      <td key={colKey} className="px-4 py-2 border-r border-slate-800/40 whitespace-nowrap max-w-xs truncate text-[11px]">
                        {row[colKey] !== null && row[colKey] !== undefined ? String(row[colKey]) : <span className="text-slate-600 italic">null</span>}
                      </td>
                    ))}
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={100} className="px-4 py-8 text-center text-slate-500">
                    {loadingRows ? "Loading full dataset records..." : "No matching records found."}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Control Footer */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-slate-400 pt-2">
          <div>
            Showing <span className="font-bold text-white">{filteredRows.length > 0 ? startIndex + 1 : 0}</span> to <span className="font-bold text-white">{Math.min(startIndex + pageSize, filteredRows.length)}</span> of <span className="font-bold text-white">{filteredRows.length.toLocaleString()}</span> entries
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => handlePageChange(currentPage - 1)}
              disabled={currentPage === 1}
              className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-800 disabled:opacity-40 disabled:cursor-not-allowed text-slate-300"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <span className="text-xs font-semibold text-slate-300 px-3">
              Page {currentPage} of {totalFilteredPages}
            </span>
            <button
              onClick={() => handlePageChange(currentPage + 1)}
              disabled={currentPage === totalFilteredPages}
              className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-800 disabled:opacity-40 disabled:cursor-not-allowed text-slate-300"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
