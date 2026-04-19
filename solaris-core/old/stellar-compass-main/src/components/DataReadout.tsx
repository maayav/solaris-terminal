import { cn } from '@/lib/utils';

interface DataReadoutProps {
  label: string;
  value: string | number;
  unit?: string;
  variant?: 'cyan' | 'crimson' | 'neutral';
  className?: string;
}

const DataReadout = ({ 
  label, 
  value, 
  unit, 
  variant = 'neutral',
  className 
}: DataReadoutProps) => {
  return (
    <div className={cn('flex flex-col gap-1', className)}>
      <span className="font-label text-[10px] uppercase tracking-wider text-text-muted">
        {label}
      </span>
      <div className="flex items-baseline gap-1">
        <span 
          className={cn(
            'font-mono-data text-xl font-semibold',
            variant === 'cyan' && 'text-cyan-glow text-glow-cyan',
            variant === 'crimson' && 'text-crimson-glow text-glow-crimson',
            variant === 'neutral' && 'text-text-primary'
          )}
        >
          {value}
        </span>
        {unit && (
          <span className="font-mono-data text-xs text-text-secondary">
            {unit}
          </span>
        )}
      </div>
    </div>
  );
};

export default DataReadout;
