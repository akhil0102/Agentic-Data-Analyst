import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import DatasetUpload from './components/DatasetUpload';
import DataProfiler from './components/DataProfiler';
import AgentDAGViewer from './components/AgentDAGViewer';
import CodeSandboxView from './components/CodeSandboxView';
import ScenarioSimulator from './components/ScenarioSimulator';
import ReportViewer from './components/ReportViewer';
import AuthModal from './components/AuthModal';
import { Send, Bot, Sparkles, Play, Database, FileSpreadsheet, Wand2 } from 'lucide-react';

export default function App() {
  const [activeTab, setActiveTab] = useState('analysis');
  const [datasetMeta, setDatasetMeta] = useState(null);
  const [question, setQuestion] = useState('Why did our revenue dip in Q3 and what features correlate with the drop?');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isEnhancing, setIsEnhancing] = useState(false);

  // Auth State
  const [user, setUser] = useState(null);
  const [showAuthModal, setShowAuthModal] = useState(false);

  // State collected during LangGraph SSE stream
  const [currentStep, setCurrentStep] = useState('idle');
  const [logs, setLogs] = useState([]);
  const [codeBlocks, setCodeBlocks] = useState([]);
  const [visualizations, setVisualizations] = useState([]);
  const [insights, setInsights] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [validation, setValidation] = useState({});
  const [finalReport, setFinalReport] = useState(null);

  useEffect(() => {
    // Check saved user info in localStorage
    const savedUser = localStorage.getItem('user_info');
    if (savedUser) {
      try { setUser(JSON.parse(savedUser)); } catch (e) {}
    }

    // Load default sample dataset on startup
    fetch('/api/datasets/sample?type=sales', { method: 'POST' })
      .then(res => res.json())
      .then(data => setDatasetMeta(data))
      .catch(err => console.error("Error loading default dataset:", err));
  }, []);

  const handleDatasetLoaded = (data) => {
    setDatasetMeta(data);
    const fname = (data?.filename || '').toLowerCase();
    const cols = (data?.profile?.columns || []).map(c => String(c).toLowerCase());
    if (fname.includes('bank') || cols.includes('y') || cols.includes('deposit')) {
      setQuestion("What customer demographics (age, job, balance) drive term deposit subscriptions ('y')?");
    } else if (fname.includes('sales') || cols.includes('revenue')) {
      setQuestion("What key features drive total revenue and customer order value?");
    } else if (cols.length > 0) {
      setQuestion(`What key patterns, correlations, and anomalies exist across ${cols.slice(0, 4).join(', ')}?`);
    }
  };

  const handleEnhancePrompt = async () => {
    if (!question.trim() || isEnhancing) return;
    setIsEnhancing(true);
    try {
      const res = await fetch('/api/enhance-prompt', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
      });
      const data = await res.json();
      if (data.enhanced_prompt) {
        setQuestion(data.enhanced_prompt);
      }
    } catch (err) {
      console.error("Error enhancing prompt:", err);
    } finally {
      setIsEnhancing(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_info');
    setUser(null);
  };

  const runAnalysis = async () => {
    if (!question.trim() || isAnalyzing) return;

    setIsAnalyzing(true);
    setCurrentStep('orchestrator');
    setLogs([]);
    setCodeBlocks([]);
    setVisualizations([]);
    setInsights([]);
    setRecommendations([]);
    setValidation({});
    setFinalReport(null);

    const sessionId = datasetMeta?.session_id || 'default_session';
    const datasetPath = datasetMeta?.file_path || '';

    try {
      const response = await fetch('/api/analyze/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          question: question,
          dataset_path: datasetPath
        })
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const eventStr = line.replace('data: ', '').trim();
            try {
              const event = JSON.parse(eventStr);
              handleSSEEvent(event);
            } catch (e) {
              console.error("Error parsing SSE event:", e);
            }
          }
        }
      }
    } catch (err) {
      console.error("SSE Connection Error:", err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleSSEEvent = (event) => {
    const { type, step, message, state } = event;

    if (step) setCurrentStep(step);

    if (message) {
      setLogs(prev => [...prev, {
        step,
        agent: message.split(':')[0] || step,
        message,
        timestamp: new Date().toLocaleTimeString()
      }]);
    }

    if (state?.code_blocks) setCodeBlocks(state.code_blocks);
    if (state?.visualizations) setVisualizations(state.visualizations);
    if (state?.insights) setInsights(state.insights);
    if (state?.recommendations) setRecommendations(state.recommendations);
    if (state?.validation) setValidation(state.validation);
    if (state?.final_report) setFinalReport(state.final_report);

    if (type === 'done' && state?.full_state) {
      setCurrentStep('finished');
      const fs = state.full_state;
      if (fs.code_blocks) setCodeBlocks(fs.code_blocks);
      if (fs.visualizations) setVisualizations(fs.visualizations);
      if (fs.insights) setInsights(fs.insights);
      if (fs.recommendations) setRecommendations(fs.recommendations);
      if (fs.validation) setValidation(fs.validation);
      if (fs.final_report) setFinalReport(fs.final_report);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        datasetInfo={datasetMeta?.profile}
        user={user}
        onOpenAuth={() => setShowAuthModal(true)}
        onLogout={handleLogout}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto p-6 space-y-6">
        {/* Dataset Selection Header */}
        <DatasetUpload
          datasetMeta={datasetMeta}
          onDatasetLoaded={handleDatasetLoaded}
          isAnalyzing={isAnalyzing}
        />

        {/* Query Input Box with AI Prompt Enhancer */}
        <div className="glass-panel rounded-2xl p-4 border border-slate-800 flex items-center gap-3">
          <div className="h-10 w-10 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center shrink-0">
            <Bot className="w-5 h-5 text-indigo-400" />
          </div>
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask your data analysis question (e.g., 'What features drive customer churn?')..."
            className="flex-1 bg-transparent border-none text-sm text-white placeholder-slate-500 focus:outline-none"
            onKeyDown={(e) => e.key === 'Enter' && runAnalysis()}
          />

          <button
            onClick={handleEnhancePrompt}
            disabled={isEnhancing || !question.trim()}
            className="px-3 py-2 bg-slate-900 hover:bg-slate-800 border border-slate-800 text-indigo-300 text-xs font-semibold rounded-xl flex items-center gap-1.5 transition-all"
            title="Enhance prompt with AI data science structure"
          >
            <Wand2 className={`w-3.5 h-3.5 text-indigo-400 ${isEnhancing ? 'animate-spin' : ''}`} />
            {isEnhancing ? 'Enhancing...' : 'AI Enhance Prompt'}
          </button>

          <button
            onClick={runAnalysis}
            disabled={isAnalyzing || !question.trim()}
            className="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs rounded-xl shadow-lg shadow-indigo-600/30 flex items-center gap-2 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Play className={`w-3.5 h-3.5 ${isAnalyzing ? 'animate-spin' : ''}`} />
            {isAnalyzing ? 'Analyzing Data...' : 'Run Multi-Agent Analysis'}
          </button>
        </div>

        {/* Main Active Tab Content */}
        {activeTab === 'analysis' && (
          <AgentDAGViewer
            currentStep={currentStep}
            logs={logs}
            isAnalyzing={isAnalyzing}
            onViewCode={() => setActiveTab('code')}
            onViewReport={() => setActiveTab('report')}
          />
        )}

        {activeTab === 'profiler' && (
          <DataProfiler profile={datasetMeta?.profile} />
        )}

        {activeTab === 'code' && (
          <CodeSandboxView
            codeBlocks={codeBlocks}
            datasetPath={datasetMeta?.file_path}
            sessionId={datasetMeta?.session_id}
          />
        )}

        {activeTab === 'scenario' && (
          <ScenarioSimulator
            datasetPath={datasetMeta?.file_path}
            sessionId={datasetMeta?.session_id}
          />
        )}

        {activeTab === 'report' && (
          <ReportViewer
            report={finalReport}
            insights={insights}
            recommendations={recommendations}
            validation={validation}
            visualizations={visualizations}
          />
        )}
      </main>

      {/* AUTH MODAL */}
      <AuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onAuthSuccess={(userData) => setUser(userData)}
      />
    </div>
  );
}
