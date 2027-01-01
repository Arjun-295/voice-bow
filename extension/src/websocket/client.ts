export type AgentStatusType = 'idle' | 'listening' | 'thinking' | 'acting' | 'waiting_confirmation' | 'completed' | 'failed';

export interface WebSocketCallbacks {
  onStatusChange?: (status: AgentStatusType, step?: number, message?: string) => void;
  onConfirmationRequired?: (action: string, params: any) => void;
  onTaskComplete?: (summary: string) => void;
  onError?: (error: string) => void;
}

export class AgentWebSocketClient {
  private ws: WebSocket | null = null;
  private taskId: string | null = null;
  private callbacks: WebSocketCallbacks;

  constructor(callbacks: WebSocketCallbacks = {}) {
    this.callbacks = callbacks;
  }

  public getTaskId(): string | null {
    return this.taskId;
  }

  public connect(taskId: string, host: string = 'ws://localhost:8000'): Promise<void> {
    this.taskId = taskId;
    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket(`${host}/ws/agent/${taskId}`);

        this.ws.onopen = () => {
          console.log(`[VoicePilot WS] Connected to task ${taskId}`);
          resolve();
        };

        this.ws.onmessage = async (event) => {
          const data = JSON.parse(event.data);
          await this.handleMessage(data);
        };

        this.ws.onerror = (err) => {
          console.error('[VoicePilot WS] Error:', err);
          this.callbacks.onError?.('WebSocket connection error.');
          reject(err);
        };

        this.ws.onclose = () => {
          console.log('[VoicePilot WS] Closed');
        };
      } catch (err: any) {
        reject(err);
      }
    });
  }

  private async handleMessage(data: any): Promise<void> {
    console.log('[VoicePilot WS] Incoming message:', data);

    switch (data.type) {
      case 'task_started':
        this.callbacks.onStatusChange?.('acting', 0, 'Agent started task...');
        // Request initial page state to feed to the agent
        this.requestInitialPageState();
        break;

      case 'agent_status':
        this.callbacks.onStatusChange?.(
          data.status as AgentStatusType,
          data.step,
          data.status === 'thinking' ? 'Reasoning about next step...' : undefined
        );
        break;

      case 'agent_action':
        this.callbacks.onStatusChange?.('acting', data.step, `Executing ${data.action}...`);
        await this.executeAction(data.action, data.params);
        break;

      case 'confirmation_required':
        this.callbacks.onStatusChange?.('waiting_confirmation', undefined, 'User confirmation needed');
        this.callbacks.onConfirmationRequired?.(data.action, data.params);
        break;

      case 'task_completed':
        this.callbacks.onStatusChange?.('completed', undefined, data.summary);
        this.callbacks.onTaskComplete?.(data.summary);
        this.disconnect();
        break;

      case 'task_failed':
        this.callbacks.onStatusChange?.('failed', undefined, data.error);
        this.callbacks.onError?.(data.error);
        this.disconnect();
        break;
    }
  }

  private requestInitialPageState() {
    chrome.runtime.sendMessage(
      { action: 'execute_in_active_tab', payload: { action: 'get_page_state' } },
      (res) => {
        if (res?.page_state) {
          this.send({ type: 'page_updated', page_state: res.page_state });
        } else {
          // If page not loaded yet or restricted chrome:// page
          this.send({ type: 'page_updated', page_state: { url: 'about:blank', title: 'New Tab', elements: [] } });
        }
      }
    );
  }

  private async executeAction(action: string, params: any) {
    if (action === 'open_url') {
      chrome.runtime.sendMessage({ action: 'open_url', params }, (res) => {
        this.send({
          type: 'action_result',
          action: 'open_url',
          success: res?.success ?? true,
          page_state: res?.page_state,
        });
      });
      return;
    }

    // Execute in content script
    chrome.runtime.sendMessage(
      {
        action: 'execute_in_active_tab',
        payload: { action, params }
      },
      (res) => {
        this.send({
          type: 'action_result',
          action,
          success: res?.success ?? false,
          page_state: res?.page_state,
          error: res?.error,
        });
      }
    );
  }

  public send(data: any): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }

  public cancel(): void {
    this.send({ type: 'cancel' });
    this.disconnect();
  }

  public disconnect(): void {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }
}
