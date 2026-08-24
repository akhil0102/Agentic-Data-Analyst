import React, { useState } from 'react';
import { Code2, Play, Terminal, Image, CheckCircle, AlertCircle, Copy, Clock, Download, Maximize2, X } from 'lucide-react';

export default function CodeSandboxView({ codeBlocks = [], datasetPath, sessionId }) {
  const [selectedBlockIdx, setSelectedBlockIdx] = useState(0);
  const [editedCode, setEditedCode] = useState('');
  const [executing, setExecuting] = useState(false);
  const [customResult, setCustomResult] = useState(null);
  const [activeModalPlot, setActiveModalPlot] = useState(null);

  const activeBlock = codeBlocks[selectedBlockIdx] || null;

  React.useEffect(() => {
    if (activeBlock) {
      setEditedCode(activeBlock.code || '');
      setCustomResult(null);
    }
  }, [selectedBlockIdx, codeBlocks]);

  const handleReExecute = async () => {
    setExecuting(true);
    try {
      const res = await fetch('/api/re-execute-code', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId || 'default',
          code: editedCode,
          dataset_path: datasetPath
        })
      });
      const data = await res.json();
      setCustomResult(data);
    } catch (err) {
      setCustomResult({
        status: 'error',
        stderr: err.message,
        stdout: '',
        plots: []
      });
    } finally {
      setExecuting(false);
    }
  };

  const downloadPlot = (plot) => {
    const link = document.createElement('a');
    link.href = `data:image/png;base64,${plot.image_b64}`;
    link.download = `${plot.title || 'chart'}.png`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  if (codeBlocks.length === 0) {
    return (
      <div className="glass-panel rounded-2xl p-12 text-center border border-slate-800">
        <Code2 className="w-12 h-12 text-slate-600 mx-auto mb-3" />
        <h3 className="text-sm font-bold text-slate-300">No Python Code Generated Yet</h3>
        <p className="text-xs text-slate-500 mt-1">Run an analytical query to view and interactively edit agent-generated Python code.</p>
      </div>
    );
  }

  const currentOutput = customResult || {
    stdout: activeBlock?.stdout || '',
    stderr: activeBlock?.stderr || '',
    plots: activeBlock?.plots || [],
    status: activeBlock?.status || 'success'
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
      {/* Code Block Selector Sidebar */}
      <div className="lg:col-span-4 glass-panel rounded-2xl p-4 border border-slate-800 space-y-2">
        <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-3 px-2">
          Generated Code Snippets ({codeBlocks.length})
        </h3>
        {codeBlocks.map((block, idx) => (
          <button
            key={idx}
            onClick={() => setSelectedBlockIdx(idx)}
            className={`w-full text-left p-3 rounded-xl border transition-all flex items-center justify-between ${
              selectedBlockIdx === idx
                ? 'bg-indigo-600/20 border-indigo-500 text-white'
                : 'bg-slate-900/40 border-slate-800/80 text-slate-300 hover:border-slate-700'
            }`}
          >
            <div>
              <div className="text-xs font-bold">{block.title || `Block #${idx + 1}`}</div>
              <div className="text-[11px] text-slate-400 mt-0.5">{block.agent}</div>
            </div>
            {block.plots?.length > 0 && (
              <span className="px-1.5 py-0.5 text-[10px] bg-violet-500/20 text-violet-300 rounded border border-violet-500/30">
                {block.plots.length} plot{block.plots.length > 1 ? 's' : ''}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Main Interactive Code Workspace */}
      <div className="lg:col-span-8 space-y-4">
        <div className="glass-panel rounded-2xl p-6 border border-slate-800 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Code2 className="w-5 h-5 text-indigo-400" />
              <h3 className="text-sm font-bold text-white">
                {activeBlock?.title || 'Interactive Code Editor'}
              </h3>
            </div>

            <button
              onClick={handleReExecute}
              disabled={executing}
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-xs font-semibold shadow-lg shadow-indigo-600/30 flex items-center gap-2 transition-all disabled:opacity-50"
            >
              <Play className={`w-3.5 h-3.5 ${executing ? 'animate-spin' : ''}`} />
              {executing ? 'Executing Python...' : 'Re-Execute Code'}
            </button>
          </div>

          <div className="relative border border-slate-800 rounded-xl overflow-hidden bg-slate-950 font-mono text-xs">
            <textarea
              value={editedCode}
              onChange={(e) => setEditedCode(e.target.value)}
              rows={12}
              className="w-full p-4 bg-transparent text-slate-200 focus:outline-none resize-none leading-relaxed"
            />
          </div>
        </div>

        {/* Output Console & Captured Plots */}
        <div className="glass-panel rounded-2xl p-6 border border-slate-800 space-y-4">
          <div className="flex items-center gap-2 border-b border-slate-800 pb-3">
            <Terminal className="w-4 h-4 text-emerald-400" />
            <h4 className="text-xs font-bold text-white uppercase tracking-wider">Execution Output & Terminal Logs</h4>
            <span className={`ml-auto px-2 py-0.5 text-[10px] rounded border font-semibold ${
              currentOutput.status === 'success' ? 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30' : 'bg-rose-500/10 text-rose-300 border-rose-500/30'
            }`}>
              {currentOutput.status}
            </span>
          </div>

          {currentOutput.stdout && (
            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 font-mono text-xs text-slate-300 whitespace-pre-wrap leading-relaxed max-h-48 overflow-y-auto">
              {currentOutput.stdout}
            </div>
          )}

          {currentOutput.stderr && (
            <div className="bg-rose-950/40 p-4 rounded-xl border border-rose-900/60 font-mono text-xs text-rose-300 whitespace-pre-wrap">
              {currentOutput.stderr}
            </div>
          )}

          {/* Captured Seaborn / Matplotlib Figures */}
          {currentOutput.plots?.length > 0 && (
            <div className="space-y-3 pt-2">
              <h5 className="text-xs font-bold text-slate-300 flex items-center gap-2">
                <Image className="w-4 h-4 text-indigo-400" />
                Rendered Visual Graphs & Charts ({currentOutput.plots.length})
              </h5>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {currentOutput.plots.map((plot, idx) => (
                  <div key={idx} className="bg-slate-900 border border-slate-800 rounded-xl p-3 space-y-2 group relative">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-semibold text-slate-200 truncate max-w-[200px]">{plot.title || `Plot #${idx + 1}`}</span>
                      <div className="flex items-center gap-1">
                        <button
                          onClick={() => setActiveModalPlot(plot)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-colors"
                          title="Zoom Full Screen"
                        >
                          <Maximize2 className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => downloadPlot(plot)}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-colors"
                          title="Download PNG"
                        >
                          <Download className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>

                    <div className="rounded-lg overflow-hidden bg-slate-950 flex items-center justify-center cursor-pointer" onClick={() => setActiveModalPlot(plot)}>
                      <img
                        src={`data:image/png;base64,${plot.image_b64}`}
                        alt={plot.title}
                        className="w-full object-contain max-h-64 hover:scale-102 transition-transform"
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* FULL SCREEN ZOOM MODAL */}
      {activeModalPlot && (
        <div className="fixed inset-0 z-50 bg-slate-950/90 backdrop-blur-md flex items-center justify-center p-6">
          <div className="max-w-5xl w-full bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl space-y-4 p-6">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Image className="w-4 h-4 text-indigo-400" />
                {activeModalPlot.title || "High-Resolution Visualization"}
              </h3>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => downloadPlot(activeModalPlot)}
                  className="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold rounded-lg flex items-center gap-1.5"
                >
                  <Download className="w-3.5 h-3.5" /> Download Chart PNG
                </button>
                <button
                  onClick={() => setActiveModalPlot(null)}
                  className="p-1.5 bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white rounded-lg"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            <div className="flex items-center justify-center bg-slate-950 rounded-xl p-4 max-h-[75vh] overflow-auto">
              <img
                src={`data:image/png;base64,${activeModalPlot.image_b64}`}
                alt={activeModalPlot.title}
                className="max-w-full max-h-[70vh] object-contain rounded-lg shadow-xl"
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
