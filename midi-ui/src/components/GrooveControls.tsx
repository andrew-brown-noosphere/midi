import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Play, Pause, RotateCcw, Volume2 } from 'lucide-react';

const GrooveControls = () => {
  // Groove state
  const [isPlaying, setIsPlaying] = useState(false);
  const [phaseOffset, setPhaseOffset] = useState(0.0);
  const [overlayIntensity, setOverlayIntensity] = useState(0.5);
  const [metricComplexity, setMetricComplexity] = useState(0.3);
  const [bpm, setBpm] = useState(80);
  const [baseMeter, setBaseMeter] = useState([4, 4]);
  const [overlayMeter, setOverlayMeter] = useState([3, 4]);
  const [baseVolume, setBaseVolume] = useState(80);
  const [overlayVolume, setOverlayVolume] = useState(60);
  
  // Global controls
  const [globalDensity, setGlobalDensity] = useState(0.5);
  const [harmonicComplexity, setHarmonicComplexity] = useState(0.4);
  
  // Module controls
  const [currentScale, setCurrentScale] = useState('phrygian');
  const [currentTechnique, setCurrentTechnique] = useState('arco_normal');
  
  // Visualization state
  const [baseBeat, setBaseBeat] = useState(0);
  const [overlayBeat, setOverlayBeat] = useState(0);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  
  // Available options
  const scales = [
    'phrygian', 'hungarian', 'arabic', 'whole_tone', 'altered',
    'locrian', 'double_harmonic', 'prometheus', 'neapolitan'
  ];
  
  const techniques = [
    'arco_normal', 'sul_ponticello', 'sul_tasto', 'harmonics', 'tremolo', 'pizzicato'
  ];
  
  const timeSignatures = [
    [4, 4], [3, 4], [5, 4], [7, 8], [2, 4], [6, 8]
  ];

  // API communication
  const updateGroove = useCallback(async (params: any) => {
    try {
      console.log('Updating groove parameters:', params);
      const response = await fetch('http://localhost:8000/api/groove/update', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params)
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const result = await response.json();
      console.log('Groove update success:', result);
    } catch (error) {
      console.error('Failed to update groove:', error);
    }
  }, []);

  const updateGlobal = useCallback(async (type: string, value: number) => {
    try {
      console.log(`Updating global ${type}:`, value);
      const response = await fetch(`http://localhost:8000/api/global/${type}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ [type]: value })
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const result = await response.json();
      console.log(`Global ${type} update success:`, result);
    } catch (error) {
      console.error(`Failed to update global ${type}:`, error);
    }
  }, []);

  const updateModule = useCallback(async (module: string, param: string, value: string) => {
    try {
      console.log(`Updating ${module} ${param}:`, value);
      const response = await fetch(`http://localhost:8000/api/${module}/${param}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ [param]: value })
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const result = await response.json();
      console.log(`${module} ${param} update success:`, result);
    } catch (error) {
      console.error(`Failed to update ${module}:`, error);
    }
  }, []);

  // WebSocket connection for real-time updates
  useEffect(() => {
    const connectWebSocket = () => {
      const ws = new WebSocket('ws://localhost:8000/ws');
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('✅ WebSocket connected to backend');
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          console.log('WebSocket message received:', data);
          
          // Update UI state based on backend messages
          if (data.playing !== undefined) {
            setIsPlaying(data.playing);
          }
          
          if (data.type === 'groove_update' && data.data) {
            const params = data.data;
            if (params.phase_offset !== undefined) setPhaseOffset(params.phase_offset);
            if (params.overlay_intensity !== undefined) setOverlayIntensity(params.overlay_intensity);
            if (params.metric_complexity !== undefined) setMetricComplexity(params.metric_complexity);
            if (params.bpm !== undefined) setBpm(params.bpm);
            if (params.base_meter !== undefined) setBaseMeter(params.base_meter);
            if (params.overlay_meter !== undefined) setOverlayMeter(params.overlay_meter);
            if (params.base_volume !== undefined) setBaseVolume(params.base_volume);
            if (params.overlay_volume !== undefined) setOverlayVolume(params.overlay_volume);
          }
          
          if (data.type === 'global_density' && data.density !== undefined) {
            setGlobalDensity(data.density);
          }
          
          if (data.type === 'harmonic_complexity' && data.complexity !== undefined) {
            setHarmonicComplexity(data.complexity);
          }
          
          if (data.type === 'scale_change' && data.scale) {
            setCurrentScale(data.scale);
          }
          
          if (data.type === 'technique_change' && data.technique) {
            setCurrentTechnique(data.technique);
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      ws.onclose = () => {
        console.log('❌ WebSocket disconnected, attempting to reconnect...');
        setTimeout(connectWebSocket, 3000); // Reconnect after 3 seconds
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };
    };

    connectWebSocket();

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  // Beat visualization
  useEffect(() => {
    if (isPlaying) {
      const beatInterval = (60 / bpm) * 1000; // ms per beat
      const baseBeatsPerMeasure = baseMeter[0];
      const overlayBeatsPerMeasure = overlayMeter[0];
      
      intervalRef.current = setInterval(() => {
        setBaseBeat(prev => (prev + 1) % baseBeatsPerMeasure);
        
        // Calculate overlay beat with phase offset
        const overlayTiming = (Date.now() + phaseOffset * beatInterval) / beatInterval;
        setOverlayBeat(Math.floor(overlayTiming) % overlayBeatsPerMeasure);
      }, beatInterval);
    } else {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    }
    
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [isPlaying, bpm, baseMeter, overlayMeter, phaseOffset]);

  // Handle parameter changes
  const handlePhaseOffset = (value: number) => {
    setPhaseOffset(value);
    updateGroove({ phase_offset: value });
  };

  const handleOverlayIntensity = (value: number) => {
    setOverlayIntensity(value);
    updateGroove({ overlay_intensity: value });
  };

  const handleMetricComplexity = (value: number) => {
    setMetricComplexity(value);
    updateGroove({ metric_complexity: value });
  };

  const handleBPM = (value: number) => {
    setBpm(value);
    updateGroove({ bpm: value });
  };

  const togglePlayback = async () => {
    const newState = !isPlaying;
    setIsPlaying(newState);
    
    try {
      if (newState) {
        console.log('Starting system...');
        const response = await fetch('http://localhost:8000/api/control/start', { 
          method: 'POST',
          headers: { 'Content-Type': 'application/json' }
        });
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
      } else {
        console.log('Stopping system...');
        const response = await fetch('http://localhost:8000/api/control/stop', { 
          method: 'POST',
          headers: { 'Content-Type': 'application/json' }
        });
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
      }
    } catch (error) {
      console.error('Failed to toggle playback:', error);
      setIsPlaying(!newState); // Revert on error
    }
  };

  const resetParameters = () => {
    setPhaseOffset(0.0);
    setOverlayIntensity(0.5);
    setMetricComplexity(0.3);
    setBpm(80);
    setBaseMeter([4, 4]);
    setOverlayMeter([3, 4]);
    setBaseVolume(80);
    setOverlayVolume(60);
    setGlobalDensity(0.5);
    setHarmonicComplexity(0.4);
    
    updateGroove({
      phase_offset: 0.0,
      overlay_intensity: 0.5,
      metric_complexity: 0.3,
      bpm: 80,
      base_meter: [4, 4],
      overlay_meter: [3, 4],
      base_volume: 80,
      overlay_volume: 60
    });
  };

  // Render beat visualization
  const renderBeatVisualization = () => {
    const baseDots = Array.from({ length: baseMeter[0] }, (_, i) => (
      <div
        key={`base-${i}`}
        className={`w-4 h-4 rounded-full border-2 transition-all duration-100 ${
          i === baseBeat ? 'bg-blue-500 border-blue-500 shadow-lg' : 'bg-transparent border-blue-300'
        }`}
      />
    ));
    
    const overlayDots = Array.from({ length: overlayMeter[0] }, (_, i) => (
      <div
        key={`overlay-${i}`}
        className={`w-4 h-4 rounded-full border-2 transition-all duration-100 ${
          i === overlayBeat ? 'bg-orange-500 border-orange-500 shadow-lg' : 'bg-transparent border-orange-300'
        }`}
        style={{ opacity: overlayIntensity * 0.8 + 0.2 }}
      />
    ));

    return (
      <div className="bg-gray-800 rounded-lg p-6 mb-6">
        <h3 className="text-lg font-semibold text-white mb-4">Polyrhythm Visualization</h3>
        
        <div className="space-y-4">
          <div className="flex items-center space-x-2">
            <span className="text-blue-300 font-medium w-20">Base:</span>
            <div className="flex space-x-2">
              {baseDots}
            </div>
            <span className="text-blue-300 text-sm ml-4">{baseMeter[0]}/{baseMeter[1]}</span>
          </div>
          
          <div className="flex items-center space-x-2">
            <span className="text-orange-300 font-medium w-20">Overlay:</span>
            <div className="flex space-x-2">
              {overlayDots}
            </div>
            <span className="text-orange-300 text-sm ml-4">{overlayMeter[0]}/{overlayMeter[1]}</span>
          </div>
          
          <div className="flex items-center space-x-4 text-sm text-gray-400">
            <span>Phase: {(phaseOffset * 100).toFixed(0)}%</span>
            <span>BPM: {bpm}</span>
            <span>Complexity: {(metricComplexity * 100).toFixed(0)}%</span>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="max-w-6xl mx-auto p-6 bg-gradient-to-br from-gray-900 to-gray-800 min-h-screen text-white">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-center mb-2">Experimental Music System</h1>
        <p className="text-center text-gray-400">Intelligent Polyrhythmic Music Generation</p>
      </div>

      {/* Master Controls */}
      <div className="flex justify-center space-x-4 mb-8">
        <button
          onClick={togglePlayback}
          className={`flex items-center space-x-2 px-6 py-3 rounded-lg font-medium transition-all ${
            isPlaying
              ? 'bg-red-600 hover:bg-red-700 text-white'
              : 'bg-green-600 hover:bg-green-700 text-white'
          }`}
        >
          {isPlaying ? <Pause size={20} /> : <Play size={20} />}
          <span>{isPlaying ? 'Stop' : 'Start'}</span>
        </button>
        
        <button
          onClick={resetParameters}
          className="flex items-center space-x-2 px-6 py-3 rounded-lg font-medium bg-gray-600 hover:bg-gray-700 text-white transition-all"
        >
          <RotateCcw size={20} />
          <span>Reset</span>
        </button>
      </div>

      {/* Beat Visualization */}
      {renderBeatVisualization()}

      {/* Main Controls Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        
        {/* Groove Controls */}
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-6 text-blue-300">Groove Controls</h2>
          
          <div className="space-y-6">
            {/* Phase Offset */}
            <div>
              <label className="block text-sm font-medium mb-2">
                Phase Offset: {(phaseOffset * 100).toFixed(0)}%
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.01"
                value={phaseOffset}
                onChange={(e) => handlePhaseOffset(parseFloat(e.target.value))}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
              />
            </div>

            {/* Overlay Intensity */}
            <div>
              <label className="block text-sm font-medium mb-2">
                Overlay Intensity: {(overlayIntensity * 100).toFixed(0)}%
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.01"
                value={overlayIntensity}
                onChange={(e) => handleOverlayIntensity(parseFloat(e.target.value))}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
              />
            </div>

            {/* Metric Complexity */}
            <div>
              <label className="block text-sm font-medium mb-2">
                Metric Complexity: {(metricComplexity * 100).toFixed(0)}%
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.01"
                value={metricComplexity}
                onChange={(e) => handleMetricComplexity(parseFloat(e.target.value))}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
              />
            </div>

            {/* BPM */}
            <div>
              <label className="block text-sm font-medium mb-2">
                BPM: {bpm}
              </label>
              <input
                type="range"
                min="60"
                max="180"
                step="1"
                value={bpm}
                onChange={(e) => handleBPM(parseInt(e.target.value))}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
              />
            </div>

            {/* Time Signatures */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">Base Meter</label>
                <select
                  value={`${baseMeter[0]}/${baseMeter[1]}`}
                  onChange={(e) => {
                    const [num, den] = e.target.value.split('/').map(Number);
                    setBaseMeter([num, den]);
                    updateGroove({ base_meter: [num, den] });
                  }}
                  className="w-full p-2 bg-gray-700 rounded border border-gray-600 focus:border-blue-500"
                >
                  {timeSignatures.map(([num, den]) => (
                    <option key={`${num}/${den}`} value={`${num}/${den}`}>
                      {num}/{den}
                    </option>
                  ))}
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-medium mb-2">Overlay Meter</label>
                <select
                  value={`${overlayMeter[0]}/${overlayMeter[1]}`}
                  onChange={(e) => {
                    const [num, den] = e.target.value.split('/').map(Number);
                    setOverlayMeter([num, den]);
                    updateGroove({ overlay_meter: [num, den] });
                  }}
                  className="w-full p-2 bg-gray-700 rounded border border-gray-600 focus:border-orange-500"
                >
                  {timeSignatures.map(([num, den]) => (
                    <option key={`${num}/${den}`} value={`${num}/${den}`}>
                      {num}/{den}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Volume Controls */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2 flex items-center">
                  <Volume2 size={16} className="mr-1" />
                  Base: {baseVolume}
                </label>
                <input
                  type="range"
                  min="0"
                  max="127"
                  value={baseVolume}
                  onChange={(e) => {
                    const vol = parseInt(e.target.value);
                    setBaseVolume(vol);
                    updateGroove({ base_volume: vol });
                  }}
                  className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium mb-2 flex items-center">
                  <Volume2 size={16} className="mr-1" />
                  Overlay: {overlayVolume}
                </label>
                <input
                  type="range"
                  min="0"
                  max="127"
                  value={overlayVolume}
                  onChange={(e) => {
                    const vol = parseInt(e.target.value);
                    setOverlayVolume(vol);
                    updateGroove({ overlay_volume: vol });
                  }}
                  className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
                />
              </div>
            </div>
          </div>
        </div>

        {/* Global & Module Controls */}
        <div className="space-y-6">
          
          {/* Global Controls */}
          <div className="bg-gray-800 rounded-lg p-6">
            <h2 className="text-xl font-semibold mb-6 text-green-300">Global Controls</h2>
            
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium mb-2">
                  Global Density: {(globalDensity * 100).toFixed(0)}%
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.01"
                  value={globalDensity}
                  onChange={(e) => {
                    const val = parseFloat(e.target.value);
                    setGlobalDensity(val);
                    updateGlobal('density', val);
                  }}
                  className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">
                  Harmonic Complexity: {(harmonicComplexity * 100).toFixed(0)}%
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.01"
                  value={harmonicComplexity}
                  onChange={(e) => {
                    const val = parseFloat(e.target.value);
                    setHarmonicComplexity(val);
                    updateGlobal('complexity', val);
                  }}
                  className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
                />
              </div>
            </div>
          </div>

          {/* Module Controls */}
          <div className="bg-gray-800 rounded-lg p-6">
            <h2 className="text-xl font-semibold mb-6 text-purple-300">Module Controls</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">Melody Scale</label>
                <select
                  value={currentScale}
                  onChange={(e) => {
                    setCurrentScale(e.target.value);
                    updateModule('melody', 'scale', e.target.value);
                  }}
                  className="w-full p-2 bg-gray-700 rounded border border-gray-600 focus:border-purple-500"
                >
                  {scales.map(scale => (
                    <option key={scale} value={scale}>
                      {scale.charAt(0).toUpperCase() + scale.slice(1).replace('_', ' ')}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">String Technique</label>
                <select
                  value={currentTechnique}
                  onChange={(e) => {
                    setCurrentTechnique(e.target.value);
                    updateModule('strings', 'technique', e.target.value);
                  }}
                  className="w-full p-2 bg-gray-700 rounded border border-gray-600 focus:border-purple-500"
                >
                  {techniques.map(technique => (
                    <option key={technique} value={technique}>
                      {technique.charAt(0).toUpperCase() + technique.slice(1).replace('_', ' ')}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* System Status */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-semibold mb-4 text-yellow-300">System Status</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
          <div className="text-center">
            <div className="text-gray-400">Foundation</div>
            <div className={`font-medium ${isPlaying ? 'text-green-400' : 'text-gray-500'}`}>
              {isPlaying ? 'Active' : 'Idle'}
            </div>
          </div>
          <div className="text-center">
            <div className="text-gray-400">Groove</div>
            <div className={`font-medium ${isPlaying ? 'text-blue-400' : 'text-gray-500'}`}>
              {isPlaying ? 'Playing' : 'Stopped'}
            </div>
          </div>
          <div className="text-center">
            <div className="text-gray-400">Melody</div>
            <div className={`font-medium ${isPlaying ? 'text-purple-400' : 'text-gray-500'}`}>
              {currentScale}
            </div>
          </div>
          <div className="text-center">
            <div className="text-gray-400">Strings</div>
            <div className={`font-medium ${isPlaying ? 'text-orange-400' : 'text-gray-500'}`}>
              {currentTechnique.replace('_', ' ')}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default GrooveControls;