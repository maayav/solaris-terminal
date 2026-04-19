import { useEffect, useState } from 'react';

const SystemHeader = () => {
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    const interval = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(interval);
  }, []);

  const formatTime = (date: Date) => {
    return date.toISOString().replace('T', ' ').slice(0, 19) + ' UTC';
  };

  return (
    <header className="fixed top-0 left-0 right-0 z-50 glass-panel-subtle animate-fade-up">
      <div className="flex items-center justify-between px-6 py-3">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-cyan-glow shadow-glow-cyan animate-pulse-glow" />
            <span className="font-label text-sm font-semibold tracking-tight text-text-primary">
              SOLARIS
            </span>
            <span className="font-label text-sm font-light text-text-secondary">
              TERMINAL
            </span>
          </div>
          <div className="h-4 w-px bg-text-muted/30" />
          <span className="font-label text-[10px] uppercase tracking-wider text-text-muted">
            Geopolitical Intelligence Platform
          </span>
        </div>

        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2">
            <span className="font-label text-[10px] uppercase tracking-wider text-text-muted">
              System Time
            </span>
            <span className="font-mono-data text-xs text-cyan-glow">
              {formatTime(time)}
            </span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-1.5 h-1.5 rounded-full bg-cyan-glow" />
            <span className="font-label text-[10px] uppercase tracking-wider text-text-secondary">
              ONLINE
            </span>
          </div>
        </div>
      </div>
      <div className="scan-line" />
    </header>
  );
};

export default SystemHeader;
