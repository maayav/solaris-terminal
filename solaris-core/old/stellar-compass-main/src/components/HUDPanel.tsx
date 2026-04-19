import { ReactNode } from 'react';
import { cn } from '@/lib/utils';

interface HUDPanelProps {
  children: ReactNode;
  className?: string;
  title?: string;
  variant?: 'default' | 'subtle';
  delay?: number;
}

const HUDPanel = ({ 
  children, 
  className, 
  title,
  variant = 'default',
  delay = 0 
}: HUDPanelProps) => {
  const delayClass = delay > 0 ? `animate-delay-${delay}` : '';
  
  return (
    <div 
      className={cn(
        variant === 'default' ? 'glass-panel' : 'glass-panel-subtle',
        'relative p-4 animate-fade-up corner-accent hud-interactive',
        delayClass,
        className
      )}
      style={{ animationDelay: `${delay}ms` }}
    >
      {title && (
        <div className="mb-3 flex items-center gap-2">
          <div className="w-1.5 h-1.5 rounded-full bg-cyan-glow data-pulse" />
          <span className="font-label text-xs uppercase tracking-wider text-text-secondary">
            {title}
          </span>
        </div>
      )}
      {children}
    </div>
  );
};

export default HUDPanel;
