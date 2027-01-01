import { DomExtractor } from './domExtractor';
import { ElementMapper } from './elementMapper';

const extractor = new DomExtractor();
const mapper = ElementMapper.getInstance();

console.log('[VoicePilot] Content script injected and active.');

// Listen for action execution requests from service worker or popup
chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  const { action, params } = message;

  try {
    switch (action) {
      case 'get_page_state': {
        const state = extractor.extractState();
        sendResponse({ success: true, page_state: state });
        break;
      }

      case 'click': {
        const element = mapper.getElement(params.element_id);
        if (!element) {
          throw new Error(`Element ${params.element_id} no longer exists on the page.`);
        }
        element.scrollIntoView({ behavior: 'smooth', block: 'center' });
        element.click();
        
        // Wait briefly for DOM updates
        setTimeout(() => {
          sendResponse({ success: true, page_state: extractor.extractState() });
        }, 500);
        return true; // async response
      }

      case 'type_text': {
        const element = mapper.getElement(params.element_id) as HTMLInputElement | HTMLTextAreaElement;
        if (!element) {
          throw new Error(`Input element ${params.element_id} not found.`);
        }
        element.focus();
        if (params.clear_first) {
          element.value = '';
        }
        element.value = (element.value || '') + params.text;
        element.dispatchEvent(new Event('input', { bubbles: true }));
        element.dispatchEvent(new Event('change', { bubbles: true }));

        setTimeout(() => {
          sendResponse({ success: true, page_state: extractor.extractState() });
        }, 300);
        return true;
      }

      case 'press_key': {
        const key = params.key;
        const activeElement = document.activeElement || document.body;
        
        activeElement.dispatchEvent(new KeyboardEvent('keydown', { key, bubbles: true }));
        activeElement.dispatchEvent(new KeyboardEvent('keypress', { key, bubbles: true }));
        activeElement.dispatchEvent(new KeyboardEvent('keyup', { key, bubbles: true }));

        // If 'Enter' on an input, submit form if applicable
        if (key === 'Enter' && (activeElement as HTMLInputElement).form) {
          (activeElement as HTMLInputElement).form?.requestSubmit?.();
        }

        setTimeout(() => {
          sendResponse({ success: true, page_state: extractor.extractState() });
        }, 500);
        return true;
      }

      case 'scroll': {
        const amount = params.amount || 500;
        const topDelta = params.direction === 'up' ? -amount : amount;
        window.scrollBy({ top: topDelta, behavior: 'smooth' });

        setTimeout(() => {
          sendResponse({ success: true, page_state: extractor.extractState() });
        }, 400);
        return true;
      }

      default:
        sendResponse({ success: false, error: `Unknown action: ${action}` });
    }
  } catch (err: any) {
    sendResponse({ success: false, error: err.message });
  }

  return true;
});
