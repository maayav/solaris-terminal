import HUDPanel from './HUDPanel';
import StatusIndicator from './StatusIndicator';

interface ThreatLevel {
  region: string;
  level: number;
  status: 'active' | 'warning' | 'critical' | 'inactive';
}

interface ThreatMatrixProps {
  threats: ThreatLevel[];
}

const ThreatMatrix = ({ threats }: ThreatMatrixProps) => {
  return (
    <HUDPanel title="Threat Matrix" delay={200} className="min-w-[200px]">
      <div className="space-y-2">
        {threats.map((threat) => (
          <div 
            key={threat.region}
            className="flex items-center justify-between p-2 rounded-sm bg-void-deep/50 hud-interactive cursor-pointer"
          >
            <StatusIndicator 
              status={threat.status} 
              label={threat.region}
            />
            <div className="flex items-center gap-2">
              <div className="w-16 h-1.5 bg-void-black rounded-full overflow-hidden">
                <div 
                  className={`h-full rounded-full transition-all duration-500 ${
                    threat.status === 'critical' ? 'bg-crimson-glow' :
                    threat.status === 'warning' ? 'bg-yellow-400' :
                    threat.status === 'active' ? 'bg-cyan-glow' :
                    'bg-text-muted'
                  }`}
                  style={{ width: `${threat.level}%` }}
                />
              </div>
              <span className="font-mono-data text-[10px] text-text-muted w-8 text-right">
                {threat.level}%
              </span>
            </div>
          </div>
        ))}
      </div>
    </HUDPanel>
  );
};

export default ThreatMatrix;
