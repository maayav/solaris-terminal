import { LucideIcon, TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface StatsCardProps {
  label: string;
  value: string | number;
  icon: LucideIcon;
  color?: 'cyan' | 'amber' | 'red' | 'emerald' | 'purple';
  trend?: {
    direction: 'up' | 'down' | 'stable';
    percentage: number;
  };
}

const colorConfig = {
  cyan: {
    icon: 'bg-cyan-500/20 text-cyan-400 border-cyan-500/30',
    glow: 'shadow-[0_0_10px_rgba(6,182,212,0.3)]'
  },
  amber: {
    icon: 'bg-amber-500/20 text-amber-400 border-amber-500/30',
    glow: 'shadow-[0_0_10px_rgba(245,158,11,0.3)]'
  },
  red: {
    icon: 'bg-red-500/20 text-red-400 border-red-500/30',
    glow: 'shadow-[0_0_10px_rgba(239,68,68,0.3)]'
  },
  emerald: {
    icon: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
    glow: 'shadow-[0_0_10px_rgba(16,185,129,0.3)]'
  },
  purple: {
    icon: 'bg-purple-500/20 text-purple-400 border-purple-500/30',
    glow: 'shadow-[0_0_10px_rgba(168,85,247,0.3)]'
  }
};

export function StatsCard({ label, value, icon: Icon, color = 'cyan', trend }: StatsCardProps) {
  const TrendIcon = trend?.direction === 'up' ? TrendingUp :
    trend?.direction === 'down' ? TrendingDown : Minus;
  const config = colorConfig[color];

  return (
    <div className={`
      glass-panel-subtle hud-interactive
      flex items-center gap-3 px-4 py-2.5 rounded-lg min-w-fit
      border border-white/5 ${config.glow}
    `}>
      <div className={`p-2 rounded-lg border ${config.icon}`}>
        <Icon size={16} />
      </div>
      <div>
        <p className="text-[10px] uppercase tracking-wider text-gray-500 font-label">{label}</p>
        <div className="flex items-center gap-2">
          <span className="font-mono-data font-semibold text-base">{value}</span>
          {trend && (
            <span className={`flex items-center gap-0.5 text-xs ${trend.direction === 'up' ? 'text-emerald-400' :
                trend.direction === 'down' ? 'text-red-400' : 'text-gray-400'
              }`}>
              <TrendIcon size={12} />
              {trend.percentage}%
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
