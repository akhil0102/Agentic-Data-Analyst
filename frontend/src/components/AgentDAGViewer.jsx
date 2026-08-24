import React from 'react';
import { Cpu, CheckCircle2, Loader2, AlertCircle, ArrowRight, ShieldCheck, PieChart, TrendingUp, CpuIcon, Layers, BarChart3, AlertOctagon, GitBranch, FileText } from 'lucide-react';

const AGENT_NODES = [
  { id: 'orchestrator', label: '1. Orchestrator', category: 'Core', icon: Cpu },
  { id: 'business_analyst', label: '2. Business Analyst', category: 'Core', icon: Layers },
  { id: 'data_intelligence', label: '3. Data Intelligence', category: 'Core', icon: GitBranch },
  { id: 'data_quality', label: '4. Data Quality & Prep', category: 'Core', icon: ShieldCheck },
  { id: 'analysis_planner', label: '5. Analysis Planner', category: 'Core', icon: CpuIcon },
  { id: 'stats_eda', label: '6. Stats & EDA Analyst', category: 'Core', icon: BarChart3 },
  { id: 'advanced_router', label: '7. Specialist Router', category: 'Core', icon: GitBranch },
  { id: 'ml_worker', label: 'ML Specialist', category: 'Specialist', icon: Cpu },
  { id: 'time_series_worker', label: 'Time-Series Specialist', category: 'Specialist', icon: TrendingUp },
  { id: 'clustering_worker', label: 'Clustering Specialist', category: 'Specialist', icon: PieChart },
  { id: 'anomaly_worker', label: 'Anomaly Specialist', category: 'Specialist', icon: AlertOctagon },
  { id: 'causal_worker', label: 'Causal Specialist', category: 'Specialist', icon: GitBranch },
  { id: 'visualization_worker', label: 'Visualization Worker', category: 'Specialist', icon: BarChart3 },
  { id: 'insight_recommendation', label: '8. Insight & Action', category: 'Core', icon: ShieldCheck },
  { id: 'validator', label: '9. Critic / Validator', category: 'Core', icon: ShieldCheck },
  { id: 'report_worker', label: '10. Report Worker', category: 'Specialist', icon: FileText },
];

export default function AgentDAGViewer({ currentStep, activeWorkers = [], logs = [] }) {
  const getStepStatus = (nodeId) => {
    const logIndex = logs.findIndex(l => l.step === nodeId || l.agent?.toLowerCase().includes(nodeId.replace('_worker', '')));
    if (currentStep === nodeId) return 'running';
    if (logIndex !== -1) return 'completed';
    return 'idle';
  };

  return (
    <div className="glass-panel rounded-2xl p-6 border border-slate-800 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Cpu className="w-5 h-5 text-indigo-400" />
            LangGraph Multi-Agent Execution Graph (DAG)
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">
            Real-time pipeline monitoring across 8 Core Agents & 7 Dynamic Specialist Workers
          </p>
        </div>

        <div className="flex items-center space-x-4 text-xs">
          <div className="flex items-center gap-1.5 text-slate-400">
            <span className="w-2.5 h-2.5 rounded-full bg-slate-700"></span> Idle
          </div>
          <div className="flex items-center gap-1.5 text-indigo-400">
            <span className="w-2.5 h-2.5 rounded-full bg-indigo-500 animate-ping"></span> Active Node
          </div>
          <div className="flex items-center gap-1.5 text-emerald-400">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span> Completed
          </div>
        </div>
      </div>

      {/* Visual DAG Nodes Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-3">
        {AGENT_NODES.map((node) => {
          const status = getStepStatus(node.id);
          const Icon = node.icon;

          return (
            <div
              key={node.id}
              className={`p-3 rounded-xl border transition-all flex flex-col justify-between ${
                status === 'running'
                  ? 'bg-indigo-600/20 border-indigo-500 shadow-lg shadow-indigo-500/20 ring-1 ring-indigo-500'
                  : status === 'completed'
                  ? 'bg-slate-900/80 border-emerald-500/40 text-slate-200'
                  : 'bg-slate-900/40 border-slate-800 text-slate-500 opacity-60'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <Icon className={`w-4 h-4 ${
                  status === 'running' ? 'text-indigo-400 animate-spin' :
                  status === 'completed' ? 'text-emerald-400' : 'text-slate-500'
                }`} />
                {status === 'running' && <Loader2 className="w-3.5 h-3.5 text-indigo-400 animate-spin" />}
                {status === 'completed' && <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />}
              </div>

              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block tracking-wider">
                  {node.category}
                </span>
                <span className={`text-xs font-semibold block leading-tight ${
                  status === 'running' ? 'text-white' : status === 'completed' ? 'text-slate-200' : 'text-slate-400'
                }`}>
                  {node.label}
                </span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Execution Console Logs */}
      {logs.length > 0 && (
        <div className="bg-slate-950 rounded-xl p-4 border border-slate-800/80 font-mono text-xs max-h-48 overflow-y-auto space-y-1.5">
          <div className="text-[11px] font-bold text-slate-500 uppercase tracking-wider mb-2">
            Execution Log Stream
          </div>
          {logs.map((log, idx) => (
            <div key={idx} className="flex items-start gap-2 text-slate-300">
              <span className="text-slate-500 text-[10px]">[{new Date().toLocaleTimeString()}]</span>
              <span className="text-indigo-400 font-semibold font-mono">[{log.agent || log.step}]:</span>
              <span className="text-slate-300">{log.message || log.text}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
