import React, { useState } from 'react';
import { Sliders, Play, TrendingUp, TrendingDown, Image, Download, Maximize2, X, RefreshCw } from 'lucide-react';

export default function ScenarioSimulator({ datasetPath, sessionId }) {
  const [priceShift, setPriceShift] = useState(0);
  const [volumeShift, setVolumeShift] = useState(0);
  const [discountShift, setDiscountShift] = useState(0);
  const [marketShock, setMarketShock] = useState(0);
  const [loading, setLoading] = useState(false);
  const [simulationResult, setSimulationResult] = useState(null);
  const [activeModalPlot, setActiveModalPlot] = useState(null);

  const runSimulation = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/simulate-scenario', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId || 'default_session',
          dataset_path: datasetPath,
          price_shift_pct: priceShift,
          volume_shift_pct: volumeShift,
          discount_shift_pct: discountShift,
          market_shock_pct: marketShock
        })
      });
      const data = await res.json();
      setSimulationResult(data);
    } catch (err) {
      console.error("Error running scenario simulation:", err);
    } finally {
      setLoading(false);
    }
  };

  const resetSliders = () => {
    setPriceShift(0);
    setVolumeShift(0);
    setDiscountShift(0);
    setMarketShock(0);
    setSimulationResult(null);
  };

  const downloadPlot = (plot) => {
    const link = document.createElement('a');
    link.href = `data:image/png;base64,${plot.image_b64}`;
    link.download = `${plot.title || 'scenario_forecast'}.png`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="glass-panel rounded-2xl p-6 border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Sliders className="w-5 h-5 text-indigo-400" />
            What-If Counterfactual Scenario Simulator
          </h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Adjust strategic parameters and simulate predicted metric impacts & forecast curves
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={resetSliders}
            className="px-3.5 py-2 bg-slate-900 hover:bg-slate-800 border border-slate-800 text-slate-300 rounded-xl text-xs font-semibold flex items-center gap-2 transition-all"
          >
            <RefreshCw className="w-3.5 h-3.5" /> Reset Sliders
          </button>
          <button
            onClick={runSimulation}
            disabled={loading}
            className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-semibold shadow-lg shadow-emerald-600/30 flex items-center gap-2 transition-all disabled:opacity-50"
          >
            <Play className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            {loading ? 'Simulating...' : 'Run Simulation'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Parameter Controls Slider Panel */}
        <div className="lg:col-span-5 glass-panel rounded-2xl p-6 border border-slate-800 space-y-6">
          <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider">
            Counterfactual Multipliers
          </h3>

          {/* Slider 1: Price Shift */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-200">Price / Rate Shift</span>
              <span className={`font-mono font-bold ${priceShift > 0 ? 'text-emerald-400' : (priceShift < 0 ? 'text-rose-400' : 'text-slate-400')}`}>
                {priceShift > 0 ? `+${priceShift}%` : `${priceShift}%`}
              </span>
            </div>
            <input
              type="range"
              min="-30"
              max="30"
              step="1"
              value={priceShift}
              onChange={(e) => setPriceShift(Number(e.target.value))}
              className="w-full h-2 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-indigo-500"
            />
            <p className="text-[11px] text-slate-500">Simulate price increases or tariff adjustments</p>
          </div>

          {/* Slider 2: Volume Shift */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-200">Demand / Order Volume Shift</span>
              <span className={`font-mono font-bold ${volumeShift > 0 ? 'text-emerald-400' : (volumeShift < 0 ? 'text-rose-400' : 'text-slate-400')}`}>
                {volumeShift > 0 ? `+${volumeShift}%` : `${volumeShift}%`}
              </span>
            </div>
            <input
              type="range"
              min="-30"
              max="30"
              step="1"
              value={volumeShift}
              onChange={(e) => setVolumeShift(Number(e.target.value))}
              className="w-full h-2 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-emerald-500"
            />
            <p className="text-[11px] text-slate-500">Simulate customer adoption or demand contraction</p>
          </div>

          {/* Slider 3: Discount Shift */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-200">Discount Rate Shift</span>
              <span className={`font-mono font-bold ${discountShift > 0 ? 'text-rose-400' : (discountShift < 0 ? 'text-emerald-400' : 'text-slate-400')}`}>
                {discountShift > 0 ? `+${discountShift}%` : `${discountShift}%`}
              </span>
            </div>
            <input
              type="range"
              min="-20"
              max="20"
              step="1"
              value={discountShift}
              onChange={(e) => setDiscountShift(Number(e.target.value))}
              className="w-full h-2 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-amber-500"
            />
            <p className="text-[11px] text-slate-500">Simulate promotional discount expansion or reduction</p>
          </div>

          {/* Slider 4: Market Shock */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="font-semibold text-slate-200">Macroeconomic Market Shock</span>
              <span className={`font-mono font-bold ${marketShock > 0 ? 'text-rose-400' : (marketShock < 0 ? 'text-emerald-400' : 'text-slate-400')}`}>
                {marketShock > 0 ? `-${marketShock}% (Downturn)` : `${Math.abs(marketShock)}% (Surge)`}
              </span>
            </div>
            <input
              type="range"
              min="-20"
              max="20"
              step="1"
              value={marketShock}
              onChange={(e) => setMarketShock(Number(e.target.value))}
              className="w-full h-2 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-rose-500"
            />
            <p className="text-[11px] text-slate-500">Simulate inflation downturn or economic market shocks</p>
          </div>
        </div>

        {/* Right Output Results Panel */}
        <div className="lg:col-span-7 space-y-4">
          <div className="glass-panel rounded-2xl p-6 border border-slate-800 space-y-4 min-h-[380px] flex flex-col justify-between">
            <div>
              <h3 className="text-sm font-bold text-white mb-2">Simulated Outcome & Counterfactual Log</h3>
              
              {simulationResult ? (
                <div className="space-y-4">
                  <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 font-mono text-xs text-slate-300 whitespace-pre-wrap leading-relaxed">
                    {simulationResult.stdout || "Simulation executed."}
                  </div>

                  {simulationResult.plots?.map((plot, idx) => (
                    <div key={idx} className="bg-slate-900 border border-slate-800 rounded-xl p-3 space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-white">{plot.title || "Forecast Graph"}</span>
                        <div className="flex items-center gap-1">
                          <button
                            onClick={() => setActiveModalPlot(plot)}
                            className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white"
                          >
                            <Maximize2 className="w-3.5 h-3.5" />
                          </button>
                          <button
                            onClick={() => downloadPlot(plot)}
                            className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white"
                          >
                            <Download className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </div>

                      <div className="rounded-lg overflow-hidden bg-slate-950 flex items-center justify-center cursor-pointer" onClick={() => setActiveModalPlot(plot)}>
                        <img src={`data:image/png;base64,${plot.image_b64}`} alt={plot.title} className="w-full object-contain max-h-72" />
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="p-12 text-center text-slate-500 space-y-2">
                  <Sliders className="w-10 h-10 mx-auto text-slate-700 mb-2" />
                  <p className="text-xs font-semibold text-slate-400">Ready for Counterfactual Simulation</p>
                  <p className="text-[11px]">Adjust multipliers on the left and click "Run Simulation" to forecast impacts.</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* FULL SCREEN MODAL */}
      {activeModalPlot && (
        <div className="fixed inset-0 z-50 bg-slate-950/90 backdrop-blur-md flex items-center justify-center p-6">
          <div className="max-w-5xl w-full bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl space-y-4 p-6">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Image className="w-4 h-4 text-indigo-400" />
                {activeModalPlot.title || "Counterfactual Forecast"}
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
