import React, { useState, useRef } from 'react';
import { Compass, Bot, Check, X } from 'lucide-react';
import { MicButton } from './MicButton';
import { AgentStatus } from './AgentStatus';
import { AgentWebSocketClient, AgentStatusType } from '../websocket/client';

export const App: React.FC = () => {
  const [status, setStatus] = useState<AgentStatusType>('idle');
  const [step, setStep] = useState(0);
  const [actionText, setActionText] = useState<string>('');
  const [currentInstruction, setCurrentInstruction] = useState<string>('');
  const [pendingConfirmation, setPendingConfirmation] = useState<{ action: string; params: any } | null>(null);

  const wsClientRef = useRef<AgentWebSocketClient | null>(null);

  const handleStartTask = async (instruction: string) => {
    if (!instruction.trim()) return;
    setCurrentInstruction(instruction);
    setStatus('thinking');
    setActionText('Contacting VoicePilot agent backend...');

    try {
      // 1. Create task on backend
      const res = await fetch('http://localhost:8000/api/tasks', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ instruction })
      });
      const data = await res.json();
      const taskId = data.task_id;

      // 2. Open WebSocket connection for this task
      const client = new AgentWebSocketClient({
        onStatusChange: (newStatus, newStep, message) => {
          setStatus(newStatus);
          if (newStep !== undefined) setStep(newStep);
          if (message) setActionText(message);
        },
        onConfirmationRequired: (action, params) => {
          setPendingConfirmation({ action, params });
        },
        onTaskComplete: (summary) => {
          setStatus('completed');
          setActionText(`Completed: ${summary}`);
        },
        onError: (err) => {
          setStatus('failed');
          setActionText(`Error: ${err}`);
        }
      });

      await client.connect(taskId);
      wsClientRef.current = client;
    } catch (err: any) {
      setStatus('failed');
      setActionText(`Failed to initialize task: ${err.message}`);
    }
  };

  const handleStopAgent = () => {
    if (wsClientRef.current) {
      wsClientRef.current.cancel();
      wsClientRef.current = null;
    }
    setStatus('idle');
    setActionText('Task cancelled.');
    setPendingConfirmation(null);
  };

  const confirmAction = (confirmed: boolean) => {
    if (wsClientRef.current) {
      wsClientRef.current.send({
        type: 'confirmation_response',
        confirmed
      });
    }
    setPendingConfirmation(null);
  };

  return (
    <div className="popup-container">
      {/* Header */}
      <header className="header">
        <div className="logo-group">
          <div className="logo-icon">
            <Compass size={20} />
          </div>
          <div>
            <div className="logo-text">VoicePilot</div>
          </div>
        </div>
        <span className="badge">Manifest V3</span>
      </header>

      {/* Voice Input */}
      <MicButton
        onTranscriptComplete={handleStartTask}
        disabled={status === 'acting' || status === 'thinking'}
      />

      {currentInstruction && (
        <div style={{ fontSize: '0.8rem', color: '#a5b4fc', background: 'rgba(99, 102, 241, 0.1)', padding: '6px 10px', borderRadius: 8, border: '1px solid rgba(99, 102, 241, 0.2)' }}>
          <strong>Command:</strong> {currentInstruction}
        </div>
      )}

      {/* Agent Progress */}
      <AgentStatus status={status} step={step} currentActionText={actionText} />

      {/* Human-in-the-Loop Confirmation Dialog */}
      {pendingConfirmation && (
        <div className="confirmation-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
            <Bot size={18} color="#f59e0b" />
            <h4>Confirmation Required</h4>
          </div>
          <p>
            The agent is about to execute: <strong>{pendingConfirmation.action}</strong>
          </p>
          <div className="button-row">
            <button className="btn-secondary" onClick={() => confirmAction(false)}>
              <X size={14} style={{ marginRight: 4 }} /> Cancel
            </button>
            <button
              className="btn-secondary"
              style={{ background: '#10b981', color: 'white', borderColor: 'transparent' }}
              onClick={() => confirmAction(true)}
            >
              <Check size={14} style={{ marginRight: 4 }} /> Confirm
            </button>
          </div>
        </div>
      )}

      {/* Footer Controls */}
      <div className="button-row">
        <button
          className="btn-danger"
          onClick={handleStopAgent}
          disabled={status === 'idle'}
        >
          Stop Agent
        </button>
      </div>
    </div>
  );
};
