import { Radio, Zap, Shield } from 'lucide-react';

export function Header() {
  const currentTime = new Date().toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  });
  
  const currentDate = new Date().toLocaleDateString('en-US', {
    weekday: 'short',
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
  
  return (
    <header className="absolute top-0 left-0 right-0 z-[1050] pointer-events-none">
      <div className="flex items-center justify-between px-6 py-4">
        {/* Logo */}
        <div className="flex items-center gap-3 pointer-events-auto">
          <div className="relative">
            <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-amber-500 to-orange-600 flex items-center justify-center">
              <Radio className="w-5 h-5 text-white" />
            </div>
            <div className="absolute -top-1 -right-1 w-3 h-3 rounded-full bg-emerald-500 border-2 border-[#050505] animate-pulse" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-white tracking-tight">
              SOLARIS
            </h1>
            <p className="text-[10px] text-slate-500 uppercase tracking-[0.2em] -mt-0.5">
              Terminal
            </p>
          </div>
        </div>
        
        {/* Status Indicators */}
        <div className="flex items-center gap-6">
          {/* System Status */}
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <Shield className="w-4 h-4 text-emerald-500" />
            <span>SECURE</span>
          </div>
          
          {/* Feed Status */}
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <Zap className="w-4 h-4 text-amber-500" />
            <span>LIVE FEED</span>
          </div>
          
          {/* Time */}
          <div className="text-right">
            <div className="font-mono text-sm text-white">{currentTime}</div>
            <div className="text-[10px] text-slate-500 uppercase">{currentDate}</div>
          </div>
        </div>
      </div>
    </header>
  );
}
