import React from 'react';
import { AgentStatusType } from '../websocket/client';
import { Activity } from 'lucide-react';

interface AgentStatusProps {
  status: AgentStatusType;
  step: number;
  currentActionText?: string;
}

export const AgentStatus: React.FC<AgentStatusProps> = ({ status, step, currentActionText }) => {
  return (
    <div className="status-card">
      <div className="status-header">
        <div className="status-indicator">
          <div className={`status-dot ${status}`} />
          <span>Status: {status.replace('_', ' ')}</span>
        </div>
        {step > 0 && <span className="step-counter">Step {step} / 20</span>}
      </div>

      {currentActionText && (
        <div className="action-detail">
          <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
            <Activity size={14} color="#818cf8" />
            <span style={{ fontSize: '0.75rem', color: '#94a3b8' }}>Agent Action</span>
          </div>
          <div style={{ fontWeight: 500 }}>{currentActionText}</div>
        </div>
      )}
    </div>
  );
};
