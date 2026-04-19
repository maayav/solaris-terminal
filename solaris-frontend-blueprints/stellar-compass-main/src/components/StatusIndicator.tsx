import { cn } from '@/lib/utils';

interface StatusIndicatorProps {
  status: 'active' | 'warning' | 'critical' | 'inactive';
  label: string;
  className?: string;
}

const StatusIndicator = ({ status, label, className }: StatusIndicatorProps) => {
  return (
    <div className={cn('flex items-center gap-2', className)}>
      <div 
        className={cn(
          'w-2 h-2 rounded-full',
          status === 'active' && 'bg-cyan-glow shadow-glow-cyan animate-pulse-glow',
          status === 'warning' && 'bg-yellow-400 shadow-[0_0_10px_rgba(250,204,21,0.4)]',
          status === 'critical' && 'bg-crimson-glow shadow-glow-crimson animate-pulse-glow',
          status === 'inactive' && 'bg-text-muted'
        )}
      />
      <span className="font-label text-xs text-text-secondary">
        {label}
      </span>
    </div>
  );
};

export default StatusIndicator;
